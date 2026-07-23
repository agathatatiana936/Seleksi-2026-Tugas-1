# Preprocessing Internet Archive Concert Data

Pipeline ini membaca data scraping pada `data/raw`, kemudian menghasilkan enam
entitas domain yang sudah bersih pada `data/processed`.

## Input utama

- `collections.json`
- `raw_collection_items.json`

File `artists.json`, `locations.json`, `venues.json`, `concerts.json`, dan
`recordings.json` pada folder raw digunakan sebagai snapshot pembanding untuk
laporan before–after. Entitas bersih dibangun kembali dari raw item agar seluruh
ID dan foreign key konsisten setelah alias digabungkan.

## Menjalankan

Dari folder `Data Scraping`:

```powershell
python -m src.preprocess.main
```

Mode strict:

```powershell
python -m src.preprocess.main --strict
```

## Output domain

- `data/processed/collections.json`
- `data/processed/artists.json`
- `data/processed/locations.json`
- `data/processed/venues.json`
- `data/processed/concerts.json`
- `data/processed/recordings.json`

## Output audit

- `data/reports/preprocessing_report.json`
- `data/reports/preprocessing_changes.json`
- `data/reports/rejected_records.json`
- `data/reports/validation_errors.json`
