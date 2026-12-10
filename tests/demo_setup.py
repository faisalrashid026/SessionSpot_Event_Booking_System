"""Reproduce the CLI demo from source alone in an independent private installation.
This never targets the instructor's running demo or the regression-fixture database.
"""
from pathlib import Path
import hashlib, http.cookiejar, json, os, re, secrets, subprocess, urllib.error, urllib.request

ROOT=Path(os.environ.get('SESSIONSPOT_DEMO_ROOT','')).resolve()
BASE=os.environ.get('SESSIONSPOT_DEMO_URL','').rstrip('/')
PHP=os.environ.get('SESSIONSPOT_PHP','/Applications/XAMPP/xamppfiles/bin/php')
if not BASE or not os.environ.get('SESSIONSPOT_DEMO_ROOT'):raise SystemExit('Set explicit SESSIONSPOT_DEMO_ROOT and SESSIONSPOT_DEMO_URL for a fresh reproduction extraction.')
CONFIG=ROOT/'server/config.local.php'
config=json.loads(subprocess.check_output([PHP,'-r','echo json_encode(require $argv[1]);',str(CONFIG)],text=True))
database=re.search(r'dbname=([^;]+)',config['dsn']).group(1)
if not re.fullmatch(r'sessionspot_demo_[A-Za-z0-9_]+',database) or 'unix_socket='+str(ROOT/'.local/mysql.sock')+';' not in config['dsn'] or config['base_url'].rstrip('/')!=BASE:raise SystemExit('Refusing a non-isolated demo reproduction target.')
checks=[];report=ROOT/'.local/demo-test-results.json'
def check(name,passed):
    checks.append({'name':name,'passed':bool(passed)})
    if not passed:raise AssertionError(name)
def write_config(value):
    code="file_put_contents($argv[1], '<?php return '.var_export(json_decode(stream_get_contents(STDIN),true),true).';'); chmod($argv[1],0600);"
    subprocess.run([PHP,'-r',code,str(CONFIG)],input=json.dumps(value),text=True,capture_output=True,check=True)
def sql(statement):
    result=subprocess.run([str(Path(PHP).with_name('mysql')),'--no-defaults','--socket='+str(ROOT/'.local/mysql.sock'),'-u','root','-N','-B',database],input=statement,text=True,capture_output=True,check=True)
    return result.stdout.strip()
def seed(*extra,secret=None):
    return subprocess.run([PHP,str(ROOT/'scripts/seed_demo.php'),'--database='+database,'--yes','--json',*extra],input=secret,text=True,capture_output=True)
class Client:
    def __init__(self):
        self.http=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()));self.csrf='';self.state()
    def call(self,action,body=None):
        req=urllib.request.Request(BASE+'/api/index.php?action='+action,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json','X-CSRF-Token':self.csrf})
        try:response=self.http.open(req,timeout=20);status=response.status
        except urllib.error.HTTPError as error:response=error;status=error.code
        data=json.load(response);self.csrf=data.get('csrf',self.csrf);return status,data
    def good(self,action,body=None):
        status,data=self.call(action,body);assert status==200 and data['ok'],(action,status,data.get('error'));return data['result']
    def state(self):return self.good('bootstrap')
def snapshot():
    return {table:sql('SELECT * FROM `'+table+'` ORDER BY id;') for table in sql('SHOW TABLES;').splitlines()}

try:
    check('Default local launcher keeps demo initialization disabled',seed().returncode!=0 and sql('SELECT COUNT(*) FROM users;')=='0')
    config.update(demo_enabled=True,app_env='production');write_config(config)
    check('Production mode refuses demonstration setup',seed().returncode!=0 and sql('SELECT COUNT(*) FROM users;')=='0')
    config.update(app_env='local');write_config(config)
    wrong=subprocess.run([PHP,str(ROOT/'scripts/seed_demo.php'),'--database=unintended','--yes'],capture_output=True,text=True)
    check('Exact database confirmation is mandatory',wrong.returncode!=0 and sql('SELECT COUNT(*) FROM users;')=='0')
    public={**config,'base_url':'https://example.test'};write_config(public)
    check('Non-loopback application URL is refused',seed().returncode!=0)
    write_config(config)
    unrelated=secrets.token_hex(16);collision=secrets.token_hex(16)
    sql(f"INSERT INTO users (id,name,email,password_hash,creation_source) VALUES ('{unrelated}','Unrelated preserved fixture','unrelated@example.test','not-a-login-hash','system'),('{collision}','Reserved email fixture','attendee@example.test','not-a-login-hash','system');")
    before=snapshot();check('Reserved demo email collision refuses before changing records',seed().returncode!=0 and snapshot()==before)
    sql(f"DELETE FROM users WHERE id='{collision}';")
    unrelated_before=sql(f"SELECT * FROM users WHERE id='{unrelated}';")
    # A broken distribution must not leave partially seeded accounts or images.
    pristine=snapshot();poster_snapshot={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'storage/posters').glob('*.png')}
    missing=ROOT/'assets/demo/posters/bootcamp.png';held=missing.with_suffix('.held');missing.rename(held)
    try:interrupted=seed()
    finally:held.rename(missing)
    check('Missing poster rolls back all database writes and newly installed images',interrupted.returncode!=0 and snapshot()==pristine and poster_snapshot=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'storage/posters').glob('*.png')})
    supplied='LocalDemo-'+secrets.token_hex(10)+'1!'
    prior_posters={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'storage/posters').glob('*.png')}
    initialized=seed('--password-stdin',secret=supplied);assert initialized.returncode==0,initialized.stderr
    data=json.loads(initialized.stdout)
    check('Committed source files initialize the complete dataset',data['created'] and data['counts']=={'users':7,'organizations':3,'events':14,'ticket_types':24,'bookings':27} and data['bookingItems']==29 and data['savedEvents']==11)
    check('Provided demonstration-only password is securely hashed',all(a['password']==supplied for a in data['accounts']) and supplied not in sql('SELECT password_hash FROM users;'))
    check('Unrelated existing records are preserved exactly',unrelated_before==sql(f"SELECT * FROM users WHERE id='{unrelated}';"))
    check('No recovery tokens or security buckets are seeded',sql('SELECT (SELECT COUNT(*) FROM password_resets),(SELECT COUNT(*) FROM rate_limits);')=='0\t0')
    check('Synthetic history has consistent booking/event chronology',sql('SELECT COUNT(*) FROM bookings b JOIN events e ON e.id=b.event_id WHERE b.created_at>e.starts_at OR (b.cancelled_at IS NOT NULL AND b.cancelled_at<b.created_at);')=='0')
    check('Inventory equals confirmed line-item quantities',sql("SELECT COUNT(*) FROM ticket_types t LEFT JOIN (SELECT i.ticket_type_id,SUM(i.quantity) qty FROM booking_items i JOIN bookings b ON b.id=i.booking_id WHERE b.status='Confirmed' GROUP BY i.ticket_type_id) q ON q.ticket_type_id=t.id WHERE t.sold<>COALESCE(q.qty,0) OR t.sold>t.capacity;")=='0')
    check('All seeded creation provenance is system-generated',all(sql(f'SELECT COUNT(*) FROM `{table}` WHERE created_by IS NOT NULL OR creation_source<>\'system\';')=='0' for table in ['users','organizations','events','ticket_types','bookings','booking_items','saved_events','audit_log']))
    check('Fourteen distinct original PNG posters are committed and installed',len(list((ROOT/'assets/demo/posters').glob('*.png')))==14 and len({hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'assets/demo/posters').glob('*.png')})==14 and len(set(p.name for p in (ROOT/'storage/posters').glob('*.png'))-set(prior_posters))==14 and all(hashlib.sha256((ROOT/'storage/posters'/name).read_bytes()).hexdigest()==value for name,value in prior_posters.items()))
    before=snapshot();installed={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'storage/posters').glob('*.png')}
    repeated=seed();assert repeated.returncode==0,repeated.stderr
    check('Repeated seed preserves all rows, timestamps, passwords and posters',not json.loads(repeated.stdout)['created'] and snapshot()==before and installed=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'storage/posters').glob('*.png')})
    clients={}
    for account in data['accounts']:
        client=Client();identity=client.good('login',{'email':account['email'],'password':supplied});clients[account['email']]=client
        check('Actual authentication: '+account['email'],identity['email']==account['email'] and identity['role']==account['role'])
    admin=clients['admin@example.test'];state=admin.state()
    check('Admin sees real organizations, events, bookings, settings and safe audit',len(state['organizations'])==3 and len(state['events'])==14 and len(state['bookings'])==27 and state['siteSettings']['registrationsOpen'] and any(a['action']=='demo.initialize' for a in state['auditLog']))
    for event in state['events']:
        response=admin.http.open(BASE+'/'+event['posterImage']);blob=response.read()
        check('Protected PNG poster delivered: '+event['title'],response.headers.get_content_type()=='image/png' and blob.startswith(b'\x89PNG'))
    guest=Client().state();check('Discovery has populated published upcoming events and no draft/past/archive leakage',len(guest['events'])==11 and all(e['status']=='Published' for e in guest['events']))
    for address in ['organizer@example.test','education@example.test','business@example.test','community@example.test']:
        view=clients[address].state();mine=[e for e in view['events'] if e['ownerId']==view['currentUserId']]
        check('Organizer dashboard has owned events and attendees: '+address,bool(mine) and any(b['eventId'] in {e['id'] for e in mine} for b in view['bookings']))
    attendee=clients['attendee@example.test'];view=attendee.state();mine=[b for b in view['bookings'] if b['ownerId']==view['currentUserId']]
    check('Primary attendee has upcoming, past, cancelled, mixed, free and venue-payment bookings',len(mine)==10 and any(b['status']=='Cancelled' for b in mine) and any(b['eventId']==data['events']['arts'] for b in mine) and any(len(b['items'])>1 for b in mine) and any(b['total']==0 for b in mine) and any(b['paymentStatus']=='DueAtVenue' for b in mine) and len(view['saved'])==4)
    last=next(e for e in guest['events'] if e['id']==data['events']['last-seat']);coffee=next(e for e in guest['events'] if e['id']==data['events']['coffee'])
    check('Dedicated concurrency event has exactly one remaining seat',sum(t['capacity']-t['sold'] for t in last['tickets'])==1)
    check('Sold-out event has no remaining inventory',all(t['capacity']==t['sold'] for t in coffee['tickets']))
    target=data['events']['skills'];available=next(e for e in attendee.state()['events'] if e['id']==target)['tickets'][0]['sold']
    booking=attendee.good('reserve',{'eventId':target,'items':{'general':1},'details':view['profile'],'submissionId':secrets.token_hex(16)})
    check('Existing reservation service books real demonstration inventory',next(e for e in attendee.state()['events'] if e['id']==target)['tickets'][0]['sold']==available+1)
    attendee.good('cancel',{'id':booking});check('Cancellation restores demo stock and preserves history',next(e for e in attendee.state()['events'] if e['id']==target)['tickets'][0]['sold']==available and next(b for b in attendee.state()['bookings'] if b['id']==booking)['status']=='Cancelled')
    # Deliberate changes must survive another seed: names, settings, unsaves and history.
    attendee.good('profile',{'name':'Alex Morgan Edited','email':'attendee@example.test'})
    attendee.good('saved',{'id':data['events']['market']})
    admin.good('admin-settings',{'registrationsOpen':False,'notice':'Operator edit must survive.'})
    before=snapshot();again=seed();assert again.returncode==0,again.stderr
    check('Seed rerun preserves operator edits, settings, unsaves and new bookings',snapshot()==before)
    check('Private credentials remain owner-only and unavailable over HTTP',(ROOT/'.local'/('demo-credentials-'+database+'.json')).stat().st_mode&0o777==0o600)
    try:admin.http.open(BASE+'/.local/demo-credentials-'+database+'.json');denied=False
    except urllib.error.HTTPError as error:denied=error.code in [403,404]
    check('Demonstration credentials cannot be fetched through Apache',denied)
    admin.good('admin-settings',{'registrationsOpen':True,'notice':'Reproduction-only demo; operator edits were verified.'})
except BaseException:
    if not any(not item['passed'] for item in checks):checks.append({'name':'Demo reproduction suite completed','passed':False})
    raise
finally:
    result={'checks':checks,'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks)}
    report.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'passed':result['passed'],'failed':result['failed']}))
