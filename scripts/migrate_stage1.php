<?php
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }

// Take the application offline first: MySQL DDL commits implicitly. Each step is
// resumable, but cannot be rolled back as a single transaction. Keep the backup.
$tables = ['users','organizations','events','ticket_types','bookings','booking_items','password_resets','saved_events','audit_log','rate_limits'];
$options = getopt('', ['apply','config:']);
$pdo = null; $lock = 'sessionspot-stage1';
try {
    $config = require ($options['config']??dirname(__DIR__).'/server/config.local.php');
    $pdo = new PDO($config['dsn'], $config['db_user'], $config['db_password'], [PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC]);
    $pdo->exec("SET time_zone='+00:00'");
    $database = $pdo->query('SELECT DATABASE()')->fetchColumn();
    $lock .= '-'.substr(hash('sha256', $database),0,32);
    $stmt = $pdo->prepare('SELECT GET_LOCK(?,10)'); $stmt->execute([$lock]);
    if ((int)$stmt->fetchColumn()!==1) throw new RuntimeException('Another migration is running.');
    $existing = $pdo->query('SHOW TABLES')->fetchAll(PDO::FETCH_COLUMN);
    if (array_diff($tables,$existing) || array_diff($existing,[...$tables,'admin_settings'])) throw new RuntimeException('Expected the V1 ten-table schema. The older five-table application requires a separate, reviewed data conversion; it will not be overwritten.');
    $columns = fn(string $table): array => array_column($pdo->query("SHOW COLUMNS FROM `$table`")->fetchAll(),null,'Field');
    if (strtolower($columns('users')['id']['Type'])!=='char(32)') throw new RuntimeException('Unsupported user identifiers. No schema changes made.');
    if (!array_key_exists('apply',$options)) {
        echo "V1 schema found. Stop writes and run with --apply using a private DDL-capable --config file. A consistent SQL backup is created before any DDL.\n";
        exit;
    }

    $directory = dirname(__DIR__).'/.local/migration-backups';
    if (!is_dir($directory) && !mkdir($directory,0700,true)) throw new RuntimeException('Cannot create private backup directory.');
    file_put_contents($directory.'/.htaccess',"Require all denied\n");
    $path = $directory.'/stage1-'.gmdate('Ymd-His').'-'.bin2hex(random_bytes(4)).'.sql';
    $file = fopen($path,'x'); if (!$file) throw new RuntimeException('Cannot open backup.'); chmod($path,0600);
    $write = static function(string $data) use ($file): void {
        $length = strlen($data); $offset = 0;
        while ($offset<$length) { $n=fwrite($file,substr($data,$offset)); if ($n===false || $n===0) throw new RuntimeException('Backup write failed. No DDL will run.'); $offset+=$n; }
    };
    $pdo->exec('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ');
    $pdo->exec('START TRANSACTION WITH CONSISTENT SNAPSHOT');
    try {
        $write("-- SessionSpot Stage 1 pre-migration snapshot. Restore into an EMPTY dedicated database.\nSET NAMES utf8mb4;\nSET FOREIGN_KEY_CHECKS=0;\n");
        foreach ($existing as $table) {
            $definition = $pdo->query("SHOW CREATE TABLE `$table`")->fetch(PDO::FETCH_NUM)[1];
            $write($definition.";\n");
            foreach ($pdo->query("SELECT * FROM `$table`") as $record) {
                $names=implode(',',array_map(static fn($name)=>'`'.$name.'`',array_keys($record)));
                $values=implode(',',array_map(static fn($value)=>$value===null?'NULL':$pdo->quote((string)$value),array_values($record)));
                $write("INSERT INTO `$table` ($names) VALUES ($values);\n");
            }
        }
        $write("SET FOREIGN_KEY_CHECKS=1;\n");
        if (!fflush($file) || !fsync($file)) throw new RuntimeException('Backup could not be flushed.');
        fclose($file); $pdo->commit();
    } catch (Throwable $error) { if ($pdo->inTransaction()) $pdo->rollBack(); throw $error; }
    echo "Private consistent backup: $path\n";

    $sourceType = "ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown')";
    foreach ($tables as $table) {
        $fields = $columns($table);
        if (!isset($fields['created_at'])) $pdo->exec("ALTER TABLE `$table` ADD created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP");
        if (!isset($fields['created_by'])) $pdo->exec("ALTER TABLE `$table` ADD created_by CHAR(32) NULL");
        if (!isset($fields['creation_source'])) $pdo->exec("ALTER TABLE `$table` ADD creation_source $sourceType NOT NULL DEFAULT 'legacy_unknown'");
        // Never infer a historical creator from ownership or the reset target.
        $pdo->exec("ALTER TABLE `$table` ALTER creation_source DROP DEFAULT");
        if (in_array($table,['booking_items','password_resets','saved_events','rate_limits'],true)) {
            if (!isset($fields['id'])) $pdo->exec("ALTER TABLE `$table` ADD id CHAR(32) NULL");
            $pdo->exec("UPDATE `$table` SET id=LOWER(REPLACE(UUID(),'-','')) WHERE id IS NULL");
            $primary = array_column(array_filter($pdo->query("SHOW INDEX FROM `$table`")->fetchAll(),static fn($index)=>$index['Key_name']==='PRIMARY'),'Column_name');
            if ($primary!==['id']) {
                $pair = match($table) { 'booking_items'=>'booking_id,ticket_type_id', 'saved_events'=>'user_id,event_id', 'password_resets'=>'token_hash', 'rate_limits'=>'bucket' };
                $pdo->exec("ALTER TABLE `$table` MODIFY id CHAR(32) NOT NULL, DROP PRIMARY KEY, ADD PRIMARY KEY (id), ADD UNIQUE KEY stage1_original_identity ($pair)");
            }
        }
        $check=$pdo->prepare("SELECT COUNT(*) FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=? AND COLUMN_NAME='created_by' AND REFERENCED_TABLE_NAME='users'");$check->execute([$table]);
        if (!(int)$check->fetchColumn()) $pdo->exec("ALTER TABLE `$table` ADD CONSTRAINT `{$table}_created_by_fk` FOREIGN KEY (created_by) REFERENCES users(id)");
    }
    // Reuse the exact fresh-install definition/defaults. CREATE IF NOT EXISTS
    // does not replace existing tables, and INSERT IGNORE preserves settings.
    $schema=file_get_contents(dirname(__DIR__).'/schema.sql');
    $offset=strpos($schema,'CREATE TABLE IF NOT EXISTS admin_settings');
    if ($offset===false) throw new RuntimeException('Settings schema definition missing.');
    $pdo->exec(substr($schema,$offset));
    echo "Stage 1 complete: eleven tables, IDs, created_at, created_by and documented creation_source.\n";
} catch (Throwable $error) {
    fwrite(STDERR,"Migration stopped: ".$error->getMessage()."\nKeep the private backup. Resolve the failure before retrying; no automatic destructive rollback is attempted.\n"); exit(1);
} finally {
    if ($pdo) { $stmt=$pdo->prepare('SELECT RELEASE_LOCK(?)'); $stmt->execute([$lock]); }
}
