# Internet Archive Dead & Company Scraper

Scraper memakai tepat satu URL collection:

`https://archive.org/details/DeadAndCompany`

Kode berada pada package `src.scraping`. Hasil scraping disimpan pada
`data/raw`, sedangkan laporan proses disimpan pada `data/reports/scraping`.

## Struktur

```text
Data Scraping/
├── data/
│   ├── raw/
│   └── reports/
│       └── scraping/
├── src/
│   ├── __init__.py
│   └── scraping/
│       ├── __init__.py
│       ├── .env.example
│       ├── collection_url.txt
│       ├── config.py
│       ├── browser_client.py
│       ├── entity_builder.py
│       ├── utils.py
│       ├── validation.py
│       └── main.py
├── requirements.txt
└── run_scraping.ps1
```

## Instalasi

Jalankan dari folder `Data Scraping`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install chromium
Copy-Item src\scraping\.env.example src\scraping\.env
```

Isi identitas asli pada `src/scraping/.env`.

## Pengujian

```powershell
python -m src.scraping.main --max-items 20 --max-scrolls 10 --headed
```

## Run final

```powershell
python -m src.scraping.main --max-items 100 --max-scrolls 40
```

## Output raw

```text
data/raw/
├── raw_collection_items.json
├── collections.json
├── artists.json
├── locations.json
├── venues.json
├── concerts.json
└── recordings.json
```

## Output laporan

```text
data/reports/scraping/
├── scraping_report.json
├── failed_pages.json
├── validation_errors.json
├── unparsed_items.json
└── parsing_issues.json
```

`raw_collection_items.json` adalah input utama preprocessing final. Enam JSON
domain lain merupakan snapshot hasil parsing awal untuk keperluan audit
before–after.

Jangan commit file `.env`; commit hanya `.env.example`.
