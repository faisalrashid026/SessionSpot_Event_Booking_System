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
