DROP TRIGGER IF EXISTS `trg_location_validate_bi`
-- statement-break

CREATE TRIGGER `trg_location_validate_bi`
BEFORE INSERT ON `location`
FOR EACH ROW
BEGIN
    IF (
        (NEW.city IS NULL OR TRIM(NEW.city) = '')
        AND
        (NEW.state_or_region IS NULL OR TRIM(NEW.state_or_region) = '')
        AND
        (NEW.country IS NULL OR TRIM(NEW.country) = '')
    ) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Location harus memiliki city, state_or_region, atau country.';
    END IF;
END
-- statement-break

DROP TRIGGER IF EXISTS `trg_location_validate_bu`
-- statement-break

CREATE TRIGGER `trg_location_validate_bu`
BEFORE UPDATE ON `location`
FOR EACH ROW
BEGIN
    IF (
        (NEW.city IS NULL OR TRIM(NEW.city) = '')
        AND
        (NEW.state_or_region IS NULL OR TRIM(NEW.state_or_region) = '')
        AND
        (NEW.country IS NULL OR TRIM(NEW.country) = '')
    ) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Location harus memiliki city, state_or_region, atau country.';
    END IF;
END
-- statement-break

DROP TRIGGER IF EXISTS `trg_collection_url_bi`
-- statement-break

CREATE TRIGGER `trg_collection_url_bi`
BEFORE INSERT ON `collection`
FOR EACH ROW
BEGIN
    IF NEW.source_url <>
        CONCAT(
            'https://archive.org/details/',
            NEW.collection_identifier
        )
    THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'source_url collection tidak sesuai collection_identifier.';
    END IF;
END
-- statement-break

DROP TRIGGER IF EXISTS `trg_collection_url_bu`
-- statement-break

CREATE TRIGGER `trg_collection_url_bu`
BEFORE UPDATE ON `collection`
FOR EACH ROW
BEGIN
    IF NEW.source_url <>
        CONCAT(
            'https://archive.org/details/',
            NEW.collection_identifier
        )
    THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'source_url collection tidak sesuai collection_identifier.';
    END IF;
END
-- statement-break

DROP TRIGGER IF EXISTS `trg_recording_url_bi`
-- statement-break

CREATE TRIGGER `trg_recording_url_bi`
BEFORE INSERT ON `recording`
FOR EACH ROW
BEGIN
    IF NEW.item_url <>
        CONCAT(
            'https://archive.org/details/',
            NEW.archive_identifier
        )
    THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'item_url recording tidak sesuai archive_identifier.';
    END IF;
END
-- statement-break

DROP TRIGGER IF EXISTS `trg_recording_url_bu`
-- statement-break

CREATE TRIGGER `trg_recording_url_bu`
BEFORE UPDATE ON `recording`
FOR EACH ROW
BEGIN
    IF NEW.item_url <>
        CONCAT(
            'https://archive.org/details/',
            NEW.archive_identifier
        )
    THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'item_url recording tidak sesuai archive_identifier.';
    END IF;
END
