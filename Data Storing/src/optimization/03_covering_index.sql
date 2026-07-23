-- 1. penyaringan data berdasarkan collection_id,
-- 2. pengurutan data berdasarkan archive_identifier,
-- 3. pengambilan recording_id langsung dari struktur index yang sama.

CREATE INDEX idx_recording_collection_archive
ON recording (
    collection_id,
    archive_identifier,
    recording_id
);

ANALYZE TABLE recording;