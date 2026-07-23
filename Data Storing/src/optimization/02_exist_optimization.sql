-- Query awal:
-- Join antara tabel concert dan document dapat menghasilkan
-- baris concert yang berulang apabila satu concert memiliki
-- lebih dari satu recording

SELECT DISTINCT
    c.concert_id,
    c.event_date,
    a.artist_name,
    v.venue_name
FROM concert AS c
JOIN document AS d
    ON d.concert_id = c.concert_id
JOIN artist AS a
    ON a.artist_id = c.artist_id
JOIN venue AS v
    ON v.venue_id = c.venue_id
WHERE c.event_date IS NOT NULL
ORDER BY c.event_date, c.concert_id;

-- EXISTS digunakan untuk memeriksa apakah suatu concert memiliki
-- minimal satu recording yang terhubung melalui tabel document

SELECT
    c.concert_id,
    c.event_date,
    a.artist_name,
    v.venue_name
FROM concert AS c
JOIN artist AS a
    ON a.artist_id = c.artist_id
JOIN venue AS v
    ON v.venue_id = c.venue_id
WHERE c.event_date IS NOT NULL
  AND EXISTS (
      SELECT 1
      FROM document AS d
      WHERE d.concert_id = c.concert_id
  )
ORDER BY c.event_date, c.concert_id;