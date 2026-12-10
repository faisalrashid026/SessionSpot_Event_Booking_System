-- Import into a dedicated database; no accounts, passwords or sample bookings are seeded.
SET NAMES utf8mb4;
SET time_zone = '+00:00';
CREATE TABLE IF NOT EXISTS users (
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT users_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id CHAR(32) PRIMARY KEY, name VARCHAR(80) NOT NULL, email VARCHAR(254) NOT NULL,
 password_hash VARCHAR(255) NOT NULL, role ENUM('User','Admin') NOT NULL DEFAULT 'User',
 status ENUM('Active','Suspended') NOT NULL DEFAULT 'Active', intent ENUM('Attendee','Organizer') NOT NULL DEFAULT 'Attendee',
 session_version INT UNSIGNED NOT NULL DEFAULT 1, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE KEY users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS organizations (
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT organizations_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id CHAR(32) PRIMARY KEY, owner_id CHAR(32) NOT NULL, name VARCHAR(120) NOT NULL,
 category VARCHAR(80) NOT NULL, website VARCHAR(500) NOT NULL DEFAULT '', description TEXT NOT NULL,
 status ENUM('Active','Suspended') NOT NULL DEFAULT 'Active', verified TINYINT(1) NOT NULL DEFAULT 0,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, KEY (owner_id),
 FOREIGN KEY (owner_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS events (
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT events_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id CHAR(32) PRIMARY KEY, owner_id CHAR(32) NOT NULL, organization_id CHAR(32) NULL,
 title VARCHAR(140) NOT NULL, description TEXT NOT NULL, category VARCHAR(80) NOT NULL,
 venue VARCHAR(160) NOT NULL, location VARCHAR(160) NOT NULL, event_date DATE NOT NULL,
 start_time TIME NOT NULL, end_time TIME NOT NULL, starts_at DATETIME NOT NULL, ends_at DATETIME NOT NULL,
 status ENUM('Draft','Published','Archived') NOT NULL DEFAULT 'Draft', before_archive ENUM('Draft','Published') NULL,
 poster_file VARCHAR(80) NULL, poster_mime VARCHAR(40) NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 KEY (owner_id), KEY (organization_id), KEY (status,starts_at),
 FOREIGN KEY (owner_id) REFERENCES users(id), FOREIGN KEY (organization_id) REFERENCES organizations(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS ticket_types (
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT ticket_types_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id CHAR(32) PRIMARY KEY, event_id CHAR(32) NOT NULL, client_key VARCHAR(80) NOT NULL,
 name VARCHAR(80) NOT NULL, description VARCHAR(160) NOT NULL DEFAULT '', price_cents INT UNSIGNED NOT NULL,
 capacity INT UNSIGNED NOT NULL, sold INT UNSIGNED NOT NULL DEFAULT 0,
 UNIQUE KEY (event_id,client_key), UNIQUE KEY (event_id,name), KEY (event_id),
 CONSTRAINT capacity_valid CHECK (capacity >= sold AND capacity > 0),
 FOREIGN KEY (event_id) REFERENCES events(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS bookings (
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT bookings_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id CHAR(32) PRIMARY KEY, reference VARCHAR(32) NOT NULL, user_id CHAR(32) NOT NULL, event_id CHAR(32) NOT NULL,
 attendee_name VARCHAR(80) NOT NULL, attendee_email VARCHAR(254) NOT NULL,
 status ENUM('Confirmed','Cancelled') NOT NULL DEFAULT 'Confirmed',
 payment_status ENUM('DueAtVenue','Free') NOT NULL, total_cents INT UNSIGNED NOT NULL,
 idempotency_key VARCHAR(100) NOT NULL, request_hash CHAR(64) NOT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, cancelled_at DATETIME NULL,
 UNIQUE KEY (reference), UNIQUE KEY (user_id,idempotency_key), KEY (event_id,status), KEY (user_id,created_at),
 FOREIGN KEY (user_id) REFERENCES users(id), FOREIGN KEY (event_id) REFERENCES events(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS booking_items (
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT booking_items_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id CHAR(32) NOT NULL PRIMARY KEY, booking_id CHAR(32) NOT NULL, ticket_type_id CHAR(32) NOT NULL, quantity INT UNSIGNED NOT NULL,
 unit_price_cents INT UNSIGNED NOT NULL, ticket_name VARCHAR(80) NOT NULL,
 UNIQUE KEY booking_items_pair (booking_id,ticket_type_id), CHECK (quantity > 0),
 FOREIGN KEY (booking_id) REFERENCES bookings(id), FOREIGN KEY (ticket_type_id) REFERENCES ticket_types(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS password_resets (
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT password_resets_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id CHAR(32) NOT NULL PRIMARY KEY, token_hash CHAR(64) NOT NULL UNIQUE, user_id CHAR(32) NOT NULL, expires_at DATETIME NOT NULL,
 used_at DATETIME NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY (user_id), FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS saved_events (
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT saved_events_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id CHAR(32) NOT NULL PRIMARY KEY, user_id CHAR(32) NOT NULL, event_id CHAR(32) NOT NULL, UNIQUE KEY saved_events_pair (user_id,event_id),
 FOREIGN KEY (user_id) REFERENCES users(id), FOREIGN KEY (event_id) REFERENCES events(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS audit_log (
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT audit_log_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, actor_id CHAR(32) NULL, action VARCHAR(80) NOT NULL,
 target_id VARCHAR(80) NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY (actor_id,created_at), FOREIGN KEY (actor_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS rate_limits (
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 CONSTRAINT rate_limits_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 id CHAR(32) NOT NULL PRIMARY KEY, bucket CHAR(64) NOT NULL UNIQUE, attempts INT UNSIGNED NOT NULL DEFAULT 0, resets_at DATETIME NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Safe, public-facing operational settings only; secrets remain in private configuration.
CREATE TABLE IF NOT EXISTS admin_settings (
 id CHAR(32) NOT NULL PRIMARY KEY,
 setting_key VARCHAR(80) NOT NULL, setting_value TEXT NOT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by CHAR(32) NULL,
 creation_source ENUM('authenticated','self_registration','system','unauthenticated','legacy_unknown') NOT NULL,
 updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 updated_by CHAR(32) NULL,
 UNIQUE KEY admin_settings_key (setting_key),
 CONSTRAINT admin_settings_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id),
 CONSTRAINT admin_settings_updated_by_fk FOREIGN KEY (updated_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
INSERT IGNORE INTO admin_settings (id,setting_key,setting_value,creation_source) VALUES
 ('a318fcd059514ec8bd59889bdf214001','registrations_open','1','system'),
 ('a318fcd059514ec8bd59889bdf214002','site_notice','','system');
