<?php
declare(strict_types=1);

/** Only these public operational settings may leave the server. Never store secrets here. */
function site_settings(): array {
    $values = array_column(query("SELECT setting_key,setting_value FROM admin_settings WHERE setting_key IN ('registrations_open','site_notice')")->fetchAll(), 'setting_value', 'setting_key');
    return ['registrationsOpen'=>($values['registrations_open']??'1')==='1', 'notice'=>$values['site_notice']??''];
}

function save_admin_settings(array $data): bool {
    $admin = administrator();
    if (array_diff(array_keys($data), ['registrationsOpen','notice']) || !is_bool($data['registrationsOpen']??null)) fail('Use the supported administration settings.');
    $notice = multiline($data['notice']??null, 0, 500, 'site notice');
    return transaction(function() use ($admin,$data,$notice) {
        foreach (['registrations_open'=>$data['registrationsOpen']?'1':'0', 'site_notice'=>$notice] as $key=>$value) {
            query("INSERT INTO admin_settings (id,setting_key,setting_value,created_by,creation_source,updated_by) VALUES (?,?,?,?,'authenticated',?) ON DUPLICATE KEY UPDATE setting_value=VALUES(setting_value),updated_by=VALUES(updated_by),updated_at=UTC_TIMESTAMP()", [uid(),$key,$value,$admin['id'],$admin['id']]);
        }
        audit('admin.settings');
        return true;
    });
}
