# SessionSpot — Event Registration and Ticket Booking Management System

**COMP 3540-02 — Advanced Web Design and Programming**

Thompson Rivers University | Fall 2026 | Team G13

Instructor: Dr. Ghazanfar Latif

## Start Here: Instructor Evaluation

The following documents provide everything needed to install, operate and evaluate SessionSpot. We recommend reading them in this order.

| Step | Document | Purpose |
| --- | --- | --- |
| 1 | [README](README.md) | Understand the project and review the quick start instructions below. |
| 2 | [Installation and Database Setup](DATABASE_SETUP.md) | Install the application, configure the database and generate demonstration accounts. |
| 3 | [Instructor Testing Guide](INSTRUCTOR_TESTING_GUIDE.md) | Obtain login credentials and follow detailed application walkthroughs. |
| 4 | [Database Relationships](docs/DATABASE_ERD.md) | Review the database structure and relationships. |
| 5 | [Final Verification Report](docs/verification/FINAL_TEST_REPORT.md) | Review completed tests, supporting evidence and remaining limitations. |
| 6 | [Detailed Testing Report](TEST_REPORT.md) | Review the technical verification performed throughout development. |

For the quickest evaluation, we recommend using the populated demonstration database. It provides existing accounts, organizations, events and reservations without requiring the instructor to create every record manually.

## Project overview

SessionSpot is a database-driven web application that brings attendees,
event organizers and administrators together through a single platform.
It supports event discovery, ticket reservations, booking management,
event publication and system administration.

## Technologies

- HTML5, CSS3 and JavaScript
- PHP and MySQL/MariaDB
- XAMPP and Apache
- Figma for interface design
- Git and GitHub for version control

## Recommended instructor evaluation

For the most complete evaluation, install SessionSpot using the
populated demonstration database described in DATABASE_SETUP.md.

The demonstration provides:

- Seven ready-to-use fictional user accounts.
- Three fictional organizations.
- Fourteen events with local posters.
- Twenty-four ticket categories.
- Twenty-seven initial bookings and eleven saved events.
- Populated organizer and administrator dashboards.

### Account access

Run the demonstration seed command using your installed PHP
executable. The script displays the locally generated demonstration
password and account email addresses.

The instructor may either use an existing demonstration account
or register a new individual or organization account.

New accounts can immediately browse all eligible published events
in the populated database. Their personal booking history and saved
events initially remain empty until they make reservations or save
events themselves.

Every regular individual account can attend events and organize
personal events. Organization accounts additionally allow their
owners to manage events under an organization profile.

Organization categories include companies, educational institutions,
nonprofits, community organizations, government/public institutions
and other organizations.

### Suggested evaluation order

1. Browse the public event catalogue.
2. Sign in as attendee@example.test to inspect existing reservations.
3. Register a new individual account and make a reservation.
4. Sign in as organizer@example.test to inspect personal event management.
5. Sign in as education@example.test, business@example.test or
   community@example.test to inspect organization event management.
6. Sign in as admin@example.test to inspect administration.
7. Follow INSTRUCTOR_TESTING_GUIDE.md for detailed functional testing.

All demonstration data is fictional. No external email service,
payment gateway or image API is required for the core demonstration.

A clean schema without demonstration seeding starts empty.
For instructor evaluation, the populated installation is recommended.

## Instructor quick start

1. Clone or download the repository.
2. Install XAMPP and start Apache and MySQL.
3. Place the project inside the XAMPP htdocs directory.
4. Follow DATABASE_SETUP.md to configure the database.
5. Enable local demonstration mode in the private configuration.
6. Run the demonstration seed command from the project directory.

macOS:

    /Applications/XAMPP/xamppfiles/bin/php scripts/seed_demo.php --database=sessionspot_demo --yes

Windows:

    C:\xampp\php\php.exe scripts\seed_demo.php --database=sessionspot_demo --yes

7. Retrieve the demonstration credentials displayed by the script.
8. Open index.html using the configured Apache localhost URL.

## Demonstration accounts

| Email | Purpose |
| --- | --- |
| admin@example.test | Administration |
| attendee@example.test | Attendee reservations |
| attendee2@example.test | Independent attendee testing |
| organizer@example.test | Personal event management |
| education@example.test | Educational organization |
| business@example.test | Business organization |
| community@example.test | Community organization |

The initial demonstration contains seven accounts, three organizations,
fourteen events, twenty-four ticket categories, twenty-seven bookings,
twenty-nine booking items and eleven saved events.

All demonstration records are fictional. Passwords are generated and
retained privately by the demonstration setup script.

## Documentation

- [Database setup](DATABASE_SETUP.md)
- [Instructor testing guide](INSTRUCTOR_TESTING_GUIDE.md)
- [Test report](TEST_REPORT.md)
- [Database schema](schema.sql)
- [Figma design](https://www.figma.com/design/R4uts93cpB94GfJPufj2mU/Project-Interface-Design-v1?node-id=0-1)

## Figma Design and Implementation

We used Figma to establish the visual direction, page layouts and user experience of SessionSpot before implementing the functional application.

[View the original SessionSpot Figma design](https://www.figma.com/design/R4uts93cpB94GfJPufj2mU/Project-Interface-Design-v1?node-id=0-1)

The original design contains six principal screens, which correspond to the following implemented webpages.

| Original Figma screen | Implemented webpage | Purpose |
| --- | --- | --- |
| [Event discovery](https://www.figma.com/design/R4uts93cpB94GfJPufj2mU/Project-Interface-Design-v1?node-id=2-2) | `index.html` | Discover and browse available events. |
| [Registration](https://www.figma.com/design/R4uts93cpB94GfJPufj2mU/Project-Interface-Design-v1?node-id=2-238) | `register.html` | Create an individual or organization account. |
| [Login](https://www.figma.com/design/R4uts93cpB94GfJPufj2mU/Project-Interface-Design-v1?node-id=2-240) | `login.html` | Access an existing account. |
| [Reservation](https://www.figma.com/design/R4uts93cpB94GfJPufj2mU/Project-Interface-Design-v1?node-id=2-242) | `reserve.html` | Select tickets and complete a reservation. |
| [Organizer dashboard](https://www.figma.com/design/R4uts93cpB94GfJPufj2mU/Project-Interface-Design-v1?node-id=2-307) | `dashboard.html` | Manage events and organizer activities. |
| [My bookings](https://www.figma.com/design/R4uts93cpB94GfJPufj2mU/Project-Interface-Design-v1?node-id=2-372) | `my-bookings.html` | Review and manage personal reservations. |

During implementation, we extended these six designs into fifteen functional webpages while maintaining a consistent visual identity through typography, colors, navigation, buttons, cards and reusable interface components.

The implemented application also incorporates live database content, account validation, conditional registration fields, reservation availability and role-specific functionality. Consequently, some interface elements differ from the original static designs to accommodate actual application behavior.

The original Figma design remains the visual reference for the project. However, exact pixel-level equivalence has not been fully verified.

Selected screenshots of the implemented application are available in the [interface screenshots folder](docs/screenshots/).

## Database structure

| Table | Purpose |
| --- | --- |
| users | User accounts |
| organizations | Organization management |
| events | Event records |
| ticket_types | Ticket categories and inventory |
| bookings | Reservations |
| booking_items | Reserved ticket quantities |
| password_resets | Password recovery |
| saved_events | Saved events |
| audit_log | Administrative activity |
| admin_settings | Application settings |
| rate_limits | Security infrastructure |

There are ten functional tables and one additional security table.
Each table includes id, created_at, created_by and creation_source.

## Principal database relationships

- Users own organizations and events.
- Organizations may host multiple events.
- Events contain multiple ticket types.
- Users make bookings for events.
- Bookings contain booking items.
- Booking items reference ticket types.
- Users can save multiple events.
- Password recovery records reference users.
- Administrative activity and settings reference users where applicable.

See schema.sql for the complete foreign-key definitions.

## Webpage structure

| Page | Purpose |
| --- | --- |
| index.html | Event discovery |
| event.html | Event details |
| reserve.html | Ticket reservations |
| confirmation.html | Booking confirmation |
| my-bookings.html | Booking management |
| login.html | Authentication |
| register.html | Registration |
| forgot-password.html | Recovery request |
| reset-password.html | Password replacement |
| profile.html | Account settings |
| dashboard.html | Organizer dashboard |
| create-event.html | Event management |
| attendees.html | Attendee management |
| admin.html | Administration |
| help.html | Application guidance |

## Security and concurrency

The application implements password hashing, prepared SQL statements,
PHP sessions, cookies, CSRF protection, authorization, rate limiting
and protected poster uploads.

Booking operations use SERIALIZABLE transaction isolation, row locking,
conditional inventory updates, rollback and bounded deadlock retries.

## Scope and limitations

- Online payment processing is outside the project scope.
- Priced reservations are payable at the venue.
- External email delivery requires additional configuration.
- Local CLI password recovery is available for evaluation.
- Windows execution has not been independently verified.
- Complete browser verification remains outstanding.
- Refer to TEST_REPORT.md for recorded test results.

---

## Detailed implementation documentation

### Detailed application and demonstration guide

Team G13 · Advanced Web Design and Programming. SessionSpot is a real PHP/MySQL event-registration and ticket-reservation application, with 15 HTML5 pages, reusable CSS and vanilla JavaScript/Fetch. It is not a static frontend or browser-local account simulation.

## Reproducible instructor demonstration

Use a dedicated `sessionspot_demo` database with the clean `schema.sql` imported. In private `server/config.local.php`, explicitly set `app_env` to `local`, `demo_enabled` to `true`, and the correct loopback URL/database credentials. Then run:

```sh
/Applications/XAMPP/xamppfiles/bin/php scripts/seed_demo.php --database=sessionspot_demo --yes
```

On Windows use `C:\xampp\php\php.exe scripts\seed_demo.php --database=sessionspot_demo --yes`. PHP/GD and the existing database setup are required; no account preregistration, external images or email service is needed. The optional Mac launcher can initialize a fresh dedicated database: `python3 scripts/start_local.py --database sessionspot_demo --base-path /SessionSpot`; explicitly enable demo mode in its generated private config before seeding. Existing configurations are preserved, so do not change their DSN to an unrelated database.

The seed creates **7 fictional accounts, 3 organizations, 14 events, 24 ticket categories, 27 bookings, 29 booking items and 11 saved events**, plus safe audit history and the existing persistent settings. Every dashboard count comes from these records. Relative Vancouver dates include upcoming, past, draft, archived, sold-out and one-seat-left scenarios. Original local PNGs are committed in `assets/demo/posters/` and installed through the existing protected poster system. Historic fixture timestamps are synthetic educational history, not genuine user activity.

All accounts share a randomly generated demonstration-only password, displayed after initialization. Rerun the same command to display retained credentials without resetting records. Passwords are hashed in the database and retained only in the ignored, HTTP-protected `.local/demo-credentials-<database>.json`. Optional `--password-stdin` accepts an initial password through standard input; existing account passwords are never reset on rerun.

| Account | Evaluate |
| --- | --- |
| `admin@example.test` | User/organization/event oversight, settings and restricted activity |
| `attendee@example.test` | Upcoming/Past/Cancelled bookings, mixed/free/venue-price tickets, saved events |
| `attendee2@example.test` | Independent session and second attendee for concurrency |
| `organizer@example.test` | Individual speaking workshop/bootcamp and attendee management |
| `education@example.test` | Westbridge Learning Collective; career events and Last Seat Lab |
| `business@example.test` | The Foundry Business Collective; summit, networking, sold-out coffee and draft meetup |
| `community@example.test` | Riverside Community Studio; market, skills, creative/past/archived events |

The local app now runs against `sessionspot_demo` at `http://localhost:8080/Faisal/SessionSpot_Project/index.html`. Its earlier development database/configuration are preserved privately. A real browser booking/cancellation verification adds one additional cancelled booking to this running copy; a fresh seed remains exactly the counts above. Reruns preserve dates, edits, unsaves, settings and subsequent bookings. A fresh scenario requires a new dedicated demo database; the seed has no destructive reset option. See DATABASE_SETUP.md and INSTRUCTOR_TESTING_GUIDE.md for complete setup/scenarios.

## Stage 2 transactions and local recovery

Critical reservation, cancellation and event inventory operations explicitly use SERIALIZABLE transactions and a shared event → sorted ticket IDs → booking lock order. Stock updates enforce their capacity/quantity predicates and verify affected rows. SQL-only operations retry transient deadlocks/lock waits at most three times; poster writes and ambiguous connection failures are never automatically replayed. Booking history, booked prices and Stage 1 provenance/settings remain intact.

No paid/external email setup is needed for local recovery: run `php scripts/manage.php issue-reset` with the installed XAMPP PHP, enter an existing active account email, and privately open the printed 30-minute link in the existing reset webpage. New links replace older unused links. Successful recovery revokes existing sessions and old credentials. This command is restricted to the trusted local terminal; public API responses never return reset tokens. See DATABASE_SETUP.md for the exact instructor steps and TEST_REPORT.md for executed tests.

## Stage 1 database completion

All eleven tables have a unique `id`, UTC `created_at`, nullable user foreign key `created_by`, and explicit `creation_source`. Administration now persists registration availability and a public site notice, and displays recent activity. Unknown historical creators are not attributed to current owners; system and unauthenticated records have documented provenance. See [DATABASE_SETUP.md](DATABASE_SETUP.md) for the full workflow mapping and safe V1 migration, and [TEST_REPORT.md](TEST_REPORT.md) for newly executed results.

The older five-table PHP application found in the local folder was preserved privately before synchronizing the newer GitHub V1 implementation and its complete history. Its `sessionspot` database remains unchanged. Stages 1 and 2 used the isolated `sessionspot_stage1` database, which remains preserved. The active Stage 3 app uses the dedicated populated demo described above. Tests use separate verification instances. Private backups, configuration and test identities are excluded from Git.

## Features and accounts

Every individual account can browse/reserve tickets, manage personal bookings, create personal events and edit a profile. A business/organization account is a real person plus an owned organization profile. Categories cover companies, education/universities, nonprofits, community organizations, government/public institutions and Other. Owners can publish organization events immediately; organizations are not automatically verified. One owner per organization is supported.

Events support drafts/publication, validated posters, venues/addresses, Vancouver dates/times, free/priced CAD ticket types and capacities. Reservations use server-calculated prices, InnoDB row locks, transactions and idempotency. Cancellation releases inventory exactly once and preserves history. Organizer/attendee/admin views use the same database records. Admin accounts are provisioned privately, with server-side authorization and moderation controls. No online payment is collected: priced reservations show payment due at venue.

## Install or launch

Clone or download the current GitHub repository, or extract the corresponding release archive. Start XAMPP Apache and MariaDB/MySQL, create a **new dedicated database**, import `schema.sql`, and configure `server/config.local.php` from the safe example. Follow [DATABASE_SETUP.md](DATABASE_SETUP.md) for permissions, admin provisioning and troubleshooting.

On the supplied Mac, an optional isolated XAMPP launcher avoids changing existing XAMPP databases:

```sh
python3 scripts/start_local.py
```

It prints the actual local URL; the default is `http://localhost:8080/Faisal/projecPart2/index.html`. Python launches XAMPP binaries; it does not serve PHP. For standard Apache on another computer, the URL depends on that computer's port and htdocs folder, for example `http://localhost/SessionSpot/index.html`. **The developer's localhost is not remotely accessible to the instructor.** No Node/build framework is required to run the app.

A fresh schema contains no accounts or bookings. Choose the deliberate Stage 3 demo setup above, or register/create your own records. The smaller optional `scripts/seed_samples.php` remains available for an already registered owner. Automated regression fixtures stay separate from demonstration records.

## All 15 webpages

| Page | Purpose |
| --- | --- |
| index.html | Public discovery, search/filters, saved events and calendar view |
| event.html | Event details, prices and availability |
| reserve.html | Quantities, attendee details and reservation confirmation |
| confirmation.html | Saved reference, totals, download/print and cancellation |
| my-bookings.html | Personal upcoming/past/cancelled bookings |
| login.html | Real credential sign-in |
| register.html | Individual or conditional organization registration |
| forgot-password.html | Secure reset-email request; delivery requires configuration |
| reset-password.html | Single-use recovery-token password reset |
| profile.html | Profile/password and organization editing |
| dashboard.html | Owned event statistics and draft/published/cancelled management |
| create-event.html | Event/poster/ticket creation, editing and publication |
| attendees.html | Authorized attendee list/search and CSV export |
| admin.html | Authorized users, organizations, events and booking oversight |
| help.html | Reservation/account/payment guidance and configured contact service |

## Structure and design

- `api/index.php`: JSON/session/CSRF boundary and protected poster delivery.
- `server/`: shared PDO, validation, authentication/authorization and domain helpers; local config excluded from Git/releases.
- `js/`: production controllers, API adapter, formatting/validation and UI helpers. PHP/MySQL is the source of truth; no offline identity/booking fallback exists.
- `css/`, `assets/`: approved design styles, local Inter font/license, SVGs and icons.
- `schema.sql`: ten functional InnoDB tables plus the rate-limiting security table, keys/indexes, unique email/reference/idempotency constraints; no accounts or bookings seeded.
- `storage/posters/`: protected writable image storage; private uploaded files are not shipped.
- `scripts/`: XAMPP startup, private admin/recovery, optional sample seeding and allowlisted final-release creation.
- `tests/`: maintained verification tools. The development checkout also retains historical local-state fixtures under protected tests, never as application JavaScript or in this release.
- Four main documents: this README, DATABASE_SETUP, INSTRUCTOR_TESTING_GUIDE and TEST_REPORT.

[Figma design reference](https://www.figma.com/design/R4uts93cpB94GfJPufj2mU/Project-Interface-Design-v1?node-id=0-1). Six original frames map to index (2:2), register (2:238), login (2:240), reserve (2:242), dashboard (2:307) and my-bookings (2:372); nine other pages extend that system. Both stylesheets, all fonts/SVGs/icons and component styling are preserved. Live data, conditional organization fields and removal of fake SSO/obsolete demo text are intentional functional differences. Decorative ticket text is undated. Exact pixel parity is not claimed; no new Figma extraction was performed for final cleanup.

## Limits and future work

Outbound password-reset/support mail needs a configured, tested relay. Unavailable delivery reports a genuine error; private CLI recovery is available. No institutional SSO, insecure remember-me or online gateway is offered. Use HTTPS, backups and operational monitoring before public deployment. Future work may include verified organizations, team invitations, integrated payments and mail-provider integration.

See [INSTRUCTOR_TESTING_GUIDE.md](INSTRUCTOR_TESTING_GUIDE.md) for acceptance steps and [TEST_REPORT.md](TEST_REPORT.md) for executed PASS/FAIL/NOT TESTED results. Historical reports, screenshots, backups and prior ZIPs are preserved in a private development archive outside the active application. The original submission baseline is preserved on `backup/original-submission`; Stage 1 is retained at `9cb1546e68c5a156af34564292d9e8b384d9b10d`; Stage 2 is retained at `ac3432889dc86f5bec49a0c377823891c3e7b487`; cumulative Stage 3 changes are published on `completion/stage3-demo`. No Git history is rewritten or backdated and no Moodle submission is performed.


## Verification and Interface Screenshots

The application was verified using automated tests,
a fresh local installation and Chromium browser testing.

- [Final verification report](docs/verification/FINAL_TEST_REPORT.md)
- [Public browser results](docs/verification/browser-results.json)
- [Authenticated browser results](docs/verification/authenticated-results.json)
- [Password recovery results](docs/verification/recovery-results.json)
- [Interface screenshots](docs/screenshots/)

### Interface Preview

![Event discovery](docs/screenshots/index-1440.png)

![Organizer dashboard](docs/screenshots/dashboard-1440.png)

![Mobile discovery](docs/screenshots/index-390.png)


- [Database relationship diagram](docs/DATABASE_ERD.md)

## AI Usage Disclosure

Throughout the development of SessionSpot, we used AI tools, including ChatGPT and Codex, to assist with brainstorming, project planning, code generation, implementation, debugging, documentation and testing.

These tools helped us translate our project requirements and Figma designs into a functional web application, identify technical issues and improve the system.

Our team remains responsible for the project decisions, design direction, integration, review, evaluation and final submission. The testing reports document the verification performed and identify areas that still require further testing.
