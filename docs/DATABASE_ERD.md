# SessionSpot - Database Relationships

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
