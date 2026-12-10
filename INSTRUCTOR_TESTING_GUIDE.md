# SessionSpot Instructor Testing and User Guide

COMP 3540 | Team G13

This guide explains how to access, use and evaluate SessionSpot after installation.

## 1. Before You Begin

Complete the [installation and database setup](DATABASE_SETUP.md) first.

We recommend using the populated demonstration database so that you can explore the application without creating every account, event and reservation manually.

## 2. Login Credentials

From the SessionSpot project directory, run the appropriate command after completing the database configuration.

**Windows:**

```powershell
C:\xampp\php\php.exe scripts\seed_demo.php --database=sessionspot_demo --yes
```

**macOS:**

```bash
/Applications/XAMPP/xamppfiles/bin/php scripts/seed_demo.php --database=sessionspot_demo --yes
```

The script displays the generated demonstration password and account information. Open the application URL, select Sign in and enter one of the email addresses below together with the generated password.

Running the seed command again retrieves retained credentials without resetting existing records. If an account password has changed, follow the private recovery procedure described later in this guide.

## 3. Demonstration Accounts

| Sign in as | Useful immediate scenarios |
| --- | --- |
| `attendee@example.test` / Alex Morgan | My Bookings starts with 7 Upcoming, 1 Past, 2 Cancelled; open the mixed Innovation Summit booking, free career/speaking reservations and past Local Arts Exhibition; Saved events has 4 |
| `attendee2@example.test` / Taylor Chen | Second independent session, VIP and mixed coffee booking, free market/skills tickets |
| `organizer@example.test` / Priya Shah | Personal organizer dashboard: speaking workshop + bootcamp, real attendees and CAD booking value |
| `education@example.test` / Maya Thompson | Westbridge Learning Collective; career fair, student preparation and Last Seat Lab |
| `business@example.test` / Elliot Brooks | Foundry summit/coffee/networking events, sold-out coffee categories, private draft technology meetup and multiple attendees |
| `community@example.test` / Sam Rivera | Riverside market, skills and creative workshops, past arts exhibition and archived open house |
| `admin@example.test` / Jordan Ellis | Seven accounts, three organizations, fourteen events, bookings, persistent settings and restricted audit history |

All people, organizations, venues and events are fictional educational examples. Prices are in CAD and due at venue; no online payment is collected. The initial dataset has 27 bookings/29 items; normal evaluation bookings add history. All statistics and stock quantities are real database calculations.

## 4. Recommended Evaluation Sequence

1. Open discovery: Innovation Summit is featured, posters are local and distinct, and search/category/date/price filters combine with saved/calendar views. Guests see eleven published future events, including sold-out Founders & Coffee. Draft, archived and past events stay out of public discovery.
2. As Alex, inspect Upcoming/Past/Cancelled tabs, a mixed-ticket confirmation, four saved events and Calendar. Reserve a free Community Skills Exchange ticket, inspect the generated reference, then cancel it; stock returns once and cancelled history remains.
3. As Priya or an organization owner, open Manage events, edit an owned event and inspect Attendees/CSV. Business ownership includes a private Draft meetup; community ownership includes the Archived open house and past arts exhibition. Do not reduce capacity below allocated stock.
4. For the last-ticket scenario, use two different authenticated browsers/private sessions (Alex and Taylor). Open Last Seat Lab, which initially has exactly **one remaining ticket**. Submit one ticket in each; one succeeds and one gets an availability conflict. The seed deliberately does not reset inventory after this exercise. Use a new dedicated demo database for a fresh scenario.
5. As Admin, inspect live counts, organizations and activity. Save an optional public notice or toggle registration availability, then reload to verify persistence. Restore desired settings afterward. Ordinary users cannot access these controls. Password recovery is available through the private local procedure described below.
6. Rerun the seed and confirm it validates without overwriting your edits, bookmarks, settings or bookings. The generated password is retained privately; use `scripts/manage.php issue-reset` if an account's password has been changed and needs recovery.

No real password/configuration or database dump is committed. Poster sources, deterministic fixture definitions, installer and tests are included in the repository. The application includes transaction, session, record provenance and password recovery protections.

---

## 5. Detailed Application Walkthrough

Install the current GitHub repository or corresponding release archive on **your own computer** using DATABASE_SETUP.md. Localhost refers to the machine running Apache, not a remotely accessible developer website. A clean schema starts empty; the recommended demonstration setup above populates it with accounts, organizations, events and reservations. Use your chosen local URL throughout a workflow; the optional Mac launcher prints it.

1. **Individual registration:** Create account → An individual. Enter name, unique email and a password of 8–72 bytes including a number. Confirm it and accept the local terms. Registration saves a real database account and opens Sign in. Use the actual password; sign out and sign in again to verify persistence.
2. **Organization registration:** Create account → A business or organization. Complete the owner fields, organization name and category. Website/description are optional. Categories include companies, universities/education, nonprofits, community, government/public institutions and Other. The owner can use the organization immediately; it remains unverified. Settings also allows organization creation/editing later.
3. **Create an event:** Manage events → Create event. Select Personal event or an owned organization. Enter title, description, venue/address, a future date and a same-day time range such as `9:00 AM – 12:00 PM`, interpreted in America/Vancouver. Every regular account can both organize and book; attending/organizing does not permanently restrict capabilities.
4. **Poster and tickets:** Choose an event poster → select PNG/JPEG/WebP up to 1 MB and 20 million pixels → Use this poster. Add distinct ticket categories (up to five), CAD prices and capacities. Price 0 supports free tickets. For example, General admission CAD 12.50/capacity 8 and Free student ticket CAD 0/capacity 4.
5. **Draft and publish:** Save as Draft, find it under Drafts and reopen the editor to verify saved fields/poster. Change Status to Published and save. It becomes discoverable to other users when its owner/organization is active and its start is in the future. Use default poster and save to remove custom artwork; Cancel in the dialog discards that dialog's pending selection.
6. **Another account:** Open a private browser session or sign out and register a second account. Search the new event's title, open it and select tickets. Check server-confirmed totals: two CAD 12.50 tickets plus a free ticket total CAD 25.00. Priced tickets say **Payment due at venue · CAD**; free selections require no payment. No online payment or paid-status claim is made.
7. **History:** Confirm the reservation, note its reference and follow View my bookings. Check details/confirmation. Reload, sign out and sign in again: the record remains. Personal My Bookings is separate from organization-owned event management. Download/print uses the saved reference, quantities and booked prices.
8. **Organizer:** Sign in as the event owner → Manage events → Attendees. Verify the actual reservation, count, reference and quantities; optionally export CSV. Dashboard values derive from the same records, not hardcoded fixture totals.
9. **Cancel:** As attendee, open the upcoming confirmed booking → Cancel reservation → confirm. It remains under Cancelled, and each ticket category's availability is restored once. Past bookings cannot be cancelled. Cancelling an event cancels all confirmed reservations; restoring the event does not revive cancelled bookings.
10. **Admin:** Sign in using `admin@example.test` and the generated demonstration password. For an empty database, create an administrator privately through `scripts/manage.php create-admin` as described in DATABASE_SETUP.md. Review users, organizations, events, bookings and recent activity; try suspension/reactivation or event moderation on disposable instructor records. Confirmation dialogs precede these operations. An ordinary user cannot invoke admin endpoints or edit someone else's event/booking by altering storage, URLs or forms.
11. **Profile and organization:** Save a name change in Settings and reload. An email change requires the current password. Edit the owned organization and check that another account cannot manage it.
12. **Recovery:** Forgot password requires configured outbound mail. If unavailable, it reports a genuine service error. Use `php scripts/manage.php issue-reset` from the trusted local terminal, enter the registered active email, then privately open the printed 30-minute link in reset-password.html. Change the password there and sign in again. The old password and prior sessions stop working; expired/used/invalid links are rejected. No external email service is required for this instructor workflow.

Navigation preserves index, event, reserve, confirmation, my-bookings, login, register, forgot-password, reset-password, profile, dashboard, create-event, attendees, admin and help (`.html`). Empty states are normal in a fresh database. Notifications provides booking guidance; Help explains account/payment/cancellation behavior. There is no fake SSO or insecure remember-me control.

The recommended demonstration installation already contains fictional educational events. You may also create your own events after signing in as an organizer. Automated acceptance tests use separate disposable records. The fresh-release verification commands and PASS/FAIL/NOT TESTED limits are in TEST_REPORT.md.


## 6. Administration and Settings Verification

Sign in using the demonstration administrator account, open Site settings, add a public notice and save. Reload or sign in from a fresh session to verify persistence. Disable new registrations and verify the signup form explains closure and the API also refuses registration. Existing accounts can still sign in and reserve/cancel. Re-enable registration and clear the notice afterward. Ordinary users and anonymous requests cannot save settings; CSRF remains required. Activity displays only permitted action/time/actor information.

## 7. Database Structure and Course Evidence

For Part 3 database evidence, show the eleven-table structure and the `id`, `created_at`, `created_by`, `creation_source` columns in every table. Explain the ten functional tables plus the additional rate-limiting table using DATABASE_SETUP.md. A NULL creator is intentional for documented system/anonymous/unknown historical records, not a missing column. Never display password/reset hashes, rate-limit buckets or private database credentials in screenshots.


## 8. Advanced Transaction and Concurrency Testing

The automated concurrency demonstration uses disposable test records, not the instructor/development database. Follow TEST_REPORT.md to run the isolated suites. The final-ticket race deliberately holds an event row until two independent authenticated sessions are waiting in InnoDB; release yields one confirmed booking and one inventory conflict. `tests/stage2_transactions.php` also observes live SERIALIZABLE isolation, forces a real deadlock and verifies bounded lock-wait exhaustion and rollback. No production test-only endpoint or bypass is installed.


## 9. Supporting Documentation

| Document | Purpose |
| --- | --- |
| [Project README](README.md) | Project overview and Figma design |
| [Installation guide](DATABASE_SETUP.md) | Configuration and troubleshooting |
| [Database relationships](docs/DATABASE_ERD.md) | Database structure |
| [Final verification report](docs/verification/FINAL_TEST_REPORT.md) | Testing evidence and limitations |
| [Detailed testing report](TEST_REPORT.md) | Technical and historical test results |

These walkthroughs explain how to evaluate the application. They do not imply that every manual testing scenario has already been completed.
