"""Real HTTP concurrency, rollback, recovery and administrator regression checks.
Run after backend_api.py in its guarded isolated verification application.
"""
import concurrent.futures, hashlib, http.cookiejar, json, secrets, subprocess, threading, time, urllib.error, urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from runtime_env import ROOT, BASE, PHP, REPORT, database

checks=[]; ctx=json.loads((ROOT/'.local/test-context.json').read_text())
MYSQL=str(__import__('pathlib').Path(PHP).with_name('mysql'))
def check(name, condition):
    checks.append({'name':name,'passed':bool(condition)})
    if not condition: raise AssertionError(name)
def sql(statement):
    result=subprocess.run([MYSQL,'--no-defaults','--socket='+str(ROOT/'.local/mysql.sock'),'-u','root','-N','-B',database],input=statement,text=True,capture_output=True)
    if result.returncode: raise AssertionError('Isolated SQL failed: '+result.stderr)
    return result.stdout.strip()
def cli(command,data):
    result=subprocess.run([PHP,str(ROOT/'scripts/manage.php'),command,'--json-stdin'],input=json.dumps(data),text=True,capture_output=True)
    if result.returncode: raise AssertionError('Private test CLI failed: '+result.stderr)
    return result.stdout.strip()
class Client:
    def __init__(self,email=None,password=None):
        self.jar=http.cookiejar.CookieJar();self.http=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar));self.token='';self.state()
        if email:self.good('login',{'email':email,'password':password})
    def call(self,action,body=None,csrf=True):
        request=urllib.request.Request(BASE+'/api/index.php?action='+action,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json','X-CSRF-Token':self.token if csrf else ''})
        try:response=self.http.open(request,timeout=20);status=response.status
        except urllib.error.HTTPError as error:response=error;status=error.code
        data=json.load(response);self.token=data.get('csrf',self.token);return status,data
    def good(self,action,body=None):
        status,data=self.call(action,body);assert status==200 and data['ok'],(action,status,data.get('error'));return data['result']
    def state(self):return self.good('bootstrap')

def hold_and_race(event, operations):
    # Hold the real event row until both independent HTTP transactions are
    # visibly waiting in InnoDB, rather than just starting two Python threads.
    code="$c=require $argv[1].'/server/config.local.php';$p=new PDO($c['dsn'],'root','');$p->beginTransaction();$q=$p->prepare('SELECT id FROM events WHERE id=? FOR UPDATE');$q->execute([$argv[2]]);echo \"locked\\n\";flush();fgets(STDIN);$p->commit();"
    holder=subprocess.Popen([PHP,'-r',code,str(ROOT),event],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    assert holder.stdout.readline().strip()=='locked'
    try:
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            futures=[pool.submit(operation) for operation in operations]
            deadline=time.monotonic()+5; waiting=0
            while time.monotonic()<deadline:
                waiting=int(sql('SELECT COUNT(*) FROM information_schema.INNODB_LOCK_WAITS;'))
                if waiting>=2:break
                time.sleep(.03)
            holder.stdin.write('\n');holder.stdin.flush()
            results=[future.result() for future in futures]
        return waiting,results
    finally:
        if holder.poll() is None:holder.stdin.close();holder.wait(timeout=10)
        holder.stdout.close();holder.stderr.close()

def fields(capacity=1):
    return {'title':'Stage Two Transaction Workshop '+secrets.token_hex(4),'description':'Disposable event for transaction and recovery regression verification.','category':'Education','location':'Isolated test campus','venue':'Test hall','date':(datetime.now(ZoneInfo('America/Vancouver')).date()+timedelta(days=40)).isoformat(),'time':'10:00 AM – 12:00 PM','status':'Published','tickets':[{'id':'general','name':'General admission','price':12.5,'capacity':capacity,'description':'Workshop ticket'},{'id':'free','name':'Free ticket','price':0,'capacity':4,'description':'Free access'}]}
def reservation(event, client, quantities=None, key=None):
    profile=client.state()['profile']
    return {'eventId':event,'items':quantities or {'general':1},'details':profile,'submissionId':key or secrets.token_hex(16)}
def issue(email):return cli('issue-reset',{'email':email}).split('#token=')[1]
def expire_session(client, absolute=False):
    session=next(cookie.value for cookie in client.jar if cookie.name=='sessionspot_session')
    code="ini_set('session.save_path',$argv[1].'/.local');session_name('sessionspot_session');$d=json_decode(stream_get_contents(STDIN),true);session_id($d['id']);session_start();if($d['absolute']){$_SESSION['created_at']=time()-43201;$_SESSION['last_seen']=time();}else{$_SESSION['last_seen']=time()-1801;}session_write_close();"
    subprocess.run([PHP,'-r',code,str(ROOT)],input=json.dumps({'id':session,'absolute':absolute}),text=True,capture_output=True,check=True)

try:
    owner=Client(ctx['organizationEmail'],ctx['password'])
    race_password='Race-'+secrets.token_hex(10)+'1'
    racers=[]
    for i in range(2):
        racer=Client();address='stage2-racer-'+secrets.token_hex(5)+'@example.com'
        racer.good('register',{'name':'Stage Two Racer','email':address,'password':race_password,'confirm':race_password,'terms':True})
        racer.good('login',{'email':address,'password':race_password});racers.append((racer,address))
    first,second=[client for client,address in racers]
    f=fields();event=owner.good('event',{'id':None,'fields':f});p1=reservation(event,first);p2=reservation(event,second)
    waiting,results=hold_and_race(event,[lambda:first.call('reserve',p1),lambda:second.call('reserve',p2)])
    check('Two independent authenticated sessions actually overlap in InnoDB',waiting>=2 and next(iter(first.jar)).value!=next(iter(second.jar)).value)
    check('One remaining ticket produces exactly one success and one conflict',sorted(status for status,data in results)==[200,409])
    check('One-ticket race commits one booking, item and allocation',sql(f"SELECT (SELECT COUNT(*) FROM bookings WHERE event_id='{event}' AND status='Confirmed'),(SELECT COUNT(*) FROM booking_items i JOIN bookings b ON b.id=i.booking_id WHERE b.event_id='{event}'),(SELECT sold FROM ticket_types WHERE event_id='{event}' AND client_key='general');")=='1\t1\t1')
    # Same user, distinct cookies, identical payload: one durable logical booking.
    duplicate_a=Client(racers[0][1],race_password);duplicate_b=Client(racers[0][1],race_password);payload=reservation(event,duplicate_a,{'free':1})
    waiting,duplicates=hold_and_race(event,[lambda:duplicate_a.call('reserve',payload),lambda:duplicate_b.call('reserve',payload)])
    check('Independent-session duplicate submissions allocate once',waiting>=2 and all(s==200 for s,d in duplicates) and duplicates[0][1]['result']==duplicates[1][1]['result'] and sql(f"SELECT sold FROM ticket_types WHERE event_id='{event}' AND client_key='free';")=='1')
    reference=duplicates[0][1]['result']
    with concurrent.futures.ThreadPoolExecutor(2) as pool:cancelled=list(pool.map(lambda client:client.good('cancel',{'id':reference}),[duplicate_a,duplicate_b]))
    check('Concurrent cancellation restores stock exactly once',sorted(cancelled)==[False,True] and sql(f"SELECT sold FROM ticket_types WHERE event_id='{event}' AND client_key='free';")=='0')
    changed={**payload,'items':{'free':2}}
    check('Changed payload cannot reuse a cancelled idempotency key',first.call('reserve',changed)[0]==409)

    rollback_event=owner.good('event',{'id':None,'fields':fields(4)})
    broken=reservation(rollback_event,first,{'general':1,'free':1})
    counts=sql('SELECT (SELECT COUNT(*) FROM bookings),(SELECT COUNT(*) FROM booking_items),(SELECT COUNT(*) FROM audit_log);')
    # Fail the second item after the first item's allocation: actual SQL error.
    trigger='stage2_inject_'+secrets.token_hex(4)
    sql(f"DELIMITER //\nCREATE TRIGGER `{trigger}` BEFORE INSERT ON booking_items FOR EACH ROW BEGIN IF NEW.ticket_name='General admission' THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Isolated rollback probe'; END IF; END//\nDELIMITER ;\n")
    try:failure=first.call('reserve',broken)
    finally:sql(f'DROP TRIGGER `{trigger}`;')
    check('Booking-item failure cannot return a false confirmation',failure[0]==503 and not failure[1]['ok'])
    check('SQL error rolls back booking, all items, stock and audit',counts==sql('SELECT (SELECT COUNT(*) FROM bookings),(SELECT COUNT(*) FROM booking_items),(SELECT COUNT(*) FROM audit_log);') and sql(f"SELECT SUM(sold) FROM ticket_types WHERE event_id='{rollback_event}';")=='0')
    # Force the conditional UPDATE to match zero rows after validation/INSERT.
    sql(f"CREATE TRIGGER `{trigger}` BEFORE INSERT ON booking_items FOR EACH ROW UPDATE ticket_types SET sold=capacity WHERE id=NEW.ticket_type_id;")
    try:conditional=first.call('reserve',broken)
    finally:sql(f'DROP TRIGGER `{trigger}`;')
    check('Capacity-conditional update checks affected rows and rejects atomically',conditional[0]==409 and counts==sql('SELECT (SELECT COUNT(*) FROM bookings),(SELECT COUNT(*) FROM booking_items),(SELECT COUNT(*) FROM audit_log);') and sql(f"SELECT SUM(sold) FROM ticket_types WHERE event_id='{rollback_event}';")=='0')
    booked=first.good('reserve',broken)
    before=next(b for b in first.state()['bookings'] if b['id']==booked)
    f2=next(e for e in owner.state()['events'] if e['id']==rollback_event)
    edited=fields(4);edited.update(title=f2['title'],tickets=[{**t,'name':t['name']+' revised','price':99} for t in f2['tickets']])
    owner.good('event',{'id':rollback_event,'fields':edited})
    after=next(b for b in first.state()['bookings'] if b['id']==booked)
    check('Event edits preserve historical ticket names, prices and total',after['ticketNames']==before['ticketNames'] and after['prices']==before['prices'] and after['total']==before['total'])
    # A failed decrement after an earlier item must undo that earlier decrement.
    corrupt_id=sql(f"SELECT id FROM ticket_types WHERE event_id='{rollback_event}' ORDER BY id DESC LIMIT 1;")
    sql(f"UPDATE ticket_types SET sold=0 WHERE id='{corrupt_id}';")
    corrupt=sql(f"SELECT client_key,sold FROM ticket_types WHERE event_id='{rollback_event}' ORDER BY id;")
    check('Cancellation refuses inconsistent inventory and rolls back earlier decrements',first.call('cancel',{'id':booked})[0]==409 and corrupt==sql(f"SELECT client_key,sold FROM ticket_types WHERE event_id='{rollback_event}' ORDER BY id;") and next(b for b in first.state()['bookings'] if b['id']==booked)['status']=='Confirmed')
    sql(f"UPDATE ticket_types SET sold=1 WHERE id='{corrupt_id}';")
    first.good('cancel',{'id':booked})
    # Reserve two while the owner races a reduction from two seats to one.
    capacity_fields=fields(2);capacity_event=owner.good('event',{'id':None,'fields':capacity_fields});two=reservation(capacity_event,first,{'general':2});smaller={**capacity_fields,'tickets':[{**t,'capacity':1} if t['id']=='general' else t for t in capacity_fields['tickets']]}
    waiting,competing=hold_and_race(capacity_event,[lambda:first.call('reserve',two),lambda:owner.call('event',{'id':capacity_event,'fields':smaller})])
    statuses=[s for s,d in competing]
    check('Capacity edit racing a reservation preserves the capacity floor',waiting>=2 and statuses in ([200,422],[409,200]) and sql(f"SELECT COUNT(*) FROM ticket_types WHERE event_id='{capacity_event}' AND sold>capacity;")=='0')
    check('All ticket counts reconcile to confirmed booking-item quantities',sql("SELECT COUNT(*) FROM ticket_types t LEFT JOIN (SELECT i.ticket_type_id,SUM(i.quantity) qty FROM booking_items i JOIN bookings b ON b.id=i.booking_id WHERE b.status='Confirmed' GROUP BY i.ticket_type_id) q ON q.ticket_type_id=t.id WHERE t.sold<>COALESCE(q.qty,0);")=='0')

    recovery_email='stage2-recovery-'+secrets.token_hex(5)+'@example.com';old='Original-'+secrets.token_hex(10)+'1';new='Recovered-'+secrets.token_hex(10)+'2'
    recovery=Client();recovery.good('register',{'name':'Stage Two Recovery','email':recovery_email,'password':old,'confirm':old,'terms':True});recovery.good('login',{'email':recovery_email,'password':old});other_session=Client(recovery_email,old)
    expired=issue(recovery_email);sql("UPDATE password_resets SET expires_at=DATE_SUB(UTC_TIMESTAMP(),INTERVAL 1 SECOND) WHERE token_hash='"+hashlib.sha256(expired.encode()).hexdigest()+"';")
    change=lambda token:{'token':token,'password':new,'confirm':new}
    check('Expired reset token is rejected without changing the password',Client().call('reset',change(expired))[0]==422 and Client(recovery_email,old).state()['currentUserId'] is not None)
    for invalid in ['bad-format',secrets.token_hex(32)]:check('Invalid reset token rejected: '+str(len(checks)),Client().call('reset',change(invalid))[0]==422)
    replaced=issue(recovery_email);valid=issue(recovery_email)
    check('Issuing a new private link revokes earlier unused links',Client().call('reset',change(replaced))[0]==422)
    hashed=hashlib.sha256(valid.encode()).hexdigest()
    check('CLI stores only a token hash with system provenance',sql(f"SELECT creation_source,created_by IS NULL FROM password_resets WHERE token_hash='{hashed}';")=='system\t1' and valid not in json.dumps(Client().state()))
    with urllib.request.urlopen(BASE+'/reset-password.html#token='+valid) as page:html=page.read().decode()
    check('Existing reset webpage loads with password form and fragment handler','id="reset-form"' in html and 'name="confirm"' in html)
    guest=Client();check('Reset consumption requires CSRF',guest.call('reset',change(valid),csrf=False)[0]==403)
    guest.good('reset',change(valid))
    check('Reset revokes all prior authenticated sessions',recovery.state()['currentUserId'] is None and other_session.state()['currentUserId'] is None)
    check('Reset token is single-use',guest.call('reset',change(valid))[0]==422)
    check('Old password is rejected after recovery',Client().call('login',{'email':recovery_email,'password':old})[0]==401)
    recovered=Client(recovery_email,new);check('Recovered password signs in through normal login',recovered.state()['currentUserId'] is not None)
    pending=issue(recovery_email);latest='Changed-'+secrets.token_hex(10)+'3'
    recovered.good('password',{'current':new,'password':latest,'confirm':latest})
    check('An authenticated password change also revokes pending reset links',Client().call('reset',{'token':pending,'password':new,'confirm':new})[0]==422)
    expire_session(recovered);check('Idle session timeout clears authentication',recovered.state()['currentUserId'] is None)
    recovered.good('login',{'email':recovery_email,'password':latest});expire_session(recovered,True);check('Absolute session timeout clears authentication',recovered.state()['currentUserId'] is None)

    admin=Client(ctx['adminEmail'],ctx['password']);u=admin.state()['currentUserId']
    check('Administrator cannot demote or suspend itself',admin.call('admin-user',{'id':u,'role':'User'})[0]==422 and admin.call('admin-user',{'id':u,'status':'Suspended'})[0]==422)
    check('Non-admin cannot promote its own account',first.call('admin-user',{'id':first.state()['currentUserId'],'role':'Admin'})[0]==403)
    check('Restricted audit history excludes guests and ordinary accounts',bool(admin.state()['auditLog']) and Client().state()['auditLog']==[] and first.state()['auditLog']==[])
    for path in ['scripts/manage.php','tests/stage2_transactions.php','storage/posters/.htaccess']:
        try:response=urllib.request.urlopen(BASE+'/'+path);status=response.status;response.close()
        except urllib.error.HTTPError as error:status=error.code;error.close()
        check('Private recovery/test/upload path is denied: '+path,status in [403,404])
    # Preserve the fixture administrator's credential for existing follow-up tests.
    (ROOT/'.local/stage2-context.json').write_text(json.dumps({'eventId':event,'email':recovery_email,'password':latest}))
    (ROOT/'.local/stage2-context.json').chmod(0o600)
except BaseException:
    if not any(not check['passed'] for check in checks):checks.append({'name':'Stage 2 suite completed','passed':False})
    raise
finally:
    result={'checks':checks,'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks),'mail':'No external mail service used; private CLI issues recovery links.'}
    (REPORT/'stage2-api-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'passed':result['passed'],'failed':result['failed']}))
