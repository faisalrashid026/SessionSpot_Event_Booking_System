# SessionSpot Installation and Database Setup

COMP 3540 | Team G13

This guide explains how to install SessionSpot on your own computer, configure its database and prepare the application for evaluation.

## Start Here: Recommended Installation

For instructor evaluation, we recommend installing the application with the demonstration dataset. This provides existing accounts, organizations, events, ticket categories and reservations, allowing the main features to be evaluated immediately.

Follow these steps in order:

1. Download or clone the current GitHub repository.
2. Review the system requirements below.
3. Install and start Apache and MySQL through XAMPP.
4. Place the project inside the XAMPP htdocs directory.
5. Create a dedicated database named sessionspot_demo.
6. Import schema.sql and configure the application database connection.
7. Enable local demonstration mode.
8. Run the demonstration seed command.
9. Read the generated login credentials and application URL.
10. Open the application and follow the instructor testing guide.

## Documentation Navigation

| Document | Purpose |
| --- | --- |
| [Project README](README.md) | Project overview, features and architecture |
| [System requirements](#requirements) | Required software and PHP extensions |
| [Standard installation](#standard-xampp-installation) | Apache, MySQL and application configuration |
| [Demonstration setup](#recommended-demonstration-database) | Sample records and login credentials |
| [Troubleshooting](#email-security-and-common-errors) | Common installation and configuration problems |
| [Instructor testing guide](INSTRUCTOR_TESTING_GUIDE.md) | Instructions for using and evaluating the application |

## Requirements

PHP 8+ with PDO MySQL, Fileinfo, GD, Mbstring, JSON and sessions; MySQL/MariaDB with InnoDB and utf8mb4; Apache 2.4 with PHP, authz and headers support. This release was verified with XAMPP PHP 8.2.4, MariaDB 10.4.28 and Apache 2.4.56. JavaScript modules require HTTP, not `file://` or a Python static server. Node is optional for tests, not application execution.

## Standard XAMPP installation

1. Extract into your htdocs folder, for example `htdocs/SessionSpot`. Start Apache and MySQL using the XAMPP manager.
2. Create a **new dedicated database** (for example `sessionspot_instructor`) using phpMyAdmin or the MySQL CLI. Do not reuse/reset an unrelated database. Import `schema.sql`; it creates eleven InnoDB tables (ten functional plus rate-limiting security) and contains no users, passwords, bookings or fixture data.
3. Create a unique application database user with SELECT, INSERT, UPDATE and DELETE on only that database. Use a new random password; do not configure the web application as database root.
4. Copy `server/config.example.php` to `server/config.local.php`. Set the DSN (host/port/database or private Unix socket), limited database username/password and exact base URL. A standard local folder might use `http://localhost/SessionSpot`; include a nonstandard Apache port when necessary. Do not copy the developer's local credentials.
5. Make the local configuration readable only by its owner/Apache group as required. Make `storage/posters/` writable by Apache, without world-writable permissions. On standard Mac XAMPP the web user is normally `daemon`; the optional isolated launcher runs as the current user.
6. Enable `.htaccess` overrides and authz/headers modules. Directory listings and direct access to private configuration/storage/Git/tests/backups are denied. Keep the supplied root and storage protection files. User images are served through the PHP authorization endpoint, not as executable uploads.
7. Open your base URL plus `/api/index.php?action=bootstrap`. JSON with `ok: true` proves PHP/PDO/schema availability. Then follow the recommended demonstration database setup before opening `/index.html`. Alternatively, register a new account if you prefer an empty installation. A 503 is a real service/configuration error; there is no mock fallback.

No private password is included in the repository or documentation. Demonstration credentials are generated locally during setup. Local config, databases, sessions, logs and user uploads are excluded from Git and releases.

## Optional isolated Mac XAMPP launcher

From a fresh extraction:

```sh
python3 scripts/start_local.py
```

It invokes XAMPP's supported `mysql_install_db`, `mysqld`, `mysql` and `httpd` binaries. The first start creates an isolated `.local/mysql` data directory, an empty instructor database and a random limited database credential. Apache binds loopback port 8080; MariaDB uses a private socket with TCP disabled. The launcher prints the application URL. For a portable installation, specify the base path explicitly as shown below. Existing configuration/database contents are reused on subsequent starts, including after a service restart.

For a **separate fresh verification extraction**, with no local configuration yet:

```sh
python3 scripts/start_local.py --port 8081 --database sessionspot_verify_final --base-path /SessionSpot
```

This creates an independent data directory/database and serves that extraction at `http://localhost:8081/SessionSpot/index.html`. Existing instances reject conflicting URL/database options rather than silently changing them. `XAMPP_ROOT` may point to another Mac XAMPP installation; other operating systems can use the standard setup above.

## Alternative Installation with an Empty Database

Importing schema.sql creates an empty database. For instructor evaluation, we recommend the complete demonstration dataset instead. After registering an owner, a trusted local operator may run:

```sh
/Applications/XAMPP/xamppfiles/bin/php scripts/seed_samples.php --owner=owner@example.com
```

Enter the actual owner email, then confirm `SEED`. Two published events are labeled **Sample — ...**, described as educational examples rather than real third-party events, dated 14/21 days ahead in Vancouver time, with coherent free/CAD 12.50 ticket categories and capacities. No bookings or new accounts are created. Repeating the command leaves existing matching samples unchanged. Omit it to keep the database empty.

The developer's old acceptance data is preserved in its original development database. The active instructor preview uses a separate clean database; no genuine or test source records were deleted. Automated suites require a separate `sessionspot_verify_*`/`sessionspot_test_*` database and refuse the instructor database.

## Administrator provisioning and recovery

From a trusted terminal in the project folder:

```sh
/Applications/XAMPP/xamppfiles/bin/php scripts/manage.php create-admin
```

Use your installed PHP executable on other systems. Enter name, email and a new hidden password. There is no public Admin signup, default admin credential or browser role-switching shortcut. The private `--json-stdin` option is available to a trusted harness/password-manager pipe; never put real credentials into tracked files or command-line arguments. Admins sign in through the normal login page. Self-suspension/demotion and removal of the last active admin are rejected.

Without mail delivery, a trusted local operator can use:

```sh
/Applications/XAMPP/xamppfiles/bin/php scripts/manage.php reset-password
```

This privately changes the credential and revokes existing sessions. Alternatively `issue-reset` produces an operator-only single-use link expiring in 30 minutes; deliver it privately, never publish it. Web reset tokens are stored only as hashes and carried in URL fragments, not password query parameters.

## Email, security and common errors

Outbound mail is unconfigured by default. Configure/test PHP `mail()` or its relay, then set `mail_enabled`, a valid `mail_from` and `support_email` in the local config. Delivery failures are reported as errors. Actual outbound delivery is not certified by the local tests.

- Port conflict: inspect `lsof -nP -iTCP:8080 -sTCP:LISTEN` (or your selected port); do not stop an unrelated service. Use a fresh extraction with another port or configure standard XAMPP deliberately.
- Apache syntax: `/Applications/XAMPP/xamppfiles/bin/httpd -f "$PWD/.local/httpd.conf" -t`.
- Logs: `.local/apache-error.log`, `.local/php-error.log`, `.local/mysql.log`. Do not delete the database directory to fix startup.
- PDO access denied/unknown database: verify DSN, limited credentials and schema import. A private-socket instance intentionally has no port-3306 listener.
- Wrong base URL/CSRF failure: use the exact configured host/port/path, keep cookies enabled and reload the form.
- Poster failure: check GD/Fileinfo, the 1 MB/20-million-pixel limits and Apache's write permission on protected storage.

Use HTTPS outside loopback development. Session cookies are HttpOnly/SameSite; secure-cookie behavior follows HTTPS. Accounts are checked against database status/version and sessions expire/regenerate. Production operations still require backups, monitoring and proper host permissions; local acceptance tests are not a production penetration-test certification.


## Part 3 tables and frontend workflows

Every table has a unique `id` primary key, a non-null UTC `created_at`, a nullable `created_by` foreign key to `users.id`, and a non-null `creation_source`. Existing user/event/booking IDs and dates are preserved. The existing numeric `audit_log.id` remains numeric; other IDs use CHAR(32). The original compound identities remain UNIQUE constraints when a new standalone ID replaces a compound primary key. Token hashes and rate-limit bucket hashes remain UNIQUE.

| Functional table | Actual frontend workflow |
| --- | --- |
| users | Registration, login, profile, administrator account controls |
| organizations | Organization signup/profile editing and administrator moderation |
| events | Discovery, event detail, creation/editor, publication and moderation |
| ticket_types | Event ticket editor, quantity choices and live server-confirmed availability |
| bookings | Reservation, confirmation, My Bookings and cancellation |
| booking_items | Multiple ticket categories, confirmation snapshots, totals and restored quantities |
| password_resets | Forgot/reset password forms; token validation, expiry and one-time use; hashes never exposed |
| saved_events | Heart/save action and Saved events view, scoped to the signed-in user |
| audit_log | Recent activity on the authorized admin page; only ID, time, actor display name and action returned |
| admin_settings | Admin Site settings form persists registration availability and optional public notice |

The eleventh physical table, `rate_limits`, is additional security infrastructure for registration, login, recovery and support forms. It drives real HTTP 429 feedback. Bucket hashes, attempt details and deadlines are never returned to the browser. Keeping it preserves security instead of removing a table to reach an arbitrary count.

Settings are allowlisted: `registrations_open` (1/0) and `site_notice` (plain text, at most 500 characters). Default rows are system-created. Admin edits preserve original creation provenance and record `updated_by`/`updated_at`, plus an audit entry, in one transaction. Registration closure is enforced server-side; existing sign-in, reservations and cancellations continue. Secrets and mail configuration stay in the private PHP config. Notice rendering uses text content, never HTML.

Creation provenance:

- `authenticated`: `created_by` is the validated session actor; editing someone else's event as admin records that admin for newly added ticket categories.
- `self_registration`: the newly created user is the creator of their own account/initial organization. A user self-reference is intentional; this does not claim a pre-existing authenticated session.
- `system`: `created_by` is NULL for private CLI provisioning/recovery, operator-created sample events/tickets, initial settings and security-generated throttle buckets. Event ownership is separate from the operator who ran a seed.
- `unauthenticated`: `created_by` is NULL for anonymous web reset requests. The account being recovered is the reset subject, not a proven requester.
- `legacy_unknown`: migration preserves records without inventing creators. Existing timestamps remain exact. For tables that never stored a creation date, `created_at` records when creation provenance was initialized by the migration; the original historical date remains unknown. It must not be presented as a recovered historical date.

Creation metadata is written by the server and is not accepted from API payloads. Created-by foreign keys intentionally restrict deletion of attributed users; existing account suspension remains the supported administration workflow.

## Safe migration of an existing V1 database

`schema.sql` is for fresh databases; importing it over an existing database is not a migration. The Stage 1 migrator supports the GitHub V1 ten-table CHAR(32)-ID schema, and its already migrated eleven-table form. The older local five-table/integer-ID schema is deliberately refused without changes. Keep that database and backup; converting its different account, ticket and event models requires a separate reviewed conversion. Stage 1 does not silently reinterpret or replace those records.

1. Stop application writes and keep the application offline until migration succeeds. MySQL DDL commits implicitly; there is no claim of an atomic rollback across ALTER TABLE statements.
2. Keep the project backup. Create a **private**, owner-readable configuration file with the same database DSN and a trusted migration credential with SELECT, CREATE, ALTER, INSERT, UPDATE and REFERENCES permissions on only the target database. The ordinary web account should retain only its existing data permissions.
3. Run a read-only preflight, then apply:

   ```sh
   /Applications/XAMPP/xamppfiles/bin/php scripts/migrate_stage1.php --config=/private/path/migration-config.php
   /Applications/XAMPP/xamppfiles/bin/php scripts/migrate_stage1.php --config=/private/path/migration-config.php --apply
   ```

4. Before any DDL, apply creates a consistent SQL table/data snapshot in `.local/migration-backups/`, protected from HTTP and mode 0600. It uses PDO rather than changing XAMPP's shared MariaDB metadata. Retain it privately. Restore into an **empty dedicated database**, never by overwriting a live database.
5. The migrator takes a database-scoped advisory lock, preserves all existing values and foreign keys, fills new standalone IDs, retains original uniqueness, adds creation metadata and installs default settings without replacing existing setting values. Steps are resumable; rerunning after a completed migration preserves IDs/dates/settings. If interrupted, keep the site offline, retain the backup and resolve the reported failure before rerunning. The advisory lock serializes migrations, not ordinary application traffic.
6. Deploy the matching PHP/JavaScript, restore the normal limited web configuration, and verify bootstrap, sign-in, settings, event editing and reservation/cancellation before reopening writes.

The local pre-synchronization recovery copy is `.local-backups/project-before-stage1.tar.gz`, with the SessionSpot-only table/trigger dump in `.local-backups/sessionspot-before-stage1.sql`. Both are private/ignored and blocked by Apache. The shared XAMPP routines metadata has a pre-existing MariaDB version mismatch; the table/trigger dump succeeded without `--routines`. No system-table upgrade or unrelated database change was made.


## Database Transactions and Inventory Protection

Reservation, cancellation, event editing and event cancellation explicitly select `SERIALIZABLE` before BEGIN. PDO connection timeout is five seconds, InnoDB row-lock waits three seconds and metadata-lock waits five seconds. Inventory writers acquire the event row first, then ticket rows ordered by ID, then booking rows (ordered by ID for bulk event cancellation). Credential recovery separately locks the user before reset records. Prepared PDO statements and InnoDB foreign keys/checks/unique request keys remain enabled.

Reservation stock increments require `sold + requested <= capacity`; cancellation decrements require `sold >= returned`; event capacity edits require `sold <= new capacity`. Affected-row checks must succeed before commit. Matched-row reporting allows unchanged ticket edits without falsely treating a valid no-op as failure. Any exception rolls back stock, booking, booking items and audit together. Event cancellation retains booking/item history and releases inventory. Repeated cancellations and matching idempotent requests remain harmless; changed payloads under the same request key are conflicts. Historical names and CAD prices remain snapshots.

Pure SQL reservation/cancellation/event-status/recovery operations retry only MySQL deadlock 1213, lock-wait timeout 1205 or serialization SQLSTATE 40001. There are at most three attempts, with a short randomized delay after rollback. Exhaustion returns 503 with safe retry guidance. Validation, integrity errors and ambiguous connection loss are not retried. Event editing can write poster files and therefore runs once; on failure its database work rolls back and newly created files are removed. No automatic replay sends mail or writes a session.

## Instructor recovery without external email

1. Start the app using its existing local configuration. Register an account or use an existing active account; no default account or demonstration dataset is added by Stage 2.
2. In a **trusted local terminal**:

   ```sh
   cd /path/to/your/SessionSpot
   /Applications/XAMPP/xamppfiles/bin/php scripts/manage.php issue-reset
   ```

3. Enter that account's email when prompted. The command prints its configured local `reset-password.html#token=...` link. Open it privately in the browser, enter and confirm a new password (8–72 bytes, including a number), and submit the existing Reset password form. Sign in with the new password. This works with `mail_enabled=false` and requires no purchased service.
4. The link expires in 30 minutes, is single-use and replaces previous unused links. Only its SHA-256 hash is stored. The fragment is read by the existing webpage and submitted in a CSRF-protected JSON body; it is not a token query parameter or public API response. A successful reset increments the account's session version, invalidating all earlier sessions and the old password. An ordinary authenticated password change also revokes pending reset links. Suspended accounts cannot issue/consume recovery links.
5. Keep terminal output and links private. This is an operator capability for someone already trusted with the local project/configuration, not a public self-service identity shortcut. Apache denies `/scripts/`, and the script also refuses non-CLI execution. For private test harnesses `--json-stdin` takes the email through standard input, never a password/token command argument. `scripts/manage.php --help` describes the commands.

Public Forgot password still requires configured email delivery and truthfully reports an unavailable service otherwise. Reset consumption is independently rate-limited (30 attempts per IP per 15 minutes); existing login/registration/reset-request throttles remain. Outbound mail delivery and production deployment are separate operational tasks. Stage 2 adds no schema migration and does not convert legacy records or seed a demonstration dataset.


## Recommended Demonstration Database

The seed is optional, CLI-only and off by default. `schema.sql` remains a clean eleven-table installation schema; no real dump, account password or local config is distributed. Use a **separate** `sessionspot_demo` (or `sessionspot_demo_<suffix>`) database. Existing development, instructor and unrelated databases are never reset or converted.

1. Create the dedicated database and import `schema.sql` using the standard XAMPP steps above. Configure a limited data-only database account for that database. Alternatively, a fresh Mac extraction can use `python3 scripts/start_local.py --database sessionspot_demo --base-path /SessionSpot` to initialize its own empty database and limited account.
2. In your private `server/config.local.php`, set the correct DSN/limited credential, a loopback `base_url` such as `http://localhost/SessionSpot`, `app_env => 'local'` and `demo_enabled => true`. The supplied example defaults to production/demo-disabled; the isolated launcher defaults to local/demo-disabled. There is no automatic demo initialization. Do not reuse a production database or publish a demo-enabled installation.
3. Run from the project directory:

   **macOS XAMPP**

   ```sh
   /Applications/XAMPP/xamppfiles/bin/php scripts/seed_demo.php --database=sessionspot_demo --yes
   ```

   **Windows XAMPP**

   ```bat
   C:\xampp\php\php.exe scripts\seed_demo.php --database=sessionspot_demo --yes
   ```

   Other PHP installations can use `php scripts/seed_demo.php --database=sessionspot_demo --yes`. PDO MySQL, GD, Fileinfo and FreeType/TrueType font support must be enabled. PHP uses the committed PNGs during seeding, so generating posters is not an installation prerequisite. No Unix shell utility, email relay or external image API is needed by the demo seed.
4. Read the printed application URL and seven `@example.test` credentials. A strong shared demonstration-only password is generated on first initialization and stored using `password_hash` separately for each account. It is displayed only by the trusted CLI and retained in `.local/demo-credentials-<database>.json` (0600, ignored, HTTP-denied). On Windows restrict that private directory with the local user ACL as well. Optional `--password-stdin` accepts an initial password through stdin, avoiding secrets in command arguments. No fixed usable password is committed.
5. Open the URL and sign in. Rerunning the same seed command displays retained credentials and validates consistency, without changing rows/passwords or reinstalling posters. If someone changes a demo password, the script reports that rather than printing an incorrect password or resetting the account; use the private password recovery procedure described in this guide. `--json` emits the same sensitive CLI credential summary for private harnesses; never put its output in public reports.

Safety checks require CLI execution, explicit local/test mode and demo opt-in, a loopback app URL/local database connection, an allowed dedicated database identity, and an exact matching `--database` confirmation. Without `--yes`, an interactive `DEMO <database>` confirmation is also required. Reserved email/ID conflicts are refused instead of adopting unrelated accounts. An advisory lock serializes seed processes. Initial record creation is one SERIALIZABLE transaction with conditional stock updates and validation; failures roll back database writes and remove newly installed poster files. Unknown connection outcomes retain files for safe inspection. A durable `demo.initialize` audit marker prevents reruns from recreating deleted/edited records or changing dates, settings, bookmarks and subsequent bookings. There is intentionally no destructive reset option.

The fixture definition in `scripts/demo_data.php` contains seven fictional users, three unverified organizations, fourteen events, twenty-four ticket categories, twenty-seven bookings, twenty-nine line items and eleven saved events. Twenty-five bookings start Confirmed and two start Cancelled; there are mixed, free, CAD due-at-venue and historical reservations. Twelve events have Published status (eleven upcoming plus one past), one is Draft and one Archived. Founders & Coffee is sold out; Last Seat Lab starts with two of three seats allocated. Dates are anchored once to installation-day America/Vancouver, converted to UTC. Historical `created_at`/cancellation dates are explicitly **synthetic educational history**, including fictional account/event creation before their bookings; all fixture creators are NULL with `creation_source='system'`. Audit imports are identified as demo imports, not fabricated authenticated actions. Real logins and new reservations create their normal records afterward.

No usable recovery tokens or unnecessary security buckets are inserted by the seed. Existing default settings remain persistent; the public fictional-demo notice is installed only if the system-default notice is blank and unedited. Existing unrelated records and uploads are preserved. Inventory is calculated only from Confirmed booking items and is checked against capacities; totals derive from line-item price snapshots. New bookings/cancellations use the unchanged real backend. All dashboard values come from SQL, never fixture counters in the frontend.

The fourteen original local PNG inputs live in `assets/demo/posters/`, with optional reproducible GD artwork source in `scripts/build_demo_posters.php`. They use the existing Inter font/license and visual palettes, were informed by a read-only inspection of the original Figma discovery frame, and identify fictional events. Installation uses the existing `store_poster` MIME/size/decode checks to produce sanitized, protected PNG copies. No remote poster URL or third-party promotional image is used. The application CSS/navigation/layouts are unchanged; the featured decorative ticket gets a safe two-line caption for the real event title.

The active local app is configured for `sessionspot_demo` at `http://localhost:8080/Faisal/SessionSpot_Project/index.html`. Stage 2's prior database and configuration remain privately preserved in `.local/stage3-backups/`; no legacy data was migrated. Regression fixtures use another database/instance, and clean reproduction tests use a separate demo extraction. Windows command compatibility is implemented; this pass's executed verification used macOS XAMPP.
