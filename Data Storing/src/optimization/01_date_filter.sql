-- awal : Penggunaan fungsi YEAR() secara langsung pada kolom event_date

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
WHERE YEAR(c.event_date) = 2023
ORDER BY c.event_date, c.concert_id;

-- Filter diubah menjadi rentang tanggal dengan batas awal inklusif dan batas akhir eksklusif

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
WHERE c.event_date >= '2023-01-01'
  AND c.event_date < '2024-01-01'
ORDER BY c.event_date, c.concert_id;