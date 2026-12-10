<?php
declare(strict_types=1);
if (PHP_SAPI!=='cli') { http_response_code(404); exit; }
$root=realpath(getenv('SESSIONSPOT_APP_ROOT')?:'');
if (!$root || !getenv('SESSIONSPOT_TEST_URL')) { fwrite(STDERR,"Use the isolated verification environment.\n"); exit(1); }
require $root.'/server/bootstrap.php';
$config=config();
if (!preg_match('/dbname=(sessionspot_(?:verify|test)_[A-Za-z0-9_]+)(?:;|$)/',$config['dsn']) || !str_contains($config['dsn'],'unix_socket='.$root.'/.local/mysql.sock;') || rtrim($config['base_url'],'/')!==rtrim(getenv('SESSIONSPOT_TEST_URL'),'/')) { fwrite(STDERR,"Refusing a non-test database.\n"); exit(1); }

if (($argv[1]??'')==='--deadlock-worker') {
    [$first,$second,$gate,$name]=array_slice($argv,2);
    if (!preg_match('/^[a-f0-9]{32}$/',$first) || !preg_match('/^[a-f0-9]{32}$/',$second)) exit(1);
    if (!str_starts_with($gate,$root.'/.local/stage2-gate-') || !in_array($name,['a','b'],true)) exit(1);
    $attempts=0;
    transaction(function()use($first,$second,$gate,$name,&$attempts){
        ++$attempts;
        query('UPDATE users SET session_version=session_version+1 WHERE id=?',[$first]);
        if ($attempts===1) {
            touch($gate.'/'.$name);
            $deadline=microtime(true)+5;
            while (!is_file($gate.'/a') || !is_file($gate.'/b')) {
                if (microtime(true)>$deadline) throw new RuntimeException('Deadlock test barrier timed out.');
                usleep(10000);
            }
        }
        query('UPDATE users SET session_version=session_version+1 WHERE id=?',[$second]);
    },true,3);
    echo json_encode(['attempts'=>$attempts,'open'=>db()->inTransaction()]); exit;
}

$checks=[];
function check(string $name, bool $passed): void {
    global $checks; $checks[]=['name'=>$name,'passed'=>$passed];
    if (!$passed) throw new RuntimeException($name);
}
$observer=new PDO($config['dsn'],'root','',[PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION]);
$ids=[uid(),uid()]; $tag=bin2hex(random_bytes(5));
try {
    foreach ($ids as $i=>$id) query("INSERT INTO users (id,name,email,password_hash,creation_source) VALUES (?,?,?,?,'system')",[$id,'Transaction fixture',"stage2-lock-$tag-$i@example.invalid",password_hash(bin2hex(random_bytes(16)),PASSWORD_DEFAULT)]);
    check('InnoDB row lock timeout is three seconds',(int)row('SELECT @@SESSION.innodb_lock_wait_timeout AS n')['n']===3);
    check('Metadata lock timeout is five seconds',(int)row('SELECT @@SESSION.lock_wait_timeout AS n')['n']===5);
    $connection=(int)row('SELECT CONNECTION_ID() AS n')['n'];
    transaction(function()use($ids,$observer,$connection){
        row('SELECT id FROM users WHERE id=? FOR UPDATE',[$ids[0]]);
        $probe=$observer->prepare('SELECT trx_isolation_level FROM information_schema.INNODB_TRX WHERE trx_mysql_thread_id=?');
        $probe->execute([$connection]);
        check('Live InnoDB transaction reports SERIALIZABLE',$probe->fetchColumn()==='SERIALIZABLE');
    },true,3);
    $attempts=0;
    try {
        transaction(function()use($ids,&$attempts){++$attempts;query('UPDATE users SET name=? WHERE id=?',['Must roll back',$ids[0]]);throw new DomainException('Deliberate failure');},true,3);
    } catch (DomainException $expected) {}
    check('Non-transient errors roll back without retries',$attempts===1 && row('SELECT name FROM users WHERE id=?',[$ids[0]])['name']==='Transaction fixture' && !db()->inTransaction());

    // Two independent real PDO processes deliberately take the test rows in
    // opposite order. One deadlocks; the helper must retry its rolled-back work.
    $gate=$root.'/.local/stage2-gate-'.bin2hex(random_bytes(5)); mkdir($gate,0700);
    $workers=[];
    foreach ([['a',$ids[0],$ids[1]],['b',$ids[1],$ids[0]]] as [$name,$first,$second]) {
        $process=proc_open([PHP_BINARY,__FILE__,'--deadlock-worker',$first,$second,$gate,$name],[0=>['pipe','r'],1=>['pipe','w'],2=>['pipe','w']],$pipes);
        if (!is_resource($process)) throw new RuntimeException('Worker launch failed.');
        fclose($pipes[0]); $workers[]=[$process,$pipes];
    }
    $results=[];
    foreach ($workers as [$process,$pipes]) {
        $out=stream_get_contents($pipes[1]);$err=stream_get_contents($pipes[2]);fclose($pipes[1]);fclose($pipes[2]);
        if (proc_close($process)!==0) throw new RuntimeException('Deadlock worker failed: '.$err);
        $results[]=json_decode($out,true,32,JSON_THROW_ON_ERROR);
    }
    check('Actual InnoDB deadlock is retried within three attempts',array_sum(array_column($results,'attempts'))>=3 && max(array_column($results,'attempts'))<=3);
    check('Deadlock retry commits each logical update once',(int)row('SELECT session_version FROM users WHERE id=?',[$ids[0]])['session_version']===3 && (int)row('SELECT session_version FROM users WHERE id=?',[$ids[1]])['session_version']===3);
    check('Deadlock workers leave no open transaction',!in_array(true,array_column($results,'open'),true));

    $observer->beginTransaction();$hold=$observer->prepare('SELECT id FROM users WHERE id=? FOR UPDATE');$hold->execute([$ids[0]]);
    db()->exec('SET SESSION innodb_lock_wait_timeout=1'); $attempts=0;$busy=false;
    try {
        transaction(function()use($ids,&$attempts){++$attempts;query('UPDATE users SET name=? WHERE id=?',['Blocked update',$ids[0]]);},true,3);
    } catch (ApiError $error) { $busy=$error->status===503; }
    finally { $observer->rollBack();db()->exec('SET SESSION innodb_lock_wait_timeout=3'); }
    check('Real lock wait exhaustion stops after three attempts with safe 503',$attempts===3 && $busy);
    check('Exhausted lock retries preserve data and leave no open transaction',row('SELECT name FROM users WHERE id=?',[$ids[0]])['name']==='Transaction fixture' && !db()->inTransaction());
    // A lost connection must never be treated as a safe-to-replay deadlock.
    $connectionError=new PDOException('Synthetic ambiguous connection loss');$connectionError->errorInfo=['HY000',2006,''];
    check('Ambiguous connection failures are not retried',!transient_transaction_error($connectionError));
} catch (Throwable $error) {
    if (!array_filter($checks,fn($item)=>!$item['passed'])) $checks[]=['name'=>'Transaction suite completed','passed'=>false];
    throw $error;
} finally {
    if ($observer->inTransaction()) $observer->rollBack();
    foreach ($ids as $id) query('DELETE FROM users WHERE id=?',[$id]);
    if (isset($gate)) { @unlink($gate.'/a');@unlink($gate.'/b');@rmdir($gate); }
    $report=['checks'=>$checks,'passed'=>count(array_filter($checks,fn($c)=>$c['passed'])),'failed'=>count(array_filter($checks,fn($c)=>!$c['passed']))];
    file_put_contents($root.'/.local/test-results/stage2-transactions.json',json_encode($report,JSON_PRETTY_PRINT)."\n");
    echo json_encode(['passed'=>$report['passed'],'failed'=>$report['failed']])."\n";
}
