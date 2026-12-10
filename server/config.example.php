<?php
// Copy to config.local.php, outside version control. All paths stay on this server.
return [
    'app_env' => 'production', // Set local only for a private local installation.
    'demo_enabled' => false, // Deliberate opt-in; seed_demo.php also checks DB/URL/CLI.

    'dsn' => 'mysql:host=127.0.0.1;port=3306;dbname=sessionspot;charset=utf8mb4',
    'db_user' => 'sessionspot_app',
    'db_password' => 'REPLACE_WITH_A_RANDOM_PASSWORD',
    'base_url' => 'http://localhost/Faisal/projecPart2',
    'mail_enabled' => false, // Enable only after PHP mail() delivery is configured/tested.
    'mail_from' => '',
    'support_email' => '',
];
