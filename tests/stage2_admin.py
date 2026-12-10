"""Administrator revocation races, using only the guarded isolated test database."""
import concurrent.futures, http.cookiejar, json, secrets, subprocess, time, urllib.error, urllib.request
from pathlib import Path
from runtime_env import ROOT, BASE, PHP, REPORT, database

checks=[]
def check(name, condition):
    checks.append({'name':name,'passed':bool(condition)})
    if not condition:raise AssertionError(name)
def sql(statement):
    result=subprocess.run([str(Path(PHP).with_name('mysql')),'--no-defaults','--socket='+str(ROOT/'.local/mysql.sock'),'-u','root','-N','-B',database],input=statement,text=True,capture_output=True,check=True)
    return result.stdout.strip()
class Client:
    def __init__(self,email,password):
        self.http=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()));self.token='';self.call('bootstrap');assert self.call('login',{'email':email,'password':password})[0]==200
    def call(self,action,body=None):
        req=urllib.request.Request(BASE+'/api/index.php?action='+action,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json','X-CSRF-Token':self.token})
        try:response=self.http.open(req,timeout=20);status=response.status
        except urllib.error.HTTPError as error:response=error;status=error.code
        data=json.load(response);self.token=data.get('csrf',self.token);return status,data
    def id(self):return self.call('bootstrap')[1]['result']['currentUserId']

roles=[];holder=None
try:
    password='Administrator-'+secrets.token_hex(10)+'1';people=[]
    for name in ['First','Second']:
        address='stage2-admin-'+secrets.token_hex(5)+'@example.com'
        subprocess.run([PHP,str(ROOT/'scripts/manage.php'),'create-admin','--json-stdin'],input=json.dumps({'name':name+' Stage Two Administrator','email':address,'password':password}),text=True,capture_output=True,check=True)
        people.append(Client(address,password))
    first,second=people;a,b=first.id(),second.id()
    roles=[line.split('\t') for line in sql("SELECT id,role,status FROM users WHERE role='Admin';").splitlines()]
    # Only fixture roles in this disposable database are temporarily isolated;
    # every previous administrator's original role/status is restored below.
    sql(f"UPDATE users SET role='User' WHERE role='Admin' AND id NOT IN ('{a}','{b}');")
    code="$c=require $argv[1].'/server/config.local.php';$p=new PDO($c['dsn'],'root','');$p->beginTransaction();$p->query(\"SELECT id FROM users WHERE role='Admin' AND status='Active' ORDER BY id FOR UPDATE\")->fetchAll();echo \"locked\\n\";flush();fgets(STDIN);$p->commit();"
    holder=subprocess.Popen([PHP,'-r',code,str(ROOT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    assert holder.stdout.readline().strip()=='locked'
    def wait_for_waiters(count):
        deadline=time.monotonic()+1
        while time.monotonic()<deadline:
            if count==1 and int(sql('SELECT COUNT(*) FROM information_schema.INNODB_LOCK_WAITS;'))>=1:return True
            if count==2 and int(sql("SELECT COUNT(*) FROM information_schema.PROCESSLIST WHERE ID<>CONNECTION_ID() AND COMMAND<>'Sleep' AND INFO LIKE 'SELECT id FROM users WHERE role=%FOR UPDATE';"))>=2:return True
            time.sleep(.03)
        return False
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        demotion=pool.submit(first.call,'admin-user',{'id':b,'role':'User'})
        queued_first=wait_for_waiters(1)
        # This request passes its initial auth check before the queued demotion
        # commits, then waits behind it. It must not restore its own Admin role.
        promotion=pool.submit(second.call,'admin-user',{'id':b,'role':'Admin'})
        queued_second=wait_for_waiters(2)
        holder.stdin.write('\n');holder.stdin.flush()
        demoted=demotion.result();promoted=promotion.result()
    print(json.dumps({'queuedFirst':queued_first,'queuedSecond':queued_second,'demotionStatus':demoted[0],'promotionStatus':promoted[0],'demotionError':demoted[1].get('error'),'promotionError':promoted[1].get('error')}))
    check('Administrator requests actually queue behind the same row locks',queued_first and queued_second)
    check('Revoked in-flight administrator cannot restore its own privileges',demoted[0]==200 and promoted[0] in [401,403] and sql(f"SELECT role FROM users WHERE id='{b}';")=='User')
    check('Last active administrator is preserved after concurrent revocation',sql("SELECT COUNT(*) FROM users WHERE role='Admin' AND status='Active';")=='1')
    check('Last administrator cannot suspend or demote itself',first.call('admin-user',{'id':a,'status':'Suspended'})[0]==422 and first.call('admin-user',{'id':a,'role':'User'})[0]==422)
    check('Revoked session cannot mutate persistent settings',second.call('admin-settings',{'registrationsOpen':False,'notice':'Unauthorized'})[0] in [401,403])
except BaseException:
    if not any(not item['passed'] for item in checks):checks.append({'name':'Administrator race suite completed','passed':False})
    raise
finally:
    if holder:
        if holder.poll() is None:holder.stdin.close();holder.wait(timeout=10)
        holder.stdout.close();holder.stderr.close()
    for user,role,status in roles:sql(f"UPDATE users SET role='{role}',status='{status}' WHERE id='{user}';")
    result={'checks':checks,'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks)}
    (REPORT/'stage2-admin-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'passed':result['passed'],'failed':result['failed']}))
