# SessionSpot - Database Relationships

## Understanding the Database

SessionSpot uses a relational MySQL database to store accounts, organizations, events, ticket categories, reservations and administrative information.

The database contains ten functional tables and one additional security table used for rate limiting.

| Table | Purpose |
| --- | --- |
| `users` | User accounts, authentication and account roles |
| `organizations` | Organization profiles and ownership |
| `events` | Event information, scheduling and publication status |
| `ticket_types` | Ticket categories, prices and inventory |
| `bookings` | Reservation records and booking status |
| `booking_items` | Individual ticket categories and quantities within reservations |
| `password_resets` | Secure password recovery records |
| `saved_events` | Events saved by individual users |
| `audit_log` | Recorded administrative and application activity |
| `admin_settings` | Persistent administrative settings |
| `rate_limits` | Security controls for repeated requests |

Each table includes a unique identifier and creation metadata. The SQL schema remains the authoritative definition of database constraints, relationships and field types.

For installation instructions, refer to the [database setup guide](../DATABASE_SETUP.md). For the overall application architecture, refer to the [project README](../README.md).


COMP 3540-02 | Team G13

```mermaid
erDiagram
    USERS ||--o{ ORGANIZATIONS : owns
    USERS ||--o{ EVENTS : organizes
    ORGANIZATIONS o|--o{ EVENTS : hosts
    EVENTS ||--o{ TICKET_TYPES : contains
    USERS ||--o{ BOOKINGS : makes
    EVENTS ||--o{ BOOKINGS : receives
    BOOKINGS ||--o{ BOOKING_ITEMS : contains
    TICKET_TYPES ||--o{ BOOKING_ITEMS : references
    USERS ||--o{ PASSWORD_RESETS : requests
    USERS ||--o{ SAVED_EVENTS : saves
    EVENTS ||--o{ SAVED_EVENTS : bookmarked
    USERS o|--o{ AUDIT_LOG : performs
    USERS o|--o{ ADMIN_SETTINGS : updates
    USERS o|--o{ RATE_LIMITS : creation_provenance
```

Principal relationships are shown above. All eleven tables also contain id, created_at, created_by and creation_source. See schema.sql for authoritative constraints and definitions.
