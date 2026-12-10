# SessionSpot Detailed Testing Report

COMP 3540 | Team G13

This document records the technical verification performed throughout the development of SessionSpot. It preserves the results, procedures and limitations documented at each development stage.

## Start Here: Final Verification

For the most accessible overview of the completed verification, refer to the [Final Verification Report](docs/verification/FINAL_TEST_REPORT.md).

Additional supporting documents:

| Document | Purpose |
| --- | --- |
| [Instructor testing guide](INSTRUCTOR_TESTING_GUIDE.md) | Practical application walkthroughs |
| [Installation guide](DATABASE_SETUP.md) | Installation and database configuration |
| [Database relationships](docs/DATABASE_ERD.md) | Database architecture |
| [Interface screenshots](docs/screenshots/) | Selected application screenshots |

The historical results below describe tests executed during their respective development stages. They are retained as technical evidence and should not be interpreted as newly executed tests.

---

# SessionSpot Stage 3 — executed demonstration verification

December 10, 2026 · COMP 3540 · Team G13. Stage 3 continues from exact Stage 2 commit `ac3432889dc86f5bec49a0c377823891c3e7b487` on cumulative branch `completion/stage3-demo`. The original schema, transaction/recovery/account services, CSS, navigation and page layouts are preserved. Main remains unchanged. The prior development database and private config were backed up under `.local/stage3-backups/` before switching only the configured local app to a separate `sessionspot_demo` database with a new limited database account.

## Created dataset and posters

The reproducible seed creates **7 users, 3 unverified organizations, 14 events, 24 ticket categories, 27 bookings, 29 booking items and 11 saved events**. It imports 25 Confirmed and 2 Cancelled fictional reservations with mixed/free/CAD-due-at-venue and historical scenarios. There are 12 Published events (11 future and 1 past), 1 Draft and 1 Archived. Founders & Coffee is sold out. Last Seat Lab initially has exactly one remaining ticket (capacity 3, sold 2). Confirmed line-item quantities total 32 tickets. No usable recovery tokens or artificial security buckets are seeded; actual authentication creates its own normal security records afterward.

All fixture identities, venues, organizations and descriptions are fictional. Dates derive once from installation-day America/Vancouver and are stored consistently in UTC. Imported account/event/booking timestamps are explicitly synthetic educational history with system creation provenance, not alleged genuine user actions. No frontend statistic is hardcoded. The existing SQL-based dashboard and availability calculations render the records.

The actual Figma file/page was accessed through the connector read-only, and its original discovery frame `2:2` was rendered. Its Inter typography and sage/peach/blue/violet poster language informed fourteen original local geometric PNG compositions. They are committed under `assets/demo/posters/` with optional reproducible PHP/GD source. No remote promotional poster, paid image service or external runtime URL is used. The existing poster validator decodes and installs sanitized copies in protected storage, then serves them through the existing authorization endpoint. Source PNG sizes are approximately 30–42 KB, within the existing 1 MB limit. Actual installed poster pixels were compared after decoding against all fourteen final source images.

Browser inspection revealed cover-crop differences between card/detail containers. Poster text was moved into a safer central area without changing CSS. The featured decorative ticket caption now uses two escaped lines, matching its existing layout and preventing the real title from colliding with the date stub. Other HTML changes are controller cache-version references only. No schema or backend-domain-service change was required for this stage.

## Actual executed results

| Check | Passed | Failed | Scope |
| --- | ---: | ---: | --- |
| Final source-only demo reproduction | 50 | 0 | Fresh allowlisted extraction with independent private `sessionspot_demo_final` database, port 8085 |
| Existing backend acceptance | 39 | 0 | Separate `sessionspot_verify_stage3` regression database, port 8083 |
| Existing stability/security/restart suite | 21 | 0 | Same regression instance only; cookies, ownership, duplicate booking/cancellation and database outage/restart |
| JavaScript regressions | 67 | 0 | Existing suite, rerun after the small featured-caption correction |
| PHP syntax | 16 files | 0 | Server/API/setup scripts plus the maintained transaction test |
| Static frontend audit | 15 pages / 439 references | 0 | Existing forms, main/skip links, IDs and dependencies |
| Clean distribution staging | 104 files / 449 references | 0 | Allowlisted scripts/assets/tests; no configuration, uploads, backups or database dumps |
| Original schema/styles/design assets | PASS | 0 | Byte-identical schema, CSS, original Figma assets and fonts compared with Stage 2 |

The 50 reproduction checks include default-disabled and production-mode refusal, exact database confirmation, loopback restriction, reserved-email collision refusal, preservation of unrelated records, generated/provided password hashing, truthful system provenance, absence of seeded reset/security records, chronology and total/inventory consistency. A deliberately missing poster causes database rollback and cleanup of newly allocated image files. Repeated seed execution preserves every row/timestamp/password/poster, and a later rerun preserves name edits, settings, an unsaved event and new booking/cancellation history. Private credential files have owner-only mode and are denied over HTTP.

The clean reproduction signs in all seven accounts using real authentication; delivers all fourteen posters through the protected endpoint; verifies public discovery has eleven appropriate events; checks all organizer owners have events/attendees; checks Alex's ten initial bookings and four saved events; verifies sold-out and final-seat quantities; and uses the unchanged reservation/cancellation service to book and release demonstration inventory. No regression fixtures are inserted into either the instructor's running demo or the independent demo reproduction installation.

An initial verification copy mistakenly included existing uploaded posters, causing a poster-count assertion to fail. That copy was discarded as reproduction evidence. The final reproduction used the packaging allowlist (zero copied user uploads/private configs) and successfully completed all 50 checks. Earlier successful runs are not substituted for this final source-only result.

## Actual running website inspection

All seven fictional accounts were signed in and signed out through the existing **login webpage**, confirming names and destinations: Jordan Ellis/Admin; Alex Morgan and Taylor Chen/attendees; Priya Shah/individual organizer; Maya Thompson, Elliot Brooks and Sam Rivera/organization owners.

The browser verified populated discovery and Innovation Summit as featured, ten other discovery cards, live search (Web Development -> one result), category filtering (Arts & culture -> one upcoming result), a local poster on event details, saved events (4), Calendar (11), Alex's Upcoming/Past/Cancelled tabs (7/1/2 initially), and booking confirmation/history. It inspected all four organizer dashboards: Priya 2 published events/3 allocations; education 3/6; business 3/13; community 4/10. The business attendee view showed five real attendee records and seven tickets for Innovation Summit.

A **real browser** reservation for one free Community Skills Exchange ticket produced a new reference, then cancellation completed through the existing confirmation dialog. Inventory returned to its previous value and the cancelled record stayed in history. Consequently the running demonstration now has **28 bookings and 30 booking items**, including three Cancelled bookings; its 32 Confirmed ticket allocations are unchanged. A subsequent seed rerun validated without altering that new history or credentials. Fresh installations retain the canonical 27/29 seed counts.

Admin inspection showed 7 active accounts, 12 Published events, 32 ticket allocations and 28 total bookings, plus the persistent fictional-demo notice, registration-open setting and real audit history. Browser console inspection returned no warnings/errors. No additional CSV download or password-reset browser-delivery certification is claimed in this stage; the maintained content/backend tests and prior documented limits remain.

## Reproduction and remaining limits

Follow DATABASE_SETUP.md: import clean schema into a new dedicated demo database, configure a limited local credential and loopback URL, explicitly set `app_env='local'` and `demo_enabled=true`, then run `php scripts/seed_demo.php --database=sessionspot_demo --yes`. Use `/Applications/XAMPP/xamppfiles/bin/php` on macOS or `C:\xampp\php\php.exe` on Windows. The script generates/displays a local demonstration password or accepts one through `--password-stdin`; reruns never reset it. Credentials remain only in ignored private `.local` storage and the trusted terminal, never in this report/Git. Every account and scenario is listed in the README/instructor guide.

For the automated reproduction test, initialize a fresh **separate** extraction with `python3 scripts/start_local.py --port 8085 --database sessionspot_demo_final --base-path /SessionSpot`, then set `SESSIONSPOT_DEMO_ROOT` to that extraction and `SESSIONSPOT_DEMO_URL=http://localhost:8085/SessionSpot` before running `python3 tests/demo_setup.py`. Regression tests separately require a guarded `sessionspot_verify_*` database, matching private socket/root/URL as documented in earlier stages. Run mutation suites sequentially within each instance.

Reruns intentionally preserve evaluation changes. They do not reset a consumed final ticket, undo edits, reopen registration or recreate deleted/unsaved records. Create a new dedicated demo database for a pristine scenario. Missing private credentials can be recovered through the existing restricted CLI reset-link mechanism. Demo accounts must never be enabled on a publicly deployed production site. Windows-compatible PHP paths and OS-independent seed I/O are provided; actual execution in this pass used macOS XAMPP, so Windows runtime execution remains unverified. Outbound email and online payments remain outside this demo setup; no schema/legacy migration or external service is added.

The populated local app is left running at `http://localhost:8080/Faisal/SessionSpot_Project/index.html` against **sessionspot_demo**. Only temporary reproduction/regression services are stopped after verification. Main/history are not rewritten or backdated, and no Moodle submission is performed.

---

# SessionSpot Stage 2 — executed backend verification

December 10, 2026 · COMP 3540 · Team G13. Stage 2 starts from the exact verified Stage 1 commit `9cb1546e68c5a156af34564292d9e8b384d9b10d`. The cumulative branch is `completion/stage2-backend`; main remains the submitted baseline. The Stage 1 development database was privately snapshotted before edits and was not used for fixtures. Tests use the fresh `/private/tmp/ss-stage2-verify` instance, `sessionspot_verify_stage2`, on loopback port 8082.

## Transactions and concurrency

| Executed check | Passed | Failed |
| --- | ---: | ---: |
| Existing HTTP backend acceptance | 39 | 0 |
| Stage 2 inventory/recovery HTTP and SQL checks | 33 | 0 |
| Live transaction isolation/deadlock/timeout checks | 10 | 0 |
| Administrator revocation race and last-admin checks | 5 | 0 |
| Existing stability/security/outage-restart suite | 21 | 0 |
| Stage 1 settings/provenance/security regression suite | 26 | 0 |
| Existing JavaScript regression suite | 67 | 0 |
| Static frontend audit | 15 pages / 439 references | 0 |

The transaction suite reads `information_schema.INNODB_TRX` through a test-only observer and sees the application's live transaction isolation as **SERIALIZABLE**. It verifies the three-second InnoDB row-lock and five-second metadata-lock settings. Two separate PHP/PDO processes deliberately acquire two disposable fixture rows in opposite orders, causing a real deadlock. Both logical operations finish through bounded retries and each update is applied once. A separately held row forces actual lock-wait exhaustion: exactly three attempts, safe 503, unchanged data and no open transaction. A non-transient exception rolls back once, and an ambiguous connection failure is classified as non-retriable. The PDO connection timeout is configured as five seconds.

The HTTP last-ticket test authenticates two different accounts with separate cookie jars. A separate SQL connection holds their event row until **two InnoDB lock waits** prove that the requests overlap. Releasing it yields **one HTTP 200, one HTTP 409, one confirmed booking, one item and sold=1**. Independent sessions for the same user replay one request identifier and receive one reference/allocation. Concurrent cancellations return true/false and release stock once. A changed payload cannot reuse a cancelled request key.

Test-only triggers in the isolated database cause an item INSERT failure after earlier work, and force a zero-row conditional stock UPDATE after validation. Neither returns false success: stock, booking, all items and audit roll back together. A deliberately inconsistent cancellation quantity is rejected and earlier decrements roll back; the disposable fixture is repaired afterward. A capacity reduction races a reservation and always preserves `sold <= capacity`. The final SQL reconciliation finds zero differences between ticket sold counts and confirmed booking-item quantities. Ticket name/price edits preserve historical snapshots/totals.

Critical inventory writes lock event → ticket IDs ascending → booking IDs (ascending for bulk cancellation). Conditional stock increment/decrement and capacity guards verify affected rows. Reservation/cancellation/event-status callbacks contain only transactional SQL and may retry 1205/1213/40001 at most three times. The event editor writes poster files and therefore is not automatically replayed; rollback and new-file cleanup remain. Email/session effects and ambiguous connection failures are not retried.

The administrator race test queues a role revocation before an already-authorized request attempts to restore its own Admin role. Authorization is rechecked after obtaining the administrator-set lock: revocation succeeds, the stale request gets 401, one active administrator remains, self-suspension/demotion is rejected and the revoked session cannot change site settings. Existing fixture administrator roles/statuses are restored in a finally block. No role fixture operations touch the development database.

## Password recovery

No email relay or paid service is used. The existing restricted CLI `scripts/manage.php issue-reset` issues a real 30-minute reset link for an active account; it now revokes previous unused links through the shared recovery service. Tests confirm hash-only storage/system provenance, expired and malformed/unknown token rejection, replaced-link rejection, CSRF enforcement, single use, revocation of two prior sessions, rejection of the old password and successful normal login with the recovered password. An authenticated password change also invalidates outstanding recovery links. Idle and absolute session expiry are exercised with disposable session files. The existing reset webpage returns its real form, and its unchanged controller submits fragment tokens through the reset API; reset consumption is tested by HTTP. No public endpoint returns a token, and recovery consumption adds its own throttle.

Instructor steps (with the app running):

```sh
cd /Applications/XAMPP/xamppfiles/htdocs/Faisal/SessionSpot_Project
/Applications/XAMPP/xamppfiles/bin/php scripts/manage.php issue-reset
```

Enter an existing active account email, privately open the printed `reset-password.html#token=...` link, enter/confirm the new password on that page and sign in normally. No database admin edits, default password or external email setup are needed. See DATABASE_SETUP.md for restrictions. Browser password-form submission was not automated in this pass; the actual CLI issuance, webpage load, CSRF-protected HTTP reset and subsequent login are tested.

## Remaining workflows and preservation

The existing backend/stability/Stage 1 suites verify individual/organization signup, no public role escalation, actual password hashes, login/logout, cookies and session invalidation, profiles and organization ownership, draft privacy/publication, decoded poster upload/delivery and SVG rejection, personal/organization events, reservation/history/cancellation, unauthorized event/booking denial, admin moderation, persistent settings with real registration-closure effects, restricted audit data, CSRF, cross-site origin protection, throttling and private paths. Native prepared statements remain enabled. The stability suite stops and restarts only the verification database and checks genuine 503 plus retained data.

Targeted browser checks additionally verified authenticated search (0 matches then 5 matching event cards), a persisted saved event (Saved events shows 1), Calendar navigation, and an authorized attendee view showing one real booking/ticket. Browser CSV download capture was interrupted by loss of the test tab; OS/in-app-browser file delivery is **NOT VERIFIED**. Existing CSV escaping/formula-neutralization and confirmation-content tests pass, and the unchanged export handler uses the authorized attendee data. This interruption is not represented as a successful delivered download.

Both stylesheets, all 21 asset/font/icon/license files, all nine production JavaScript files and all 15 HTML pages are unchanged from Stage 1. No Figma redesign, schema migration, legacy-data conversion, online payment or demonstration dataset is added. Automated fixture events/accounts stay in the guarded disposable instance. Outbound email delivery, external HTTPS deployment and a new full responsive/pixel/browser-engine certification are outside this stage.

## Reproduction and test notes

Create a fresh isolated extraction, then:

```sh
python3 scripts/start_local.py --port 8082 --database sessionspot_verify_stage2 --base-path /SessionSpot
export SESSIONSPOT_APP_ROOT="$PWD"
export SESSIONSPOT_TEST_URL="http://localhost:8082/SessionSpot"
python3 tests/backend_api.py
php tests/stage2_transactions.php
python3 tests/stage2_api.py
python3 tests/stage2_admin.py
python3 tests/stage1_api.py
python3 tests/stability_v1.py
node --test tests/*.test.mjs
python3 tests/static_audit.py
```

Use the XAMPP PHP binary where `php` is not on PATH. Run database-mutating suites sequentially. The new transaction tests refuse a missing or mismatched isolated configuration and use a root observer only on that private test socket. Temporary failure triggers are removed; all administrator role/status fixtures are restored. Raw reports, sessions, tokens, credentials, backups and test databases remain private/ignored. Package allowlisting includes the new regression tools.

Initial test-harness runs exposed a compound-trigger delimiter error and a race barrier that exceeded the deliberately short lock timeout. Those harness issues were corrected before the final successful runs above. No failed or interrupted run is counted as passing. Stage 1's unchanged schema migration suite was not rerun unnecessarily; its earlier evidence is retained below.

The actual development app remains at `http://localhost:8080/Faisal/SessionSpot_Project/index.html`, with its existing database and Stage 1 settings/provenance intact. History is not rewritten or backdated. No Moodle submission is performed.

---

# SessionSpot Stage 1 — executed verification

December 10, 2026 · COMP 3540 · Team G13. This section records tests actually executed for Stage 1; the older V1 report below is retained as historical evidence only.

| Check | Passed | Failed | Actual scope |
| --- | ---: | ---: | --- |
| Schema, migration and restore assertions | 105 | 0 | Fresh eleven-table schema; populated original V1 ten-table fixture; IDs/creation attributes/FKs; preservation of all original columns/values/constraints; duplicate rejection; repeat migration; restored SQL snapshot; unsupported legacy refusal |
| Existing backend HTTP acceptance | 39 | 0 | Executed against both fresh and populated migrated databases; registration/login/profile/organizations/events/posters/reservations/cancellations/admin/recovery and final-ticket race |
| Stage 1 HTTP/SQL acceptance | 26 | 0 | Final migrated instance; settings authorization/persistence/validation/CSRF; registration closure with existing bookings still functional; save/unsave; audit privacy; reset/seed/throttle provenance; actual 429 enforcement |
| Existing stability/security suite | 21 | 0 | Both fresh and final migrated verification instances; cookies/ownership/concurrent identical booking/cancellation/password changes/private paths and actual isolated database outage/restart |
| JavaScript regression tests | 67 | 0 | All 65 existing tests plus two server-state reconciliation tests protecting distinct activity rows and logout privacy |
| PHP syntax | 12 files | 0 | All shipped server, API and PHP setup/migration tools |
| JavaScript syntax | 9 files | 0 | All production JavaScript modules/scripts |
| Static frontend audit | 15 pages | 0 | 439 local references, main/skip-link targets, unique IDs and safe sensitive-form fallback |
| Clean package staging audit | 82 files | 0 | Allowlisted staging includes migration and tests, resolves 449 references, and passes PHP syntax checks |
| Existing design preservation | 23 files | 0 | Both stylesheets and all 21 assets/fonts/icons/licenses byte-identical to fetched main |
| Active-app private-file checks | 4 paths | 0 | Actual project backup, database dump, archived source and configuration denied over HTTP; healthy bootstrap also confirmed |
| Original local database backup restore | 5 tables | 0 | Restored actual pre-stage table/trigger dump into a separate isolated database; every source column/value matches the unchanged original |

Browser checks used the real isolated PHP/MariaDB application: admin sign-in, settings save feedback, notice persistence after reload, closed-registration feedback, restored registration/notice defaults, visible activity, and final activity refresh without repeated/aliased rows. Final browser console capture contained no warnings/errors. These are targeted frontend regressions, not a new all-page responsive/pixel-parity certification. No CSS, Figma asset or design file was changed.

A local no-op mail transport exercised anonymous reset creation provenance. It proves the handler stores NULL creator/`unauthenticated`, not actual email delivery. Outbound relay delivery remains unconfigured and untested. The original unconfigured-mail failure path and private single-use recovery flow also pass.

The local folder originally had the older five-table PHP app and no Git metadata. Its full file tree, SHA-256 manifest and database dump were preserved privately under `.local-backups/`. The fetched repository contains two commits, both authored by the repository owner, and only the main remote branch at inspection. The newer full-stack V1 source at `c1d5f0a79ea276455d4014813171653652d30524` is the synchronized baseline. There were no local Git commits or tracked-change status to lose. Prior implementation/design reports were inspected from the retained Git history. The newer runtime covers the earlier account/event/reservation functions; the original files and database remain recoverable. No unrelated XAMPP project or system tables were changed.

The active local app runs on its own `sessionspot_stage1` database; fixtures stay in the independent `/private/tmp/ss-stage1-verify` instance. The existing `sessionspot` five-table database was not migrated, reset or replaced. The V1 migration deliberately refuses that incompatible model; transferring those legacy records is a separate conversion, not a silent schema import. Its recoverability was tested as described above.

Reproduce from a fresh disposable extraction configured with `scripts/start_local.py --port 8081 --database sessionspot_verify_stage1 --base-path /SessionSpot`:

```sh
export SESSIONSPOT_APP_ROOT="$PWD"
export SESSIONSPOT_TEST_URL="http://localhost:8081/SessionSpot"
python3 tests/backend_api.py
python3 tests/stage1_api.py
python3 tests/stage1_database.py
python3 tests/stability_v1.py
node --test tests/*.test.mjs
python3 tests/static_audit.py
```

The migrated-database backend/Stage 1 run additionally pointed only the disposable test app at the populated V1 fixture after migration; its original fresh configuration was retained privately. Generated reports/configuration, backups, credentials and raw private records are ignored and excluded from publication. The migration fixture contains only artificial records created by the test, never copied user data. Package allowlisting includes the migration tool and reproducible tests, and excludes private configuration/backups.

Publication uses `completion/stage1-database-requirements`, preserving main as the submitted baseline because post-deadline main changes were not authorized. History is neither rewritten nor backdated. No Moodle submission or unrelated feature development is included.

---

# Historical V1 verification report (before Stage 1)

COMP 3540 · Team G13. This finalization preserves the working PHP/MySQL application, consolidates documentation and verifies a clean, independently configured release. It does not count historical results as freshly executed tests.

## Executed final verification

| Check | PASS | FAIL | Scope |
| --- | ---: | ---: | --- |
| Real backend acceptance | 39 | 0 | Independent XAMPP/PHP/MariaDB verification application |
| Security/concurrency/durability follow-up | 21 | 0 | Same isolated verification instance; actual database outage/restart |
| Current reservation/CSV export tests | 8 | 0 | Tests shipped in the clean release |
| Development regression tests | 65 | 0 | Source checkout, including protected historical fixtures |
| Browser workflows after cleanup | 15 | 0 | Real login, booking/history/cancellation, admin access, forms and error feedback |
| Page/render checks | 30 | 0 | All 15 pages at 1440 and 390 CSS pixels |
| Keyboard skip-link checks | 15 | 0 | Every page's link focuses its main region |
| Static page/dependency audit | PASS | 0 | 15 pages, focusable main regions, unique static IDs and relative dependencies |
| Optional sample seed | PASS | 0 | Two labeled samples created in verification DB; repeat creates none |
| Instructor-database fixture guard | PASS | 0 | Test tools refuse the clean instructor database |
| Original CSS/assets preservation | 23 files | 0 | Both stylesheets and 21 font/icon/SVG/license assets unchanged |

The HTTP suites operate on real PHP/PDO/MariaDB records, not local mocks. They verify individual registration, unique emails, actual password hashing/verification, logout/new-session login, persistent profile updates, invalid input rejection, organization creation/ownership/editing/unverified status, personal and organization events, draft privacy, poster storage/delivery, publication and cross-user discovery.

Reservations are tested with mixed paid/free tickets, server-calculated totals, unique references, matching idempotent retries, changed-request rejection and invalid quantities/categories. Simultaneous requests for the last ticket yield one success and one inventory rejection. Simultaneous identical submissions allocate once. Cancellation restores each category once while retaining historical names/prices. Event cancellation releases all allocations; restoration does not revive cancelled bookings.

Administration is provisioned through the private CLI. Tests cover ordinary-user/foreign-event/foreign-booking denial, admin listings, account and organization suspension/reactivation, session invalidation, CSRF and cross-site-origin rejection, HttpOnly/SameSite cookies and protected configuration/Git/storage paths (including an encoded Git path). Secure recovery tokens are single-use, old credentials are rejected after rotation, and password changes revoke prior sessions. A controlled shutdown of only the isolated verification MariaDB yields genuine 503; restart preserves records. No instructor/development database is reset by tests.

Browser checks used the independent verification application and tested actual credentials, a server-calculated CAD 12.50 booking, My Bookings after reload, cancellation/history and restored paid/free capacities, logout and admin access. The mobile conditional organization form remains usable. Normal browser checks produced no warnings/errors. The deliberately unavailable mail request produced its expected 503 and accurate error feedback. One initial booking-list probe ran before asynchronous loading completed; the settled-state rerun passed.

## Commands and reproducibility

Run acceptance suites only in a **fresh disposable verification extraction**, never the instructor/developer instance:

```sh
python3 scripts/start_local.py --port 8081 --database sessionspot_verify_final --base-path /SessionSpot
export SESSIONSPOT_APP_ROOT="$PWD"
export SESSIONSPOT_TEST_URL="http://localhost:8081/SessionSpot"
python3 tests/backend_api.py
python3 tests/stability_v1.py
node --test tests/exports.test.mjs tests/v1_exports.test.mjs
python3 tests/static_audit.py
```

The suites create their own random test credentials privately in that extraction's ignored `.local/`. The helper checks the matching URL/socket and requires a `sessionspot_verify_*`/`sessionspot_test_*` database before permitting fixture operations. The stability suite stops/restarts **only that isolated MariaDB instance**. Node 22+ is optional for JavaScript tests, not application execution. In the development checkout, `node --test tests/*.test.mjs` also exercises historical fixtures; those fixtures are protected under tests and omitted from this release's production JavaScript/package.

A clean allowlisted staging directory is used for packaging. The final ZIP is extracted into a new temporary renamed folder, configured independently on another port, and checked with a fresh schema/database and the real backend suites again. CRC, safe unique entries, extracted hashes, PHP syntax, relative HTML/CSS/JS dependencies, exactly 15 pages/four main documents and absence of secrets/data are verified. The adjacent final-release verification JSON records the artifact checksum, file count, size and independent-extraction results. Raw working evidence is kept in the private external development archive, not in the ZIP.

## Cleanup and database presentation

A private recovery backup outside the active directory preserves the source, Git history/configuration and a consistent snapshot of only the configured SessionSpot development database. All four earlier ZIPs retain their original hashes. Redundant Markdown reports, generated QA images/reports, duplicate baseline copies, old backups and obsolete tools are archived externally. Important page/design/setup/security/testing information is consolidated into README, DATABASE_SETUP, INSTRUCTOR_TESTING_GUIDE and this report. The obsolete local-state module is a protected historical test fixture, never an application import. Confirmation exports always describe real reservations.

All five identified automated development events and every related source record were preserved; no genuine user record was deleted. A separate instructor database was initialized empty; subsequent non-fixture user accounts are preserved. No automated events or bookings are inserted there. Optional sample events are explicitly labeled educational examples, dated relative to seeding and use coherent CAD prices/capacities. No samples, users, passwords or bookings are inserted automatically. Tests use separate isolated databases and never instructor sample data.

The six Figma-derived screens and nine consistent extensions retain their original styles, fonts, SVGs and components. Obsolete fixed demo dates were removed from decorative HTML ticket text without changing styles/dimensions. No Figma extraction or unnecessary pixel-comparison audit was repeated. Exact pixel equality is not claimed for live data/functional copy differences.

## NOT TESTED / limits and readiness

- Outbound reset/support email is **UNCONFIGURED / NOT TESTED**. The failure path is tested and truthful; private CLI/token recovery is documented. Configure/test a relay before enabling delivery.
- Online payments are **OUT OF SCOPE**. CAD reservations remain due at venue; no booking is falsely marked paid.
- Other browser engines, an OS browser-process restart, new OS print/download delivery and external HTTPS deployment are **NOT TESTED in this pass**. Fresh HTTP sessions, page refresh and actual database restart are tested. Export contents and existing handlers are preserved.
- Full production security certification and exact Figma pixel parity are **NOT CLAIMED**. Public deployment requires HTTPS, backups, monitoring and correct host permissions.

The supplied Part 2 technical requirements are met with these documented configuration/testing limits. The final ZIP is ready for manual Moodle upload after the final extraction checks complete successfully; no Moodle submission is performed. Git history remains intact with uncommitted local changes; no commit or GitHub push is performed automatically. The prior V1 results (57 backend, 33 browser, 30 responsive, 65 JavaScript) remain archived historical evidence rather than being substituted for this verification.
