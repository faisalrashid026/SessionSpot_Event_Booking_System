<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
require __DIR__.'/../server/bootstrap.php';
require __DIR__.'/../server/accounts.php';
require __DIR__.'/../server/events.php';
require __DIR__.'/demo_data.php';

function demo_time(DateTimeImmutable $anchor,int $days,string $time='10:00:00'): string {
    return (new DateTimeImmutable($anchor->modify(($days>=0?'+':'').$days.' days')->format('Y-m-d').' '.$time,new DateTimeZone('America/Vancouver')))->setTimezone(new DateTimeZone('UTC'))->format('Y-m-d H:i:s');
}
function demo_insert(string $table,string $id,array $fields,string $created): void {
    if(!in_array($table,['users','organizations','events','ticket_types','bookings','booking_items','saved_events'],true))throw new LogicException('Unknown fixture table.');
    $fields=['id'=>$id,...$fields,'created_at'=>$created,'created_by'=>null,'creation_source'=>'system'];
    $names=implode(',',array_map(fn($name)=>'`'.$name.'`',array_keys($fields)));
    query("INSERT INTO `$table` ($names) VALUES (".implode(',',array_fill(0,count($fields),'?')).')',array_values($fields));
}
function demo_validate(): void {
    $bad=(int)row("SELECT COUNT(*) n FROM ticket_types t LEFT JOIN (SELECT i.ticket_type_id,SUM(i.quantity) qty FROM booking_items i JOIN bookings b ON b.id=i.booking_id WHERE b.status='Confirmed' GROUP BY i.ticket_type_id) q ON q.ticket_type_id=t.id WHERE t.sold<>COALESCE(q.qty,0) OR t.sold>t.capacity OR t.sold<0")['n'];
    if($bad)throw new RuntimeException('Inventory does not reconcile. No automatic repair or reset will be performed.');
    $bad=(int)row("SELECT COUNT(*) n FROM bookings b LEFT JOIN (SELECT booking_id,SUM(quantity*unit_price_cents) total FROM booking_items GROUP BY booking_id) i ON i.booking_id=b.id WHERE i.total IS NULL OR b.total_cents<>i.total OR (b.total_cents=0 AND b.payment_status<>'Free') OR (b.total_cents>0 AND b.payment_status<>'DueAtVenue')")['n'];
    if($bad)throw new RuntimeException('Booking totals or payment terms are inconsistent.');
    $bad=(int)row('SELECT COUNT(*) n FROM booking_items i JOIN bookings b ON b.id=i.booking_id JOIN ticket_types t ON t.id=i.ticket_type_id WHERE b.event_id<>t.event_id')['n'];
    if($bad)throw new RuntimeException('A booking item belongs to a different event.');
}
function demo_summary(string $database,bool $created,?string $password): array {
    $accounts=[];
    foreach(demo_accounts() as $key=>$definition){
        $u=row('SELECT id,name,email,role,password_hash FROM users WHERE id=?',[demo_id('user',$key)]);
        if(!$u)throw new RuntimeException('A demonstration account is missing; existing records were not overwritten.');
        $accounts[]=['name'=>$u['name'],'email'=>$u['email'],'role'=>$u['role'],'password'=>$password&&password_verify($password,$u['password_hash'])?$password:null];
    }
    $counts=[];
    foreach(['users'=>array_map(fn($key)=>demo_id('user',$key),array_keys(demo_accounts())),'organizations'=>array_map(fn($key)=>demo_id('organization',$key),array_keys(demo_organizations())),'events'=>array_map(fn($e)=>demo_id('event',$e[0]),demo_events()),'ticket_types'=>array_merge(...array_map(fn($e)=>array_map(fn($t)=>demo_id('ticket',$e[0].':'.$t[0]),$e[12]),demo_events())),'bookings'=>array_map(fn($i)=>demo_id('booking',(string)$i),array_keys(demo_bookings()))] as $table=>$ids){
        $counts[$table]=(int)row("SELECT COUNT(*) n FROM `$table` WHERE id IN (".implode(',',array_fill(0,count($ids),'?')).')',$ids)['n'];
    }
    $eventIds=array_column(array_map(fn($e)=>['key'=>$e[0],'id'=>demo_id('event',$e[0])],demo_events()),'id','key');
    return ['ok'=>true,'created'=>$created,'database'=>$database,'url'=>rtrim(config()['base_url'],'/').'/index.html','counts'=>$counts,'accounts'=>$accounts,'events'=>$eventIds,'bookingItems'=>(int)row("SELECT COUNT(*) n FROM booking_items i JOIN bookings b ON b.id=i.booking_id WHERE b.id IN (".implode(',',array_fill(0,count(demo_bookings()),'?')).')',array_map(fn($i)=>demo_id('booking',(string)$i),array_keys(demo_bookings())))['n'],'savedEvents'=>(int)row('SELECT COUNT(*) n FROM saved_events WHERE user_id IN ('.implode(',',array_fill(0,count(demo_accounts()),'?')).')',array_map(fn($key)=>demo_id('user',$key),array_keys(demo_accounts())))['n']];
}

$installed=[];$lock=null;$committed=false;
try{
    $options=getopt('',['database:','yes','password-stdin','json','help']);
    if(isset($options['help']))exit("CLI-only local demo setup. Configure app_env=local, demo_enabled=true, a loopback base_url and a dedicated sessionspot_demo database with schema.sql imported.\nRun: php scripts/seed_demo.php --database=sessionspot_demo --yes\nOptional --password-stdin accepts a demonstration-only password through standard input. Otherwise one is generated privately. Repeats never reset accounts, dates, settings or bookings.\n");
    $c=config();$host=parse_url($c['base_url'],PHP_URL_HOST);
    if(!in_array($c['app_env']??'production',['local','test'],true) || ($c['demo_enabled']??false)!==true || !in_array($host,['localhost','127.0.0.1','[::1]','::1'],true))throw new RuntimeException('Demonstration setup requires explicit local/test mode, demo_enabled=true and a loopback application URL.');
    if(!str_starts_with($c['dsn'],'mysql:') || (!str_contains($c['dsn'],'unix_socket=') && (!preg_match('/(?:^|;)host=([^;]+)/',substr($c['dsn'],6),$match) || !in_array($match[1],['localhost','127.0.0.1','::1'],true))))throw new RuntimeException('Refusing a non-local database connection.');
    $database=(string)row('SELECT DATABASE() n')['n'];
    if(!preg_match('/^sessionspot_demo(?:_[a-zA-Z0-9]+)*$/D',$database))throw new RuntimeException('Refusing this database identity. Use a dedicated sessionspot_demo or sessionspot_demo_* database.');
    if(($options['database']??null)!==$database)throw new RuntimeException('Pass --database='.$database.' to confirm the exact configured database.');
    if(!isset($options['yes'])){fwrite(STDOUT,'Create fictional demo data in '.$database.'? Type DEMO '.$database.': ');if(trim((string)fgets(STDIN))!=='DEMO '.$database)exit("No changes made.\n");}
    foreach(['users','organizations','events','ticket_types','bookings','booking_items','saved_events','audit_log','admin_settings','password_resets','rate_limits'] as $table){query("SELECT id,created_at,created_by,creation_source FROM `$table` LIMIT 1");}
    $lock='sessionspot-demo-'.substr(hash('sha256',$database),0,32);
    if((int)query('SELECT GET_LOCK(?,5)',[$lock])->fetchColumn()!==1)throw new RuntimeException('Another demonstration setup is running.');
    demo_validate();
    $private=dirname(__DIR__).'/.local';if(!is_dir($private)&&!mkdir($private,0700,true))throw new RuntimeException('Private runtime storage is unavailable.');
    file_put_contents($private.'/.htaccess',"Require all denied\n");
    $credentialFile=$private.'/demo-credentials-'.$database.'.json';
    $retained=is_file($credentialFile)?json_decode(file_get_contents($credentialFile),true,32,JSON_THROW_ON_ERROR):null;
    $complete=row("SELECT id FROM audit_log WHERE action='demo.initialize' AND target_id='sessionspot-demo-v1' LIMIT 1");
    $password=$retained['password']??null;
    if(!$complete){
        // Never adopt accounts by email or silently overwrite pre-existing identities.
        foreach(demo_accounts() as $key=>$definition)if(row('SELECT id FROM users WHERE id=? OR email=?',[demo_id('user',$key),$key.'@example.test']))throw new RuntimeException('A reserved demonstration identity already exists without a completion marker. Existing records are preserved; inspect the target or use a fresh demo database.');
        if(isset($options['password-stdin']))$password=password(rtrim(stream_get_contents(STDIN),"\r\n"));
        $password??='Demo-'.bin2hex(random_bytes(10)).'9!';password($password);
        // Retain before committing so a lost terminal never loses the password.
        $handle=fopen($credentialFile,'c+');if(!$handle)throw new RuntimeException('Cannot retain local demo credentials.');
        chmod($credentialFile,0600);ftruncate($handle,0);$value=json_encode(['database'=>$database,'password'=>$password],JSON_THROW_ON_ERROR|JSON_PRETTY_PRINT)."\n";
        if(fwrite($handle,$value)!==strlen($value)){fclose($handle);throw new RuntimeException('Could not save demo credentials.');}fflush($handle);fclose($handle);
        $anchor=new DateTimeImmutable('today',new DateTimeZone('America/Vancouver'));
        transaction(function()use($password,$anchor,&$installed){
            foreach(demo_accounts() as $key=>[$name,$role,$intent])demo_insert('users',demo_id('user',$key),['name'=>text($name,2,80,'name'),'email'=>email($key.'@example.test'),'password_hash'=>password_hash($password,PASSWORD_DEFAULT),'role'=>$role,'intent'=>$intent],demo_time($anchor,-60));
            foreach(demo_organizations() as $key=>$values){[$name,$category,$website,$description]=organization_fields(array_combine(['name','category','website','description'],$values));demo_insert('organizations',demo_id('organization',$key),['owner_id'=>demo_id('user',$key),'name'=>$name,'category'=>$category,'website'=>$website,'description'=>$description,'verified'=>0],demo_time($anchor,-55));}
            foreach(demo_events() as $e){
                [$key,$title,$owner,$org,$category,$offset,$time,$status,$venue,$description,$headline,$palette,$tickets]=$e;
                [$date,$start,$end,$starts,$ends]=schedule(['date'=>$anchor->modify(($offset>=0?'+':'').$offset.' days')->format('Y-m-d'),'time'=>$time]);
                $path=dirname(__DIR__).'/assets/demo/posters/'.$key.'.png';
                if(!is_file($path))throw new RuntimeException('Committed demo poster missing: '.$key);
                [$file,$mime]=store_poster('data:image/png;base64,'.base64_encode(file_get_contents($path)));$installed[]=$file;
                demo_insert('events',demo_id('event',$key),['owner_id'=>demo_id('user',$owner),'organization_id'=>$org?demo_id('organization',$org):null,'title'=>text($title,4,140,'title'),'description'=>"Fictional educational demonstration — not a real event.\n\n".multiline($description,15,4800,'description'),'category'=>$category,'venue'=>$venue,'location'=>$venue.' · Fictional demonstration venue, Kamloops','event_date'=>$date,'start_time'=>$start,'end_time'=>$end,'starts_at'=>$starts,'ends_at'=>$ends,'status'=>$status,'before_archive'=>$status==='Archived'?'Published':null,'poster_file'=>$file,'poster_mime'=>$mime],demo_time($anchor,min(-30,$offset-14)));
                foreach($tickets as [$ticketKey,$name,$price,$capacity])demo_insert('ticket_types',demo_id('ticket',$key.':'.$ticketKey),['event_id'=>demo_id('event',$key),'client_key'=>$ticketKey,'name'=>text($name,2,80,'ticket'),'description'=>'Fictional educational admission; priced tickets are due at venue.','price_cents'=>cents($price),'capacity'=>whole($capacity,1,100000,'capacity'),'sold'=>0],demo_time($anchor,min(-30,$offset-14)));
                query("INSERT INTO audit_log (action,target_id,creation_source) VALUES ('demo.event.import',?,'system')",[demo_id('event',$key)]);
            }
            $definitions=array_column(demo_events(),null,0);
            foreach(demo_bookings() as $index=>[$person,$eventKey,$items,$cancelled]){
                $event=event_row(demo_id('event',$eventKey),true);$types=array_column(lock_event_tickets($event['id']),null,'client_key');$clean=[];$total=0;
                foreach($items as $key=>$amount){$amount=whole($amount,1,10,'quantity');if(!isset($types[$key]))throw new RuntimeException('Unknown demo ticket.');$clean[$key]=$amount;$total+=(int)$types[$key]['price_cents']*$amount;}ksort($clean);
                if($event['status']==='Draft' || ($event['status']==='Archived'&&!$cancelled))throw new RuntimeException('Invalid fixture lifecycle.');
                $user=row('SELECT name,email FROM users WHERE id=?',[demo_id('user',$person)]);$id=demo_id('booking',(string)$index);
                $offset=$definitions[$eventKey][5];$booked=demo_time($anchor,$offset<0?$offset-4:-6+($index%7));
                demo_insert('bookings',$id,['reference'=>'SS-DEMO-'.strtoupper(substr($id,0,12)),'user_id'=>demo_id('user',$person),'event_id'=>$event['id'],'attendee_name'=>$user['name'],'attendee_email'=>$user['email'],'status'=>$cancelled?'Cancelled':'Confirmed','payment_status'=>$total?'DueAtVenue':'Free','total_cents'=>$total,'idempotency_key'=>'ssdemo-v1-'.$index,'request_hash'=>hash('sha256',json_encode([$event['id'],$clean,$user['name'],$user['email']],JSON_THROW_ON_ERROR)),'cancelled_at'=>$cancelled?demo_time($anchor,-1,'15:00:00'):null],$booked);
                foreach($clean as $key=>$amount){$t=$types[$key];demo_insert('booking_items',demo_id('item',$index.':'.$key),['booking_id'=>$id,'ticket_type_id'=>$t['id'],'quantity'=>$amount,'unit_price_cents'=>$t['price_cents'],'ticket_name'=>$t['name']],$booked);if(!$cancelled && query('UPDATE ticket_types SET sold=sold+? WHERE id=? AND sold+?<=capacity',[$amount,$t['id'],$amount])->rowCount()!==1)throw new RuntimeException('Demo capacity exceeded.');}
            }
            foreach(['attendee'=>['summit','market','skills','bootcamp'],'attendee2'=>['career','creative'],'organizer'=>['network'],'education'=>['summit'],'business'=>['career'],'community'=>['creative'],'admin'=>['last-seat']] as $person=>$keys)foreach($keys as $key)demo_insert('saved_events',demo_id('saved',$person.':'.$key),['user_id'=>demo_id('user',$person),'event_id'=>demo_id('event',$key)],demo_time($anchor,0));
            query("UPDATE admin_settings SET setting_value='Fictional educational demonstration — no real events or online payments.' WHERE setting_key='site_notice' AND setting_value='' AND updated_by IS NULL AND creation_source='system'");
            demo_validate();
            query("INSERT INTO audit_log (action,target_id,creation_source) VALUES ('demo.initialize','sessionspot-demo-v1','system')");
        },true); // Files are installed once; no automatic replay of image I/O.
        $committed=true;
    }
    demo_validate();$summary=demo_summary($database,!$complete,$password);
    if(isset($options['json']))echo json_encode($summary,JSON_THROW_ON_ERROR|JSON_PRETTY_PRINT)."\n";
    else{
        echo ($complete?'Existing demo validated; no records or passwords changed.':'Fictional educational demo initialized.')."\nDatabase: $database\nApplication: ".$summary['url']."\n";
        echo 'Records: '.json_encode($summary['counts']).'; '.$summary['bookingItems'].' booking items; '.$summary['savedEvents']." saved events.\n\nLOCAL DEMONSTRATION CREDENTIALS — never use on a public site:\n";
        foreach($summary['accounts'] as $account)echo $account['email'].' | '.$account['role'].' | '.($account['password']??'Password changed or unavailable; use private CLI recovery.')."\n";
        echo "\nTry: attendee Upcoming/Past/Cancelled; organizer dashboard; education/business/community organization events; admin settings/activity; Founders & Coffee sold out; Last Seat Lab has one remaining seat on first initialization.\nReruns preserve subsequent bookings, account edits, dates and settings. Credentials retained privately in $credentialFile\n";
    }
}catch(Throwable $error){
    // Only remove files allocated by a failed, rolled-back initialization.
    if(!$committed && !($error instanceof PDOException && in_array((int)($error->errorInfo[1]??0),[2006,2013],true)))foreach($installed as $file)@unlink(dirname(__DIR__).'/storage/posters/'.$file);
    fwrite(STDERR,'Demo setup refused/stopped: '.$error->getMessage()."\n");exit(1);
}finally{if($lock!==null)query('SELECT RELEASE_LOCK(?)',[$lock]);}
