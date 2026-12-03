# LAPORAN AKHIR PROYEK BIG DATA
## Analisis Pola Perjalanan Taksi Kuning NYC (Januari–Maret 2025) Menggunakan Apache Spark dan Streamlit

**Disusun Oleh:**
- **Nabila Nur Anisa** (`H1101241013`) — Project Coordinator & Data Architect
- **Ghina Audhiya Khairunisa** (`H1101241015`) — Data Engineer & Analyst
- **Tesa Firna Ananta** (`H1101241057`) — Visualization & QA Analyst

---

## BAB 1. PENDAHULUAN

### 1.1 Latar Belakang
Transportasi perkotaan di kota padat seperti New York City menghasilkan jutaan rekaman perjalanan setiap bulannya. Data perjalanan taksi kuning (*Yellow Cab*) yang dipublikasikan oleh New York City Taxi & Limousine Commission (TLC) menyimpan informasi berharga mengenai pola mobilitas masyarakat, jam sibuk, jarak tempuh, tarif, metode pembayaran, serta zona penjemputan dan tujuan terpadat.

Namun, ukuran data yang mencapai lebih dari **11 juta baris** hanya untuk periode 3 bulan membuat pembacaan dan analisis manual tidak efisien. Oleh karena itu, diperlukan pipeline pengolahan data berbasis Big Data menggunakan **Apache Spark (PySpark)** secara *batch processing* untuk membersihkan, mentransformasi, dan mengagregasi data mentah menjadi ringkasan terstruktur yang siap divisualisasikan pada dashboard interaktif.

### 1.2 Rumusan Masalah
> *"Bagaimana pola perjalanan taksi kuning NYC berubah berdasarkan waktu, jarak, tarif, metode pembayaran, dan zona pada periode Januari–Maret 2025?"*

Secara spesifik, proyek ini menjawab:
1. Bagaimana volume perjalanan per jam dan perbedaan pola antara hari kerja (*Weekday*) dengan akhir pekan (*Weekend*)?
2. Bagaimana distribusi jarak tempuh, durasi perjalanan, dan struktur tarif taksi?
3. Metode pembayaran apa yang paling dominan dan bagaimana perbedaan rata-rata biayanya?
4. Zona (*LocationID*) mana yang paling aktif sebagai lokasi penjemputan (*Pickup*) dan tujuan (*Drop-off*)?
5. Bagaimana perbandingan tren volume perjalanan dan tarif antar bulan (Januari, Februari, dan Maret 2025)?

### 1.3 Tujuan Proyek
1. Membangun *batch pipeline* pengolahan data berskala besar menggunakan PySpark.
2. Melakukan pembersihan data (*data cleaning*) dan rekayasa fitur (*feature engineering*) pada dataset TLC Yellow Taxi.
3. Menghasilkan data mart agregasi (`.csv`) dan dataset bersih terpartisi (`.parquet`).
4. Menyajikan ringkasan KPI, grafik interaktif, dan temuan (*insight*) dalam prototype dashboard lokal berbasis Streamlit.

### 1.4 Ruang Lingkup dan Batasan
- **Ruang Lingkup:** Dataset resmi NYC TLC Yellow Taxi Trip Records periode **Januari–Maret 2025**; fokus pada dimensi waktu, jarak, tarif, tipe pembayaran, dan zona; pemrosesan *batch* dengan PySpark; visualisasi hasil agregasi pada UI lokal.
- **Batasan:** Fokus pada *batch analytics* (bukan *real-time streaming* seperti Kafka); tidak mencakup pemodelan *machine learning* / prediksi permintaan; analisis dibatasi pada atribut resmi dalam dataset TLC; nama zona ditampilkan menggunakan kode `LocationID` TLC.

---

## BAB 2. DESKRIPSI DATASET & ARSITEKTUR SISTEM

### 2.1 Sumber dan Karakteristik Dataset
- **Sumber Resmi:** NYC Taxi & Limousine Commission (TLC) — *Yellow Taxi Trip Record Data* (`https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page`).
- **Format File:** Apache Parquet (`yellow_tripdata_2025-01.parquet`, `yellow_tripdata_2025-02.parquet`, `yellow_tripdata_2025-03.parquet`).
- **Jumlah Kolom:** 20 kolom per file dengan skema konsisten.
- **Volume Data Mentah (Sebelum Cleaning):** **11.198.026 baris** (Januari: 3.475.226; Februari: 3.577.543; Maret: 4.145.257).
- **Atribut Utama yang Digunakan:**
  - `tpep_pickup_datetime`, `tpep_dropoff_datetime` (waktu naik dan turun)
  - `trip_distance` (jarak tempuh dalam mil)
  - `PULocationID`, `DOLocationID` (ID zona penjemputan dan tujuan)
  - `fare_amount`, `total_amount` (tarif dasar dan total biaya perjalanan)
  - `payment_type` (kode metode pembayaran)
  - `passenger_count`, `RatecodeID`, `store_and_fwd_flag`, `congestion_surcharge`, `Airport_fee` (atribut pelengkap)

### 2.2 Arsitektur Batch Pipeline
Alur sistem dibagi menjadi empat tahap utama:
1. **Ingestion:** Pengumpulan file Parquet bulanan TLC ke `data/raw/`.
2. **Processing (`etl_spark.py`):** Pembacaan, validasi skema, pembersihan data, *feature engineering*, dan agregasi menggunakan PySpark.
3. **Storage (`output_agregasi/`):** Penyimpanan dataset bersih terpartisi per bulan (`cleaned_trips/`) dan 7 file CSV agregasi ringan (`kpi.csv`, `trip_by_hour.csv`, `weekday_vs_weekend.csv`, `distance_dist.csv`, `top_pu_zones.csv`, `top_do_zones.csv`, `payment_dist.csv`).
4. **Consumption (`app.py`):** Dashboard lokal menggunakan **Streamlit + Plotly** yang membaca file CSV agregasi secara efisien tanpa membebani RAM laptop saat visualisasi.

*(Catatan penyesuaian dari Charter: pada tahap prototype lokal, visualisasi yang semula direncanakan menggunakan Power BI/Matplotlib diimplementasikan menggunakan Streamlit dan Plotly agar lebih interaktif dan ringan dijalankan secara lokal.)*

---

## BAB 3. METODOLOGI PENGOLAHAN DATA (`etl_spark.py`)

### 3.1 Data Cleaning & Normalisasi Tipe Data
1. Konversi kolom timestamp (`to_timestamp`) serta normalisasi tipe numerik (`double` dan `int`).
2. Penanganan *missing value*:
   - `passenger_count` kosong diisi nilai median per file bulan (atau `1.0` jika tidak tersedia).
   - `RatecodeID` kosong diberi label `-1.0`; `store_and_fwd_flag` diberi `"Unknown"`.
   - `congestion_surcharge` dan `Airport_fee` kosong diisi `0.0`.
3. Penyaringan baris tidak valid:
   - Tanggal pickup wajib berada pada tahun dan bulan yang sesuai dengan file masing-masing (`2025-01`, `2025-02`, `2025-03`) untuk menghilangkan anomali lintas bulan/tahun.
   - `fare_amount > 0`, `total_amount > 0`, dan `trip_distance > 0`.
   - Durasi perjalanan wajar: `0 < trip_duration_min <= 180` menit.
4. **Hasil Cleaning:** Dari **11.198.026** baris mentah, diperoleh **10.381.720 baris bersih** (~92,7% data valid dipertahankan).

### 3.2 Feature Engineering
Fitur turunan yang dibentuk pada PySpark:
- `pickup_hour`: jam penjemputan (0–23).
- `pickup_day` & `is_weekend`: nama hari dan pengelompokan `Weekend` (Sabtu–Minggu) vs `Weekday` (Senin–Jumat).
- `trip_duration_min`: selisih waktu dropoff dan pickup dalam menit.
- `distance_category`: pengelompokan jarak (`0-2 mil`, `2-4 mil`, `4-6 mil`, `6-8 mil`, `8-10 mil`, `>10 mil`).
- `payment_label`: pemetaan kode pembayaran (`1: Credit Card`, `2: Cash`, `3: No Charge`, `4: Dispute`, `5: Unknown`, `6: Voided Trip`, lainnya: `Other`).
- `month_label`: label periode (`2025-01`, `2025-02`, `2025-03`).

### 3.3 Agregasi Data Mart
PySpark menghitung agregasi terukur per bulan dan gabungan (`Semua Bulan`) meliputi KPI utama, volume per jam, perbandingan Weekday vs Weekend, distribusi jarak, Top 10 zona pickup & drop-off, serta distribusi metode pembayaran.

---

## BAB 4. HASIL ANALISIS DAN PEMBAHASAN

### 4.1 Ringkasan KPI & Tren Antar Bulan (Januari–Maret 2025)

| Periode | Total Trip Valid | Rata-rata Jarak (mil) | Rata-rata Durasi (menit) | Tarif Dasar Rata-rata | Total Bayar Rata-rata |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Januari 2025** | 3.251.142 | 5,51 | 14,7 | $18,22 | $27,08 |
| **Februari 2025** | 3.305.008 | 5,84 | 15,1 | $18,07 | $26,64 |
| **Maret 2025** | 3.825.570 | 6,10 | 15,7 | $19,18 | $27,94 |
| **Semua Bulan (Jan–Mar)** | **10.381.720** | **5,83** | **15,2** | **$18,52** | **$27,26** |

**Pembahasan:** Volume perjalanan meningkat konsisten dari Januari ke Maret (+17,7% dari Januari ke Maret), disertai kenaikan rata-rata jarak tempuh dan tarif pada bulan Maret.

> *[Sisipkan Screenshot Dashboard Utama (`app.py`) — Mode Semua Bulan]*

### 4.2 Pola Waktu & Aktivitas Harian
- **Pola Per Jam:** Permintaan terendah terjadi pada dini hari pukul **04.00** (69.042 trip gabungan) dan meningkat tajam mulai pagi hingga mencapai puncaknya pada sore hari pukul **18.00** (738.691 trip gabungan, sekitar **10,7×** lebih padat dibanding pukul 04.00).
- **Weekday vs Weekend:**
  - **Weekday:** 7.277.687 trip (**70,1%**), rata-rata jarak 5,66 mil, tarif dasar rata-rata $18,58.
  - **Weekend:** 3.104.033 trip (**29,9%**), rata-rata jarak 6,24 mil, tarif dasar rata-rata $18,38.
  - *Insight:* Aktivitas didominasi hari kerja karena mobilitas komuter/perkantoran, namun perjalanan akhir pekan cenderung sedikit lebih jauh rata-rata jaraknya.

> *[Sisipkan Screenshot Grafik Pola Jam & Weekday vs Weekend]*

### 4.3 Distribusi Jarak & Metode Pembayaran
- **Distribusi Jarak:**
  - `0–2 mil`: **5.866.396 trip (56,5%)**
  - `2–4 mil`: **2.435.888 trip (23,5%)**
  - `4–6 mil`: 701.115 trip (6,8%)
  - `6–8 mil`: 350.716 trip (3,4%)
  - `8–10 mil`: 316.418 trip (3,0%)
  - `>10 mil`: 711.187 trip (6,9%)
  - *Insight:* Sekitar **80,0%** perjalanan taksi kuning merupakan perjalanan jarak pendek hingga menengah (`0–4 mil`).
- **Metode Pembayaran:**
  - **Credit Card:** 7.397.990 trip (**71,3%**), rata-rata total bayar **$28,33**
  - **Other:** 1.767.838 trip (**17,0%**), rata-rata total bayar **$24,35**
  - **Cash:** 1.062.662 trip (**10,2%**), rata-rata total bayar **$23,77**
  - **Dispute:** 115.354 trip (1,1%), rata-rata total bayar $35,25
  - **No Charge:** 37.876 trip (0,4%), rata-rata total bayar $27,41
  - *Insight:* Pembayaran non-tunai (`Credit Card`) mendominasi transaksi dan memiliki total bayar lebih tinggi dibanding `Cash` karena adanya komponen tip elektronik yang tercatat di sistem.

> *[Sisipkan Screenshot Grafik Distribusi Jarak & Metode Pembayaran]*

### 4.4 Zona Penjemputan & Tujuan Terpadat (Top 10 TLC LocationID)
- **Top 5 Pickup (Gabungan Jan–Mar):** Zona `#161` (485.413 trip), `#237` (471.340), `#236` (435.093), `#132` (397.876), dan `#230` (352.451).
- **Top 5 Drop-off (Gabungan Jan–Mar):** Zona `#236` (456.486 trip), `#237` (426.685), `#161` (375.582), `#230` (308.674), dan `#170` (299.438).
- *Insight:* Zona `#161`, `#237`, dan `#236` secara konsisten menempati tiga besar baik untuk penjemputan maupun tujuan di ketiga bulan.

> *[Sisipkan Screenshot Top 10 Pickup & Drop-off Zones]*

---

## BAB 5. KESIMPULAN DAN SARAN

### 5.1 Kesimpulan
1. Pipeline *batch* berbasis PySpark berhasil memproses **11.198.026** rekaman mentah Yellow Taxi periode Januari–Maret 2025 menjadi **10.381.720** perjalanan bersih beserta 7 tabel agregasi ringan untuk dashboard Streamlit lokal.
2. Aktivitas perjalanan memuncak pada pukul **18.00**, didominasi hari kerja (**70,1%**), perjalanan jarak pendek **0–2 mil** (**56,5%**), serta pembayaran **Credit Card** (**71,3%**).
3. Volume perjalanan tumbuh dari Januari (3,25 juta) ke Maret (3,83 juta), dengan konsentrasi tinggi di zona `#161`, `#237`, `#236`, `#132`, dan `#230`.

### 5.2 Saran Pengembangan
1. Menggabungkan *Taxi Zone Lookup Table* resmi TLC agar kode `LocationID` menampilkan nama distrik/borough secara langsung.
2. Menambahkan analisis musiman ke kuartal berikutnya atau menambahkan metrik median tarif/durasi pada tabel perbandingan.
