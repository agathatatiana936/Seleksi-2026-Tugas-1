# ETL Metadata Rekaman Konser Dead & Company dari Internet Archive

## Identitas

| Keterangan | Isi |
|---|---|
| Nama | **Agatha Tatianingseto** |
| NIM | **13524008** |
| Seleksi | Seleksi Tahap 2 Asisten Basis Data 2026 |
| Topik | Metadata rekaman konser Dead & Company |
| Sumber | Internet Archive |
| DBMS | MariaDB |


---

## 1. Deskripsi Proyek

Proyek ini mengimplementasikan proses **Extract, Transform, Load (ETL)** terhadap metadata rekaman konser *Dead & Company* pada koleksi Internet Archive:

`https://archive.org/details/DeadAndCompany`

Tahapan utama proyek:

1. **Extract**: mengambil metadata dari halaman koleksi Internet Archive dengan Playwright tanpa menggunakan API.
2. **Transform**: melakukan cleaning, parsing, normalisasi, deduplikasi, regenerasi ID, remapping foreign key, dan validasi.
3. **Load**: menyimpan data hasil preprocessing ke MariaDB berdasarkan ERD dan diagram relasional.

Data akhir merepresentasikan `collection`, `artist`, `location`, `venue`, `concert`, dan `recording`. Relation `document` menghubungkan suatu recording dengan concert yang didokumentasikannya.

---

## 2. Teknologi yang Digunakan

| Komponen | Teknologi |
|---|---|
| Bahasa | Python 3 |
| Scraping | Playwright |
| Konfigurasi | python-dotenv |
| Format data | JSON |
| DBMS | MariaDB |
| Connector | MariaDB Connector/Python |
| Scheduling bonus | cron pada Ubuntu |
| Version control | Git dan GitHub |

---

## 3. Struktur Repository

```text
.
├── Data Scraping/
│   ├── data/
│   │   ├── raw/
│   │   ├── processed/
│   │   └── reports/
│   ├── src/
│   │   ├── scraping/
│   │   └── preprocess/
│   └── requirements.txt
│
├── Data Storing/
│   ├── design/
│   ├── src/
│   │   ├── database/
│   │   ├── optimization/
│   │   └── sql/
│   ├── export/
│   ├── screenshots/
│   └── reports/
│
├── automation/
└── README.md
```

Folder `automation` digunakan apabila bonus automated scheduling dikumpulkan.

---

# DATA SCRAPING

## 4. Sumber dan Metode Scraping

Scraper menggunakan tepat satu URL:

```text
https://archive.org/details/DeadAndCompany
```

Scraping dilakukan dengan merender halaman koleksi menggunakan Playwright, melakukan *bounded infinite scroll*, lalu mengekstrak metadata item yang tampil. Program tidak menggunakan API dan tidak membuka setiap halaman detail item secara langsung.

Etika scraping yang diterapkan:

- memakai identitas *user agent* yang jelas;
- membatasi jumlah item dan jumlah scroll;
- memberi jeda antarinteraksi;
- tidak membuat data palsu;
- menyimpan laporan error, warning, dan parsing issue;
- hanya mengambil data yang tampil pada halaman sumber.

---

## 5. Cara Menjalankan Scraper

Jalankan dari folder `Data Scraping`.

### 5.1 Environment

```bash
cd "Data Scraping"

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install chromium
```

Pada Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5.2 Konfigurasi

```bash
cp src/scraping/.env.example src/scraping/.env
```

Contoh konfigurasi:

```env
ARCHIVE_USER_AGENT=LabBasdatArchiveCollectionScraper/1.0 (Nama Lengkap; email-aktif@domain.com)
COLLECTION_ARTIST_NAME=Dead & Company

PAGE_LOAD_TIMEOUT_SECONDS=90
SCROLL_PAUSE_SECONDS=1.5
MAX_STABLE_SCROLL_ROUNDS=4
```

File `.env` tidak dimasukkan ke Git.

### 5.3 Pengujian

```bash
python -m src.scraping.main   --max-items 20   --max-scrolls 10   --headed
```

### 5.4 Scraping final

```bash
python -m src.scraping.main   --max-items 100   --max-scrolls 40
```

Output raw:

```text
Data Scraping/data/raw/
```

Laporan scraping:

```text
Data Scraping/data/reports/scraping/
```

---

## 6. Cara Menjalankan Preprocessing

```bash
python -m src.preprocess.main
```

Mode strict:

```bash
python -m src.preprocess.main --strict
```

Preprocessing melakukan:

1. cleaning nilai teks;
2. parsing judul recording;
3. normalisasi venue dan lokasi;
4. penggabungan alias;
5. deduplikasi;
6. regenerasi ID;
7. remapping foreign key;
8. validasi primary key dan referential integrity.

Output processed:

```text
Data Scraping/data/processed/
```

Laporan preprocessing:

```text
Data Scraping/data/reports/
```

---

## 7. Struktur File JSON

### 7.1 Raw data

#### `raw_collection_items.json`

Berisi item hasil ekstraksi langsung dari tile yang tampil pada halaman koleksi. File ini menjadi input utama preprocessing.

Snapshot hasil parsing awal:

```text
collections.json
artists.json
locations.json
venues.json
concerts.json
recordings.json
```

### 7.2 Processed data

#### `collections.json`

| Field | Keterangan |
|---|---|
| `collection_id` | ID internal koleksi |
| `collection_identifier` | Identifier koleksi Internet Archive |
| `collection_name` | Nama koleksi |
| `source_url` | URL halaman koleksi |
| `scraped_at` | Timestamp ekstraksi; tidak dimuat ke RDBMS |

#### `artists.json`

| Field | Keterangan |
|---|---|
| `artist_id` | ID artis |
| `artist_name` | Nama artis |
| `source_collection_url` | URL sumber untuk audit |

#### `locations.json`

| Field | Keterangan |
|---|---|
| `location_id` | ID lokasi |
| `city` | Kota |
| `state_or_region` | Negara bagian atau wilayah |
| `country` | Negara |
| `source_collection_url` | URL sumber untuk audit |

Minimal satu dari `city`, `state_or_region`, atau `country` harus tersedia.

#### `venues.json`

| Field | Keterangan |
|---|---|
| `venue_id` | ID venue |
| `venue_name` | Nama venue |
| `location_id` | Referensi opsional ke lokasi |
| `source_collection_url` | URL sumber untuk audit |

`location_id` dapat bernilai `null` apabila sumber tidak menampilkan lokasi secara eksplisit.

#### `concerts.json`

| Field | Keterangan |
|---|---|
| `concert_id` | ID concert |
| `artist_id` | Foreign key menuju artist |
| `venue_id` | Foreign key menuju venue |
| `event_date` | Tanggal concert |
| `title_source` | Judul yang menjadi sumber parsing |
| `source_collection_url` | URL sumber untuk audit |

#### `recordings.json`

| Field | Keterangan |
|---|---|
| `recording_id` | ID recording |
| `archive_identifier` | Identifier item Internet Archive |
| `collection_id` | Foreign key menuju collection |
| `concert_id` | Referensi concert untuk membentuk `document` |
| `title` | Judul recording |
| `item_url` | URL item |
| `source_url` | URL halaman collection |
| `scraped_at` | Timestamp ekstraksi |

### 7.3 Jumlah data preprocessing terakhir

| Entitas | Jumlah |
|---|---:|
| Collection | 1 |
| Artist | 1 |
| Location | 5 |
| Venue | 38 |
| Concert | 63 |
| Recording | 76 |

Jumlah dapat berubah ketika halaman sumber diperbarui atau konfigurasi scraper diubah.

---

# DATA MODELING

## 8. ERD

![Entity Relationship Diagram](Data%20Storing/design/erd.png)

Entitas:

- `COLLECTION`
- `ARTIST`
- `LOCATION`
- `VENUE`
- `CONCERT`
- `RECORDING`

Relationship utama:

- `COLLECTION` **contains** `RECORDING`;
- `ARTIST` **performs** pada `CONCERT`;
- `CONCERT` **held at** `VENUE`;
- `VENUE` **located in** `LOCATION`;
- `RECORDING` **documents** performa concert.

ERD menggunakan aggregation untuk memperlakukan relationship antara artist dan concert sebagai suatu performa yang dapat didokumentasikan oleh recording.

---

## 9. Diagram Relasional

![Diagram Relasional](Data%20Storing/design/diagram-relational.png)

```text
ARTIST(
    artist_id PK,
    artist_name UNIQUE
)

LOCATION(
    location_id PK,
    city,
    state_or_region,
    country
)

VENUE(
    venue_id PK,
    location_id FK NULL,
    venue_name
)

CONCERT(
    concert_id PK,
    artist_id FK,
    venue_id FK,
    event_date,
    UNIQUE(artist_id, venue_id, event_date)
)

COLLECTION(
    collection_id PK,
    collection_identifier UNIQUE,
    collection_name,
    source_url UNIQUE
)

RECORDING(
    recording_id PK,
    collection_id FK,
    archive_identifier UNIQUE,
    title,
    item_url UNIQUE
)

DOCUMENT(
    recording_id PK/FK,
    concert_id FK
)
```

---

## 10. Translasi ERD ke Diagram Relasional

### Strong entity

Setiap strong entity diterjemahkan menjadi relation:

```text
ARTIST      → artist
LOCATION    → location
VENUE       → venue
CONCERT     → concert
COLLECTION  → collection
RECORDING   → recording
```

### `LOCATED_IN`

Satu location dapat mempunyai banyak venue. Primary key location dipindahkan ke tabel venue:

```text
venue.location_id FK → location.location_id
```

Foreign key nullable karena sebagian venue tidak mempunyai data lokasi eksplisit.

### `HELD_AT`

Satu venue dapat menjadi tempat banyak concert:

```text
concert.venue_id FK → venue.venue_id
```

### `PERFORMS`

Satu artist dapat mempunyai banyak concert dan setiap concert terkait dengan satu artist utama:

```text
concert.artist_id FK → artist.artist_id
```

Karena relationship 1:N dan total pada sisi concert, tidak dibuat tabel `performs` terpisah.

### `CONTAINS`

Satu collection dapat mempunyai banyak recording:

```text
recording.collection_id FK → collection.collection_id
```

### Aggregation dan `DOCUMENT`

Aggregation menghubungkan recording dengan performa artist pada concert. Karena performa sudah diwakili oleh `concert.artist_id`, performa dapat diidentifikasi dengan `concert_id`.

```text
DOCUMENT(
    recording_id PK/FK,
    concert_id FK
)
```

`recording_id` menjadi primary key karena satu recording hanya mendokumentasikan satu concert, sedangkan satu concert dapat mempunyai lebih dari satu recording.

---

# DATA STORING

## 11. Implementasi MariaDB

Database:

```text
concert_archive
```

Tabel:

```text
artist
location
venue
concert
collection
recording
document
```

Implementasi meliputi:

- primary key;
- foreign key;
- unique constraint;
- check constraint;
- `NOT NULL`;
- index;
- trigger;
- transaction;
- upsert;
- validasi processed JSON;
- pemeriksaan orphan foreign key.

View tambahan tidak digunakan agar implementasi tetap sesuai dengan tujuh relation final.

### Trigger

Trigger memastikan:

1. location mempunyai minimal satu komponen lokasi;
2. `collection.source_url` sesuai dengan `collection_identifier`;
3. `recording.item_url` sesuai dengan `archive_identifier`;
4. validasi berlaku pada `INSERT` dan `UPDATE`.

---

## 12. Menyiapkan MariaDB pada Ubuntu

```bash
sudo systemctl status mariadb
sudo mariadb
```

```sql
CREATE DATABASE IF NOT EXISTS concert_archive
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS
'concert_app'@'localhost'
IDENTIFIED BY '[PASSWORD LOKAL]';

GRANT ALL PRIVILEGES
ON concert_archive.*
TO 'concert_app'@'localhost';

FLUSH PRIVILEGES;
EXIT;
```

Jangan menuliskan password asli ke README final.

---

## 13. Menjalankan Data Storing

```bash
cd "Data Storing"

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r src/requirements.txt

cp src/.env.example .env
```

Contoh `.env`:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=concert_archive
DB_USER=concert_app
DB_PASSWORD=[PASSWORD LOKAL]

DB_ADMIN_USER=root
DB_ADMIN_PASSWORD=[PASSWORD ROOT JIKA DIGUNAKAN]
DB_USER_HOST=localhost

DATA_DIR=../Data Scraping/data/processed
```

Membuat schema, loading, dan verifikasi:

```bash
python -m src.database.main all   --reset   --skip-bootstrap
```

Per tahap:

```bash
python -m src.database.main schema --reset
python -m src.database.main load
python -m src.database.main verify
```

Scheduled update harus menggunakan `load` tanpa `--reset`.

### Hasil loading terakhir

| Tabel | Jumlah row |
|---|---:|
| `artist` | 1 |
| `location` | 5 |
| `venue` | 38 |
| `concert` | 63 |
| `collection` | 1 |
| `recording` | 76 |
| `document` | 76 |

---

## 14. Export Database

File export:

```text
Data Storing/export/concert_archive.sql
```

Command:

```bash
sudo mariadb-dump   --databases concert_archive   --single-transaction   --triggers   --default-character-set=utf8mb4   > export/concert_archive.sql
```

Pemeriksaan:

```bash
test -s export/concert_archive.sql   && echo "Export berhasil"   || echo "Export gagal"

grep -i "CREATE TABLE" export/concert_archive.sql
grep -i "INSERT INTO" export/concert_archive.sql
grep -i "TRIGGER" export/concert_archive.sql
```

---

# SCREENSHOT

## 15. Bukti Eksekusi

### Daftar tabel

![Daftar tabel](Data%20Storing/screenshot/01_tables.png)

### Jumlah row

![Jumlah row](Data%20Storing/screenshot/02_records_count.png)

### `SELECT FROM WHERE`

![Select recording](Data%20Storing/screenshot/03_recording.png)

### Join antar-relation

![Join recording dan concert](Data%20Storing/screenshot/04_concert.png)

### Constraints

![Constraints](Data%20Storing/screenshot/07_constraints.png)

### Triggers

![Triggers](Data%20Storing/screenshot/08_triggers.png)

> Sesuaikan nama file pada README dengan nama gambar sebenarnya.

---

# BONUS QUERY OPTIMIZATION

## 16. Query Optimization

File:

```text
Data Storing/src/optimization/
├── 01_date_filter.sql
├── 02_exist_optimization.sql
└── 03_covering_index.sql
```

### Optimasi 1 — Sargable date filter

Filter:

```text
YEAR(event_date) = 2023
```

diubah menjadi:

```text
event_date >= '2023-01-01'
AND event_date < '2024-01-01'
```

Perubahan tersebut memungkinkan index tanggal dipertimbangkan secara langsung.

### Optimasi 2 — `DISTINCT JOIN` menjadi `EXISTS`

Join terhadap `document` dapat menghasilkan baris concert berulang. `EXISTS` digunakan ketika kebutuhan query hanya memeriksa keberadaan minimal satu recording sehingga tidak perlu membentuk baris berulang dan menghapusnya dengan `DISTINCT`.

### Optimasi 3 — Composite covering index

```sql
CREATE INDEX idx_recording_collection_archive
ON recording (
    collection_id,
    archive_identifier,
    recording_id
);
```

Index mendukung:

1. filter `collection_id`;
2. pengurutan `archive_identifier`;
3. pengambilan `recording_id` dari struktur index yang sama.

Pembuktian menggunakan `ANALYZE FORMAT=JSON` dan perbandingan output sebelum–sesudah.

### Screenshot

![Date before](Data%20Storing/screenshot/optimization/01_before.png)

![Date after](Data%20Storing/screenshot/optimization/02_date_after.png)

![Exists before](Data%20Storing/screenshot/optimization/03_exist_before.png)
![Index before](Data%20Storing/screenshot/optimization/05_index_before.png)

![Index after](Data%20Storing/screenshot/optimization/06_index_after.png)
### Ringkasan hasil aktual

| Optimasi | Sebelum | Sesudah | Output |
|---|---|---|---|
| Date filter | `[ISI PLAN SEBELUM]` | `[ISI PLAN SESUDAH]` | Identik |
| `DISTINCT JOIN` → `EXISTS` | `[ISI PLAN SEBELUM]` | `[ISI PLAN SESUDAH]` | Identik |
| Composite index | `[ISI PLAN SEBELUM]` | `[ISI PLAN SESUDAH]` | Identik |

---

# PENGGUNAAN AI

## 18. Penggunaan AI

AI digunakan sebagai alat bantu, bukan sebagai pengganti analisis dan implementasi.

### Bagian yang dibantu AI

- brainstorming struktur scraper dan preprocessing;
- diskusi ERD dan translasi ke model relasional;
- review constraint, trigger, loader, dan query;
- troubleshooting error;
- saran query optimization;
- penyusunan dokumentasi.

### Bagian yang dikerjakan sendiri

- menentukan topik dan sumber;
- menjalankan serta menguji scraper;
- memeriksa data hasil scraping;
- menentukan desain akhir ERD dan diagram relasional;
- menjalankan MariaDB dan loading data;
- menguji constraints, trigger, dan query;
- mengambil screenshot;
- memeriksa export;
- memverifikasi dan menyesuaikan setiap saran sebelum digunakan.


---

#REFERENSI

## 19. Referensi

### Sumber data

- Internet Archive — Dead & Company Collection  
  `https://archive.org/details/DeadAndCompany`

### Library dan dokumentasi

- Playwright for Python — `https://playwright.dev/python/`
- MariaDB Server — `https://mariadb.com/docs/server/`
- MariaDB Connector/Python — `https://mariadb.com/docs/connectors/mariadb-connector-python/`
- python-dotenv — `https://pypi.org/project/python-dotenv/`
- Python — `https://docs.python.org/3/`

### Dokumen acuan

- *Spesifikasi Seleksi Lab Basdat — Stage 2*
- *Short Guidance to Data Scraping*
- *Database Design using E-R Model*
- *Reducing E-R Diagrams to Relational Schemas*

---
