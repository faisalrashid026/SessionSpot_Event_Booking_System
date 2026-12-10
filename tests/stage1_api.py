"""Stage 1 authorization, persistence, provenance and security over real HTTP/SQL.
Run after backend_api.py, only in its guarded, disposable verification app.
"""
import http.cookiejar, json, secrets, subprocess, urllib.request, urllib.error
from runtime_env import ROOT, BASE, PHP, REPORT

context = json.loads((ROOT/'.local/test-context.json').read_text())
checks = []
def check(name, condition):
    checks.append({'name':name, 'passed':bool(condition)})
    if not condition: raise AssertionError(name)

class Client:
    def __init__(self, email=None, password=None):
        self.http=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.token=''; self.state()
        if email: self.good('login', {'email':email,'password':password})
    def call(self, action, body=None, token=True):
        request=urllib.request.Request(BASE+'/api/index.php?action='+action, data=None if body is None else json.dumps(body).encode(), headers={'Content-Type':'application/json','X-CSRF-Token':self.token if token else ''})
        try: response=self.http.open(request); status=response.status
        except urllib.error.HTTPError as error: response=error; status=error.code
        data=json.load(response); self.token=data.get('csrf',self.token); return status,data
    def good(self, action, body=None):
        status,data=self.call(action,body)
        assert status==200 and data['ok'], (action,status,data.get('error'))
        return data['result']
    def state(self): return self.good('bootstrap')

def php(code, *arguments, options=()):
    return subprocess.check_output([PHP,*options,'-r',"require $argv[1].'/server/bootstrap.php'; "+code,str(ROOT),*arguments],text=True).strip()

try:
    guest=Client(); attendee=Client(context['attendeeEmail'],context['password']); admin=Client(context['adminEmail'],context['password'])
    original=admin.state()['siteSettings']; settings={'registrationsOpen':False,'notice':'Stage 1 notice <strong>shown as plain text</strong>'}
    check('Guest cannot save admin settings',guest.call('admin-settings',settings)[0]==401)
    check('Ordinary account cannot save admin settings',attendee.call('admin-settings',settings)[0]==403)
    check('Admin settings require CSRF',admin.call('admin-settings',settings,token=False)[0]==403)
    admin.good('admin-settings',settings)
    fresh=Client(context['adminEmail'],context['password'])
    check('Settings persist across independent authenticated sessions',fresh.state()['siteSettings']==settings)
    check('Public bootstrap exposes only allowlisted public settings',guest.state()['siteSettings']==settings)
    for invalid in [{'registrationsOpen':'false','notice':''},{'registrationsOpen':True,'notice':'x'*501},{'registrationsOpen':True,'notice':[]},{'registrationsOpen':True,'notice':'','db_password':'bad'}]:
        check('Invalid or unknown setting rejected atomically: '+str(len(checks)),admin.call('admin-settings',invalid)[0]==422 and admin.state()['siteSettings']==settings)
    email='stage1-'+secrets.token_hex(6)+'@example.com'; password='Stage1-'+secrets.token_hex(10)+'1'
    registration={'name':'Stage One Tester','email':email,'password':password,'confirm':password,'terms':True,'accountType':'individual'}
    check('Closed registration enforced on server',guest.call('register',registration)[0]==403)
    check('Existing accounts still sign in while registration is closed',Client(context['attendeeEmail'],context['password']).state()['currentUserId'] is not None)
    event=context['eventId']
    reference=attendee.good('reserve',{'eventId':event,'items':{'free':1},'details':{'name':'Stage One Tester','email':context['attendeeEmail']},'submissionId':secrets.token_hex(16)})
    check('Existing reservation and cancellation work while registration is closed',attendee.good('cancel',{'id':reference}) is True)
    admin.good('admin-settings',{'registrationsOpen':True,'notice':settings['notice']})
    user=guest.good('register',registration)
    record=json.loads(php("echo json_encode(row('SELECT id,created_by,creation_source FROM users WHERE id=?',[$argv[2]]));",user['id']))
    check('Self-registration records the actual new identity',record['id']==record['created_by'] and record['creation_source']=='self_registration')
    attendee.good('saved',{'id':event}); check('Save event persists through frontend API',event in attendee.state()['saved'])
    saved=json.loads(php("echo json_encode(row('SELECT created_by,creation_source FROM saved_events WHERE user_id=? AND event_id=?',[$argv[2],$argv[3]]));",attendee.state()['currentUserId'],event))
    check('Saved event creator is the authenticated account',saved['created_by']==attendee.state()['currentUserId'] and saved['creation_source']=='authenticated')
    attendee.good('saved',{'id':event}); check('Unsave retains composite identity behavior',event not in attendee.state()['saved'])
    check('Administrator sees recent activity',any(a['action']=='admin.settings' for a in admin.state()['auditLog']))
    check('Activity is not disclosed to guests or ordinary accounts',guest.state()['auditLog']==[] and attendee.state()['auditLog']==[])
    encoded=json.dumps(guest.state())
    check('Public state excludes security hashes, credentials and rate-limit buckets',all(key not in encoded for key in ['token_hash','password_hash','db_password','bucket','creation_source']))
    # A real reset request is generated with a local no-op mail transport only.
    # This tests provenance, not delivery. The isolated config is always restored.
    code="""$file=$argv[1].'/server/config.local.php'; $original=file_get_contents($file); $c=require $file; $c['mail_enabled']=true; $c['mail_from']='no-reply@example.com'; file_put_contents($file,'<?php return '.var_export($c,true).';'); try { require $argv[1].'/server/accounts.php'; $_SESSION=[]; request_reset(['email'=>$argv[2]]); echo json_encode(row('SELECT created_by,creation_source FROM password_resets WHERE user_id=(SELECT id FROM users WHERE email=?)',[$argv[2]])); } finally { file_put_contents($file,$original); }"""
    reset=json.loads(php(code,email,options=('-d','sendmail_path=/usr/bin/true')))
    check('Unauthenticated reset does not falsely attribute creation to account owner',reset['created_by'] is None and reset['creation_source']=='unauthenticated')
    throttle_email='missing-'+secrets.token_hex(6)+'@example.com'
    statuses=[guest.call('login',{'email':throttle_email,'password':'Incorrect123'})[0] for _ in range(11)]
    check('Login rate limiting still returns 429 after ten failed attempts',statuses==[401]*10+[429])
    rate=json.loads(php("echo json_encode(row('SELECT created_by,creation_source,created_at,id FROM rate_limits ORDER BY attempts DESC LIMIT 1'));") )
    check('Security buckets have IDs, timestamps and truthful system provenance',rate['id'] and rate['created_at'] and rate['created_by'] is None and rate['creation_source']=='system')
    metadata=json.loads(php("echo json_encode(query('SELECT id,created_by,creation_source,updated_by FROM admin_settings ORDER BY setting_key')->fetchAll());"))
    check('Settings updates preserve system creation and record actual editor',all(r['created_by'] is None and r['creation_source']=='system' and r['updated_by']==admin.state()['currentUserId'] for r in metadata))
    before=json.loads(php("echo json_encode(query('SELECT id FROM events')->fetchAll());"))
    seed=[PHP,str(ROOT/'scripts/seed_samples.php'),'--owner='+context['organizationEmail'],'--yes']
    subprocess.run(seed,check=True,capture_output=True)
    samples=json.loads(php("echo json_encode(query(\"SELECT created_by,creation_source FROM events WHERE title LIKE 'Sample — %'\")->fetchAll());"))
    check('Trusted CLI sample seed records system provenance without impersonating owner',len(samples)==2 and all(s['created_by'] is None and s['creation_source']=='system' for s in samples))
    subprocess.run(seed,check=True,capture_output=True)
    check('Repeated sample seed preserves existing events',json.loads(php("echo json_encode(row('SELECT COUNT(*) AS n FROM events'));"))['n']==len(before)+2)
    admin.good('admin-settings',original)
    check('Restoring settings persists',Client().state()['siteSettings']==original)
finally:
    result={'checks':checks,'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks)}
    (REPORT/'stage1-api-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'passed':result['passed'],'failed':result['failed']}))
