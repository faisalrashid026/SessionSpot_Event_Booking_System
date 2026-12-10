"""Verify fresh schema, populated V1 migration, repeatability and backup restore.
All databases live in the guarded disposable application's private MariaDB.
"""
from pathlib import Path
import json, os, secrets, subprocess
from runtime_env import ROOT, PHP, REPORT

SOURCE=Path(__file__).resolve().parents[1]
MYSQL=str(Path(PHP).with_name('mysql'))
checks=[]
tables=['users','organizations','events','ticket_types','bookings','booking_items','password_resets','saved_events','audit_log','rate_limits','admin_settings']
def check(name, condition):
    checks.append({'name':name,'passed':bool(condition)})
    if not condition: raise AssertionError(name)
def sql(database, statement, expected=True):
    command=[MYSQL,'--no-defaults','--socket='+str(ROOT/'.local/mysql.sock'),'-u','root','--batch','--skip-column-names']
    if database: command.append(database)
    result=subprocess.run(command,input=statement,text=True,capture_output=True)
    if expected and result.returncode: raise AssertionError('Isolated SQL failed: '+result.stderr)
    return result.stdout.strip() if expected else result.returncode!=0
def metadata(database, label):
    check(label+': eleven InnoDB tables',set(sql(database,'SHOW TABLES;').splitlines())==set(tables) and sql(database,"SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND ENGINE='InnoDB';")=='11')
    for table in tables:
        fields=sql(database,f"SELECT COLUMN_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='{table}';").splitlines()
        check(label+': '+table+' mandatory attributes',all(name in fields for name in ['id','created_at','created_by','creation_source']))
        check(label+': '+table+' single ID primary key',sql(database,f"SELECT GROUP_CONCAT(COLUMN_NAME ORDER BY ORDINAL_POSITION) FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='{table}' AND CONSTRAINT_NAME='PRIMARY';")=='id')
        check(label+': '+table+' creator foreign key',sql(database,f"SELECT COUNT(*) FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='{table}' AND COLUMN_NAME='created_by' AND REFERENCED_TABLE_NAME='users';")=='1')
        check(label+': '+table+' populated IDs, timestamps and provenance',sql(database,f"SELECT COUNT(*) FROM `{table}` WHERE id IS NULL OR created_at IS NULL OR creation_source IS NULL;")=='0')

tag=secrets.token_hex(5)
database='sessionspot_test_stage1_migration_'+tag
restored='sessionspot_test_stage1_restore_'+tag
try:
    config_code="$c=require $argv[1]; preg_match('/dbname=([^;]+)/',$c['dsn'],$m); echo $m[1];"
    fresh=subprocess.check_output([PHP,'-r',config_code,str(ROOT/'server/config.local.php')],text=True)
    metadata(fresh,'Fresh schema')
    sql(None,f'CREATE DATABASE `{database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; CREATE DATABASE `{restored}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;')
    sql(database,(SOURCE/'tests/fixtures/v1-schema.sql').read_text())
    ids={name:str(i)*32 for i,name in enumerate(['user','organization','event','ticket','booking'],1)}
    u,o,e,t,b=[ids[name] for name in ids]
    sql(database,f"""
      INSERT INTO users (id,name,email,password_hash,created_at) VALUES ('{u}','Historical Tester','historical@example.com','unused-test-hash','2026-01-01 01:02:03');
      INSERT INTO organizations (id,owner_id,name,category,description) VALUES ('{o}','{u}','Historical Organization','Other','Preserve this description');
      INSERT INTO events (id,owner_id,organization_id,title,description,category,venue,location,event_date,start_time,end_time,starts_at,ends_at,status) VALUES ('{e}','{u}','{o}','Historical Event','Preserve event content','Community','Hall','Campus','2030-01-01','10:00','11:00','2030-01-01 18:00','2030-01-01 19:00','Published');
      INSERT INTO ticket_types (id,event_id,client_key,name,price_cents,capacity,sold) VALUES ('{t}','{e}','general','General admission',1250,10,2);
      INSERT INTO bookings (id,reference,user_id,event_id,attendee_name,attendee_email,payment_status,total_cents,idempotency_key,request_hash) VALUES ('{b}','SS-HISTORICAL','{u}','{e}','Historical Tester','historical@example.com','DueAtVenue',2500,'historical-request','{'a'*64}');
      INSERT INTO booking_items VALUES ('{b}','{t}',2,1250,'General admission');
      INSERT INTO saved_events VALUES ('{u}','{e}');
      INSERT INTO password_resets (token_hash,user_id,expires_at) VALUES ('{'b'*64}','{u}','2030-01-01 00:00:00');
      INSERT INTO audit_log (actor_id,action,target_id) VALUES ('{u}','event.save','{e}');
      INSERT INTO rate_limits VALUES ('{'c'*64}',4,'2030-01-01 00:00:00');
    """)
    original={}
    for table in tables[:-1]:
        fields=sql(database,f"SHOW COLUMNS FROM `{table}`;")
        columns=[line.split('\t')[0] for line in fields.splitlines()]
        select='SELECT '+','.join('`'+column+'`' for column in columns)+f' FROM `{table}`;'
        original[table]=(select,sql(database,select))
    foreign_sql="SELECT TABLE_NAME,COLUMN_NAME,REFERENCED_TABLE_NAME,REFERENCED_COLUMN_NAME FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA=DATABASE() AND REFERENCED_TABLE_NAME IS NOT NULL ORDER BY TABLE_NAME,COLUMN_NAME;"
    foreign_before=set(sql(database,foreign_sql).splitlines())
    private=ROOT/'.local/migration-test-config.php'
    writer="file_put_contents($argv[1], '<?php return '.var_export(['dsn'=>$argv[2],'db_user'=>'root','db_password'=>''],true).';'); chmod($argv[1],0600);"
    subprocess.run([PHP,'-r',writer,str(private),f'mysql:unix_socket={ROOT}/.local/mysql.sock;dbname={database};charset=utf8mb4'],check=True)
    migration=[PHP,str(SOURCE/'scripts/migrate_stage1.php'),'--config='+str(private)]
    preview=subprocess.run(migration,check=True,text=True,capture_output=True)
    check('Migration preview makes no schema changes',len(sql(database,'SHOW TABLES;').splitlines())==10)
    before=set((SOURCE/'.local/migration-backups').glob('*.sql'))
    subprocess.run([*migration,'--apply'],check=True,text=True,capture_output=True)
    metadata(database,'Migrated schema')
    check('Every original column and value survives migration',all(sql(database,select)==value for select,value in original.values()))
    check('Every original foreign key survives migration',foreign_before<=set(sql(database,foreign_sql).splitlines()))
    check('Unknown historical creators remain NULL and explicitly unknown',all(sql(database,f"SELECT COUNT(*) FROM `{table}` WHERE created_by IS NOT NULL OR creation_source<>'legacy_unknown';")=='0' for table in tables[:-1]))
    check('Known historical timestamp remains exact',sql(database,'SELECT created_at FROM users;')=='2026-01-01 01:02:03')
    check('Existing throttle attempts and deadlines survive',sql(database,'SELECT attempts,resets_at FROM rate_limits;')=='4\t2030-01-01 00:00:00')
    for table in ['booking_items','saved_events','password_resets','rate_limits']:
        # New ID must not bypass the original composite/hash/bucket uniqueness.
        columns=sql(database,f'SHOW COLUMNS FROM `{table}`;').splitlines()
        names=[line.split('\t')[0] for line in columns]
        projection=','.join("LOWER(REPLACE(UUID(),'-',''))" if name=='id' else '`'+name+'`' for name in names)
        check(table+': original uniqueness is still enforced',sql(database,f'INSERT INTO `{table}` SELECT {projection} FROM `{table}`;',expected=False))
    check('Creator foreign key rejects fabricated identities',sql(database,f"UPDATE events SET created_by='{'f'*32}';",expected=False))
    snapshot={table:sql(database,f'SELECT * FROM `{table}` ORDER BY id;') for table in tables}
    sql(database,"UPDATE admin_settings SET setting_value='0' WHERE setting_key='registrations_open';")
    snapshot['admin_settings']=sql(database,'SELECT * FROM admin_settings ORDER BY id;')
    subprocess.run([*migration,'--apply'],check=True,text=True,capture_output=True)
    check('Repeated migration preserves IDs, timestamps, values and settings',all(sql(database,f'SELECT * FROM `{table}` ORDER BY id;')==value for table,value in snapshot.items()))
    backups=set((SOURCE/'.local/migration-backups').glob('*.sql'))-before
    first=min(backups,key=lambda path:path.stat().st_mtime_ns)
    check('Backup is private and nonempty',first.stat().st_size>1000 and first.stat().st_mode&0o777==0o600)
    sql(restored,first.read_text())
    check('Consistent backup restores all original tables and records into empty database',len(sql(restored,'SHOW TABLES;').splitlines())==10 and all(sql(restored,select)==value for select,value in original.values()))
    # The unrelated original five-table installation is deliberately unsupported.
    legacy='sessionspot_test_stage1_legacy_'+tag
    sql(None,f'CREATE DATABASE `{legacy}`;')
    sql(legacy,'CREATE TABLE users (id INT PRIMARY KEY);')
    subprocess.run([PHP,'-r',writer,str(private),f'mysql:unix_socket={ROOT}/.local/mysql.sock;dbname={legacy};charset=utf8mb4'],check=True)
    refused=subprocess.run([*migration,'--apply'],text=True,capture_output=True)
    check('Unsupported legacy schema is refused without alterations',refused.returncode!=0 and sql(legacy,'SHOW TABLES;')=='users')
finally:
    result={'checks':checks,'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks),'note':'Only randomly named databases inside the guarded test instance were used; retained for inspection.'}
    (REPORT/'stage1-database-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'passed':result['passed'],'failed':result['failed']}))
