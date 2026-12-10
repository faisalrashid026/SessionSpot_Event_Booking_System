# SessionSpot — Final Verification Report

COMP 3540 — Advanced Web Design and Programming
Team G13
Verification date: December 10, 2026

## Reading This Report

This report summarizes the verification completed during the final development phase. It includes automated checks, browser testing, selected manual interactions and supporting evidence.

The results should be considered together with the documented verification limitations. A completed automated check does not necessarily establish that every related manual workflow has been tested.

For independent evaluation, follow the [instructor testing guide](../../INSTRUCTOR_TESTING_GUIDE.md).

For installation, refer to the [database setup guide](../../DATABASE_SETUP.md).

For detailed historical testing procedures, refer to the [technical testing report](../../TEST_REPORT.md).

## Automated Verification

| Test category | Result |
|---|---|
| Fresh repository installation | Passed |
| Demo database reproduction | 50/50 passed |
| JavaScript tests | 67/67 passed |
| PHP syntax validation | 16 files passed |
| HTML page validation | 15 pages checked |
| Local resource references | 439 checked |
| Public browser checks | 15/15 passed |
| Authenticated browser checks | 22/22 passed |
| Password recovery checks | 2/2 passed |
| Attendee CSV export | Passed |

## Browser Compatibility

Chromium browser testing was conducted at viewport
widths of 1440, 768 and 390 pixels.

All 39 automated browser checks passed.

## Manual Booking Workflow

Playwright recorded the following interactions:

- Event selection and ticket reservation.
- Reservation confirmation.
- Confirmation file download.
- Print confirmation action.
- Navigation to My Bookings.
- Reservation cancellation and confirmation.

These interactions were recorded manually and are
not included in the automated assertion totals.

## Security and Database Integrity

The implementation includes password hashing,
prepared SQL statements, session-based authentication,
role-based authorization, CSRF protection,
transactional reservations and inventory protection.

## Supporting Evidence

- browser-results.json
- authenticated-results.json
- recovery-results.json
- ../screenshots/

## Verification Limitations

- Native Windows installation was not independently tested.
- External email delivery requires configuration.
- Printed confirmation output was not independently inspected.
- Downloaded booking confirmation contents and final
  cancellation status were not independently asserted.
- Full pixel-level comparison against Figma remains unverified.
- Complete organizer publication and poster-upload workflows
  were not independently verified in the final test run.
- Testing used a separate local demo database.

Demo accounts and event records are fictional.
No production payment processing is implemented.
