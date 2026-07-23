CREATE TABLE IF NOT EXISTS `artist` (
    `artist_id` VARCHAR(64) NOT NULL,
    `artist_name` VARCHAR(255) NOT NULL,

    CONSTRAINT `pk_artist`
        PRIMARY KEY (`artist_id`),

    CONSTRAINT `uk_artist_name`
        UNIQUE (`artist_name`),

    CONSTRAINT `chk_artist_name_not_blank`
        CHECK (TRIM(`artist_name`) <> '')
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci
-- statement-break

CREATE TABLE IF NOT EXISTS `location` (
    `location_id` VARCHAR(64) NOT NULL,
    `city` VARCHAR(150) NULL,
    `state_or_region` VARCHAR(150) NULL,
    `country` VARCHAR(150) NULL,

    CONSTRAINT `pk_location`
        PRIMARY KEY (`location_id`),

    CONSTRAINT `chk_location_has_component`
        CHECK (
            (`city` IS NOT NULL AND TRIM(`city`) <> '')
            OR
            (`state_or_region` IS NOT NULL AND TRIM(`state_or_region`) <> '')
            OR
            (`country` IS NOT NULL AND TRIM(`country`) <> '')
        )
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci
-- statement-break

CREATE TABLE IF NOT EXISTS `venue` (
    `venue_id` VARCHAR(64) NOT NULL,
    `location_id` VARCHAR(64) NULL,
    `venue_name` VARCHAR(255) NOT NULL,

    CONSTRAINT `pk_venue`
        PRIMARY KEY (`venue_id`),

    CONSTRAINT `chk_venue_name_not_blank`
        CHECK (TRIM(`venue_name`) <> ''),

    CONSTRAINT `fk_venue_location`
        FOREIGN KEY (`location_id`)
        REFERENCES `location` (`location_id`)
        ON UPDATE CASCADE
        ON DELETE SET NULL,

    INDEX `idx_venue_location_id` (`location_id`),
    INDEX `idx_venue_name` (`venue_name`)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci
-- statement-break

CREATE TABLE IF NOT EXISTS `concert` (
    `concert_id` VARCHAR(64) NOT NULL,
    `artist_id` VARCHAR(64) NOT NULL,
    `venue_id` VARCHAR(64) NOT NULL,
    `event_date` DATE NOT NULL,

    CONSTRAINT `pk_concert`
        PRIMARY KEY (`concert_id`),

    CONSTRAINT `uk_concert_natural`
        UNIQUE (`artist_id`, `venue_id`, `event_date`),

    CONSTRAINT `fk_concert_artist`
        FOREIGN KEY (`artist_id`)
        REFERENCES `artist` (`artist_id`)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT `fk_concert_venue`
        FOREIGN KEY (`venue_id`)
        REFERENCES `venue` (`venue_id`)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    INDEX `idx_concert_artist_id` (`artist_id`),
    INDEX `idx_concert_venue_id` (`venue_id`),
    INDEX `idx_concert_event_date` (`event_date`)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci
-- statement-break

CREATE TABLE IF NOT EXISTS `collection` (
    `collection_id` VARCHAR(64) NOT NULL,
    `collection_identifier` VARCHAR(255) NOT NULL,
    `collection_name` VARCHAR(255) NOT NULL,
    `source_url` VARCHAR(512) NOT NULL,

    CONSTRAINT `pk_collection`
        PRIMARY KEY (`collection_id`),

    CONSTRAINT `uk_collection_identifier`
        UNIQUE (`collection_identifier`),

    CONSTRAINT `uk_collection_source_url`
        UNIQUE (`source_url`),

    CONSTRAINT `chk_collection_identifier_not_blank`
        CHECK (TRIM(`collection_identifier`) <> ''),

    CONSTRAINT `chk_collection_name_not_blank`
        CHECK (TRIM(`collection_name`) <> ''),

    CONSTRAINT `chk_collection_source_url`
        CHECK (`source_url` LIKE 'https://archive.org/details/%')
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci
-- statement-break

CREATE TABLE IF NOT EXISTS `recording` (
    `recording_id` VARCHAR(64) NOT NULL,
    `collection_id` VARCHAR(64) NOT NULL,
    `archive_identifier` VARCHAR(255) NOT NULL,
    `title` TEXT NOT NULL,
    `item_url` VARCHAR(768) NOT NULL,

    CONSTRAINT `pk_recording`
        PRIMARY KEY (`recording_id`),

    CONSTRAINT `uk_recording_archive_identifier`
        UNIQUE (`archive_identifier`),

    CONSTRAINT `uk_recording_item_url`
        UNIQUE (`item_url`),

    CONSTRAINT `chk_recording_archive_identifier_not_blank`
        CHECK (TRIM(`archive_identifier`) <> ''),

    CONSTRAINT `chk_recording_title_not_blank`
        CHECK (TRIM(`title`) <> ''),

    CONSTRAINT `chk_recording_item_url`
        CHECK (`item_url` LIKE 'https://archive.org/details/%'),

    CONSTRAINT `fk_recording_collection`
        FOREIGN KEY (`collection_id`)
        REFERENCES `collection` (`collection_id`)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    INDEX `idx_recording_collection_id` (`collection_id`)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci
-- statement-break

CREATE TABLE IF NOT EXISTS `document` (
    `recording_id` VARCHAR(64) NOT NULL,
    `concert_id` VARCHAR(64) NOT NULL,

    CONSTRAINT `pk_document`
        PRIMARY KEY (`recording_id`),

    CONSTRAINT `fk_document_recording`
        FOREIGN KEY (`recording_id`)
        REFERENCES `recording` (`recording_id`)
        ON UPDATE CASCADE
        ON DELETE CASCADE,

    CONSTRAINT `fk_document_concert`
        FOREIGN KEY (`concert_id`)
        REFERENCES `concert` (`concert_id`)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    INDEX `idx_document_concert_id` (`concert_id`)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci
