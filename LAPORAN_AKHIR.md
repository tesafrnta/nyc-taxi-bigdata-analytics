# LAPORAN AKHIR PROYEK BIG DATA

# ANALISIS POLA PERJALANAN TAKSI KUNING NYC
### Eksplorasi Waktu, Jarak, Tarif, Pembayaran, dan Zona Perjalanan Periode Januari–Maret 2025 Menggunakan Apache Spark

---

**Disusun Oleh:**

| No | Nama Lengkap | NIM | Peran dalam Proyek |
| :---: | :--- | :--- | :--- |
| 1 | **Nabila Nur Anisa** | `H1101241013` | Project Coordinator & Data Architect |
| 2 | **Ghina Audhiya Khairunisa** | `H1101241015` | Data Engineer & Analyst |
| 3 | **Tesa Firna Ananta** | `H1101241057` | Visualization & QA Analyst |

**Program Studi / Mata Kuliah:** Sistem Informasi / Big Data Analytics *(sesuaikan dengan nama mata kuliah & dosen pengampu)*  
**Tahun:** 2025/2026

---

## RINGKASAN EKSEKUTIF

Proyek ini menganalisis pola mobilitas perjalanan taksi kuning (*Yellow Cab*) di New York City menggunakan dataset resmi **NYC Taxi & Limousine Commission (TLC) Yellow Taxi Trip Records** untuk periode **Januari hingga Maret 2025**. Total data mentah yang diproses berjumlah **11.198.026 baris** (terdiri dari 3 file Parquet bulanan dengan 20 kolom). Karena volume data yang besar tidak efisien jika diolah secara manual, proyek ini menerapkan arsitektur *batch processing* berbasis **Apache Spark (PySpark)** untuk melakukan pembersihan data (*data cleaning*), rekayasa fitur (*feature engineering*), dan agregasi terstruktur, kemudian menyajikan hasilnya pada dashboard prototype lokal berbasis **Streamlit** dan **Plotly**.

Setelah melalui proses pembersihan data, diperoleh **10.381.720 baris perjalanan valid** (92,71% dari data mentah). Hasil analisis menunjukkan bahwa:
1. Volume perjalanan meningkat konsisten setiap bulan, dari **3.251.142** trip (Januari), menjadi **3.305.008** trip (Februari), hingga **3.825.570** trip (Maret), dengan rata-rata jarak **5,83 mil**, rata-rata durasi **15,2 menit**, tarif dasar rata-rata **$18,52**, dan rata-rata total biaya **$27,26**.
2. Aktivitas perjalanan memuncak pada pukul **18.00** (**738.691** trip) dan paling sepi pada pukul **04.00** (**69.042** trip), atau sekitar **10,7 kali** lebih padat pada jam sibuk sore.
3. Sebanyak **70,1%** perjalanan terjadi pada hari kerja (*Weekday*) dibandingkan **29,9%** pada akhir pekan (*Weekend*).
4. Mayoritas perjalanan merupakan jarak pendek **0–2 mil** (**56,5%**), dan gabungan rentang **0–4 mil** mencakup **80,0%** dari seluruh perjalanan.
5. Pembayaran non-tunai **Credit Card** mendominasi sebesar **71,3%** dengan rata-rata total biaya lebih tinggi (**$28,33**) dibandingkan tunai **Cash** (**$23,77**).
6. Zona dengan aktivitas tertinggi secara konsisten pada ketiga bulan berada pada `LocationID` **#161**, **#237**, dan **#236** baik untuk penjemputan (*Pickup*) maupun pengantaran (*Drop-off*).

---

## BAB 1. PENDAHULUAN

### 1.1 Latar Belakang
Transportasi perkotaan di kota metropolitan seperti New York City menghasilkan jutaan rekaman transaksi perjalanan setiap bulan. Data perjalanan taksi kuning (*Yellow Cab*) yang dipublikasikan secara terbuka oleh **New York City Taxi & Limousine Commission (TLC)** menyimpan pola mobilitas masyarakat perkotaan yang sangat kaya, mulai dari variasi permintaan per jam, perbedaan aktivitas hari kerja dan akhir pekan, distribusi jarak tempuh, struktur tarif, metode pembayaran, hingga titik-titik zona penjemputan dan tujuan terpadat.

Namun, skala data yang mencapai jutaan baris per bulan—sekitar **11,2 juta record** hanya dalam kurun waktu tiga bulan—menimbulkan permasalahan utama (*core problem*): data mentah berukuran besar sulit dibaca, diverifikasi, dan dianalisis secara langsung menggunakan perangkat spreadsheet atau pengolahan konvensional. Oleh karena itu, diperlukan pendekatan pemrosesan data berskala besar berbasis **Apache Spark (PySpark)** secara *batch* agar jutaan record mentah tersebut dapat dibersihkan, ditransformasi, dan diringkas menjadi data mart agregat yang ringan serta mudah dipahami melalui dashboard visualisasi.

### 1.2 Permasalahan Bisnis dan Domain (*Business & Domain Problem*)
Merujuk pada *Project Charter*, permasalahan proyek dirumuskan dalam tiga aspek:
1. **Domain (Transportasi Perkotaan):** Data perjalanan taksi menyimpan pola mobilitas yang dapat dianalisis untuk memahami aktivitas perjalanan masyarakat kota.
2. **Core Problem (Data Besar Sulit Dibaca Langsung):** Tanpa pengolahan terstruktur, volume *record* yang sangat besar membuat pencarian pola waktu, jarak, tarif, dan zona menjadi lambat dan tidak efisien.
3. **Business Impact (Insight untuk Keputusan Berbasis Data):** Hasil analisis agregat membantu memahami periode ramai (*peak hours*), karakteristik trip, preferensi pembayaran, serta distribusi zona perjalanan sebagai dasar pengambilan keputusan operasional dan perencanaan mobilitas.

### 1.3 Pertanyaan Riset (*Project Idea*)
Pertanyaan utama yang dijawab dalam proyek ini adalah:
> **"Bagaimana pola perjalanan taksi berubah berdasarkan waktu, jarak, tarif, dan zona?"**

Pertanyaan tersebut diturunkan ke dalam lima target analisis spesifik:
1. Volume perjalanan per jam dan perbedaan pola *Weekday* vs *Weekend*.
2. Rata-rata jarak dan durasi perjalanan.
3. Struktur tarif (tarif dasar vs total bayar) dan distribusi tipe pembayaran.
4. Zona *pickup* dan *drop-off* yang paling aktif.
5. Perbandingan tren volume dan karakteristik perjalanan antar bulan (Januari, Februari, dan Maret 2025).

### 1.4 Tujuan Proyek
Tujuan utama proyek ini adalah menghasilkan *insight* pola perjalanan berbasis pengolahan Big Data dengan memanfaatkan **Apache Spark** untuk memproses data trip secara *batch* dan melakukan agregasi yang terukur, dengan keluaran akhir berupa **ringkasan KPI, grafik interaktif, dan dokumentasi insight**.

### 1.5 Ruang Lingkup dan Batasan (*Scope & Limitation*)

| Aspek | Dalam Ruang Lingkup (*In Scope*) | Batasan (*Limitation*) |
| :--- | :--- | :--- |
| **Dataset** | Yellow Taxi Trip Records resmi NYC TLC | Dibatasi pada atribut perjalanan yang tersedia di file TLC |
| **Periode** | 3 bulan: Januari–Maret 2025 | Tidak mencakup perbandingan lintas tahun |
| **Dimensi Analisis** | Waktu, jarak, tarif, pembayaran, dan zona (`LocationID`) | Zona ditampilkan dengan kode `LocationID` TLC (belum di-*join* dengan tabel nama distrik) |
| **Metode Proses** | *Batch processing* menggunakan PySpark | Tidak mencakup *real-time streaming* (Kafka) maupun prediksi *machine learning* |
| **Penyajian** | Agregasi data mart & dashboard prototype lokal | Fokus pada dashboard analitik, bukan aplikasi operasional transaksi |

### 1.6 Manfaat Proyek (*Benefits & Impact*)
1. **Pemahaman Pola:** Meringkas jutaan record perjalanan menjadi pola waktu, jarak, tarif, pembayaran, dan zona yang mudah dibaca.
2. **Efisiensi Analisis:** Memanfaatkan Apache Spark untuk mengolah data berskala jutaan baris secara terstruktur.
3. **Data-Driven Insight:** Memberikan dasar kuantitatif dalam memahami dinamika mobilitas perkotaan awal tahun 2025.
4. **Pembelajaran Teknis:** Melatih tim mengimplementasikan *end-to-end Big Data pipeline* mulai dari akuisisi data Parquet, transformasi PySpark, hingga visualisasi dashboard interaktif.

---

## BAB 2. DESKRIPSI DATASET & KUALITAS DATA

### 2.1 Sumber Data Primer
Proyek ini menggunakan dataset publik resmi **NYC Taxi & Limousine Commission (TLC) — Yellow Taxi Trip Record Data** yang tersedia pada portal `https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page` dalam format **Apache Parquet**. Alasan pemilihan dataset ini adalah:
1. **Sumber Resmi & Kredibel:** Dipublikasikan langsung oleh otoritas transportasi resmi New York City, bukan data pihak ketiga.
2. **Skala Relevan dengan Big Data:** Total volume **11.198.026 baris** untuk periode Januari–Maret 2025 cukup besar untuk mendemonstrasikan kebutuhan pemrosesan terdistribusi dengan Spark.
3. **Struktur Kolom Lengkap:** Mencakup dimensi waktu, jarak, tarif, jumlah penumpang, tipe pembayaran, dan zona yang selaras dengan pertanyaan riset.
4. **Granularitas Temporal Bulanan:** Data tersedia per bulan sehingga memungkinkan perbandingan tren musiman awal tahun antara Januari, Februari, dan Maret 2025.

### 2.2 Struktur Skema (*Schema*) dan *Data Dictionary*
Setiap file bulanan (`yellow_tripdata_2025-01.parquet`, `yellow_tripdata_2025-02.parquet`, dan `yellow_tripdata_2025-03.parquet`) memiliki **20 kolom** dengan struktur yang identik di ketiga periode: 2 kolom bertipe *datetime*, 13 kolom numerik desimal (`float64`) untuk jarak dan komponen biaya, 3 kolom integer untuk ID vendor dan zona, serta kolom kategori pembayaran dan flag.

Atribut utama yang digunakan dalam pengolahan adalah:

| Nama Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `tpep_pickup_datetime` | Datetime | Waktu dan tanggal penumpang naik taksi |
| `tpep_dropoff_datetime` | Datetime | Waktu dan tanggal penumpang turun dari taksi |
| `trip_distance` | Float | Jarak perjalanan yang tercatat oleh argometer (satuan mil) |
| `PULocationID` | Integer | Kode zona lokasi penjemputan (*Pickup*) sesuai peta zona TLC |
| `DOLocationID` | Integer | Kode zona lokasi tujuan (*Drop-off*) sesuai peta zona TLC |
| `fare_amount` | Float | Tarif dasar perjalanan berdasarkan waktu dan jarak (USD) |
| `total_amount` | Float | Total biaya yang dibebankan ke penumpang termasuk tip, tol, pajak, dan biaya tambahan (USD) |
| `payment_type` | Integer | Kode metode pembayaran (1=Credit Card, 2=Cash, 3=No Charge, 4=Dispute, 5=Unknown, 6=Voided) |
| `passenger_count` | Float | Jumlah penumpang yang tercatat oleh pengemudi |
| `RatecodeID`, `store_and_fwd_flag`, `congestion_surcharge`, `Airport_fee` | Campuran | Atribut tarif tambahan dan status perekaman perangkat |

### 2.3 Verifikasi Kualitas Data Awal
Berdasarkan audit kualitas data pada tahap *Data Discovery* (sesuai ringkasan snapshot pada Charter):

| Periode | Total Baris Mentah | Duplikat | Kolom Ada *Missing* | Persentase *Missing Value* | Baris *Invalid* (`fare<0` / `dist≤0`) |
| :---: | ---: | :---: | :---: | :---: | :---: |
| **2025-01** | 3.475.226 | 0 | 5 / 20 | 3,9% | 6,8% |
| **2025-02** | 3.577.543 | 0 | 5 / 20 | 5,6% | 7,9% |
| **2025-03** | 4.145.257 | 0 | 5 / 20 | 5,5% | 7,5% |
| **Total** | **11.198.026** | **0** | **5 / 20** | **3,9% – 5,6%** | **6,8% – 7,9%** |

Temuan kunci dari verifikasi awal:
- **Duplikasi:** 0% pada ketiga file (tidak ditemukan baris duplikat).
- **Missing Value:** Terdeteksi pada 5 dari 20 kolom (`passenger_count`, `RatecodeID`, `store_and_fwd_flag`, `congestion_surcharge`, `Airport_fee`) dengan proporsi 3,9%–5,6% dari sel data.
- **Record Tidak Valid:** Sebanyak 6,8%–7,9% baris per bulan memiliki nilai tarif negatif atau jarak $\le 0$, sehingga wajib disaring pada tahap *Data Cleaning*.
- **Konsistensi Tanggal:** 99,99% baris memiliki tanggal *pickup* sesuai periode bulan file (anomali $<0,01\%$ berasal dari perjalanan lintas pergantian bulan atau kesalahan pencatatan jam perangkat).

---

## BAB 3. ARSITEKTUR SISTEM & METODOLOGI PENGOLAHAN

### 3.1 Alur Kerja Big Data (*Big Data Workflow*)
Proyek ini menerapkan alur *batch pipeline* sederhana empat tahap:

```text
[1. INGESTION]                 [2. STORAGE]                 [3. PROCESSING]                 [4. CONSUMPTION]
NYC TLC Parquet   ────────▶   Data Lake Raw    ────────▶    Apache Spark     ────────▶     Dashboard Lokal
(Jan-Mar 2025)                (data/raw/*.parquet)          (etl_spark.py)                 (app.py / Streamlit)
                                    │                             │                               ▲
                                    │                             ▼                               │
                                    └────────────────────▶  Data Mart Output  ────────────────────┘
                                                            (output_agregasi/*.csv + cleaned_trips/)
```

**Prinsip Arsitektur:** Pemrosesan data berskala jutaan baris dilakukan satu kali secara terstruktur oleh Apache Spark untuk menghasilkan tabel agregasi berukuran kecil (berbentuk CSV beberapa ratus *byte* per file) serta dataset bersih berformat Parquet (`cleaned_trips/`). Dengan pemisahan ini, dashboard UI lokal hanya membaca file CSV hasil agregasi sehingga berjalan sangat cepat dan ringan di perangkat dengan memori terbatas.

### 3.2 Teknologi dan Lingkungan Eksekusi
1. **Apache Spark / PySpark (`pyspark==3.5.3`):** Mesin pemrosesan *batch* utama (`etl_spark.py`). Untuk mengatasi keterbatasan RAM dan ruang penyimpanan pada laptop lokal, skrip ETL PySpark dijalankan di **Google Colab** (12 GB RAM), kemudian hasil data mart CSV diunduh ke direktori lokal `output_agregasi/`.
2. **Python 3.11:** Bahasa pemrograman utama untuk skrip ETL dan antarmuka dashboard (`requirements-ui.txt` pada lingkungan `.venv` lokal).
3. **Apache Parquet:** Format penyimpanan kolumnar yang efisien untuk file mentah maupun output hasil transformasi (`cleaned_trips/` terpartisi berdasarkan `month_label`).
4. **Streamlit (`>=1.36,<2.0`) & Plotly (`>=5.20`) + Pandas:** Digunakan untuk membangun prototype dashboard lokal interaktif (`app.py`). Pemilihan Streamlit + Plotly merupakan pengembangan praktis dari rencana awal (*Power BI / Matplotlib*) pada Charter agar seluruh filter periode, sorot rentang jam, dan tabel ringkas dapat dijalankan langsung melalui browser lokal.

### 3.3 Tahapan Pengolahan pada `etl_spark.py`

#### A. Data Cleaning & Normalisasi
1. **Validasi Skema:** Memastikan seluruh kolom wajib (`tpep_pickup_datetime`, `tpep_dropoff_datetime`, `trip_distance`, `PULocationID`, `DOLocationID`, `fare_amount`, `total_amount`, `payment_type`) tersedia pada setiap file.
2. **Normalisasi Tipe Data:** Mengubah waktu menjadi `timestamp`, nilai jarak dan biaya menjadi `double`, serta kode lokasi dan pembayaran menjadi `int`.
3. **Imputasi & Penanganan Null:**
   - `passenger_count` yang kosong diisi menggunakan nilai **median** per file bulan (melalui `approxQuantile`), atau `1.0` apabila seluruh nilai kosong.
   - `RatecodeID` kosong diisi `-1.0`; `store_and_fwd_flag` kosong diisi `"Unknown"`; sedangkan `congestion_surcharge` dan `Airport_fee` kosong diisi `0.0`.
4. **Filtering Record Tidak Wajar:**
   - Timestamp *pickup* dan *dropoff* tidak boleh null.
   - Tanggal *pickup* wajib sesuai tahun (`2025`) dan bulan (`1`, `2`, atau `3`) dari masing-masing file.
   - Nilai `fare_amount > 0`, `total_amount > 0`, dan `trip_distance > 0`.
   - Durasi perjalanan (`trip_duration_min`) dibatasi pada rentang wajar **$> 0$ dan $\le 180$ menit** (maksimal 3 jam) untuk mengeluarkan anomali durasi negatif maupun perjalanan berhari-hari akibat kesalahan argometer.

#### B. Feature Engineering
Fitur turunan yang ditambahkan pada DataFrame Spark:
- `pickup_hour`: Jam penjemputan (`0`–`23`).
- `pickup_day`: Nama hari dalam bahasa Indonesia (`Senin`–`Minggu`).
- `is_weekend`: Pengelompokan `"Weekend"` (Minggu=1, Sabtu=7 pada `dayofweek` Spark) dan `"Weekday"` (Senin–Jumat).
- `trip_duration_min`: Selisih timestamp dropoff dan pickup dalam menit.
- `distance_category`: Klasifikasi jarak menjadi 6 kategori (`0-2 mil`, `2-4 mil`, `4-6 mil`, `6-8 mil`, `8-10 mil`, `>10 mil`).
- `payment_label`: Pemetaan kode numerik menjadi label deskriptif (`Credit Card`, `Cash`, `No Charge`, `Dispute`, `Unknown`, `Voided Trip`, `Other`).
- `month_label`: Label bulan (`2025-01`, `2025-02`, `2025-03`).

#### C. Agregasi dan Output Data Mart
Skrip `etl_spark.py` menghasilkan 7 file CSV ringkas dan 1 direktori Parquet terpartisi di `output_agregasi/`:
1. `kpi.csv`: Ringkasan metrik global (`Semua Bulan`) dan per bulan (`total_trip`, `avg_distance_miles`, `avg_duration_min`, `avg_fare`, `avg_total_amount`).
2. `trip_by_hour.csv`: Volume trip per jam untuk setiap bulan.
3. `weekday_vs_weekend.csv`: Volume trip, rata-rata jarak, dan rata-rata tarif dasar untuk Weekday vs Weekend per bulan.
4. `distance_dist.csv`: Distribusi jumlah trip pada 6 kategori jarak per bulan.
5. `top_pu_zones.csv` & `top_do_zones.csv`: Top 10 zona *Pickup* dan *Drop-off* per bulan serta Top 10 global (`Semua Bulan`).
6. `payment_dist.csv`: Jumlah trip, rata-rata tarif dasar, dan rata-rata total bayar berdasarkan metode pembayaran per bulan.
7. `cleaned_trips/`: Dataset bersih hasil transformasi dalam format Parquet terpartisi per `month_label`.

### 3.4 Hasil Perbandingan Data Sebelum dan Sesudah Cleaning

| Periode | Baris Mentah | Baris Bersih (Valid) | Baris Dibuang | Persentase Dibuang | Persentase Dipertahankan |
| :---: | ---: | ---: | ---: | ---: | ---: |
| **Januari 2025** | 3.475.226 | 3.251.142 | 224.084 | 6,45% | 93,55% |
| **Februari 2025** | 3.577.543 | 3.305.008 | 272.535 | 7,62% | 92,38% |
| **Maret 2025** | 4.145.257 | 3.825.570 | 319.687 | 7,71% | 92,29% |
| **Total (3 Bulan)** | **11.198.026** | **10.381.720** | **816.306** | **7,29%** | **92,71%** |

### 3.5 Pembagian Tugas Tim dan Jadwal Pelaksanaan

#### Pembagian Peran & Tugas Aktual (3 Anggota)
1. **Nabila Nur Anisa (`H1101241013`) — *Project Coordinator & Data Architect***
   - Merancang arsitektur *batch pipeline* (`data/raw/` $\rightarrow$ PySpark $\rightarrow$ `output_agregasi/` $\rightarrow$ Dashboard).
   - Melakukan akuisisi dan verifikasi skema 3 file Parquet NYC TLC (Januari–Maret 2025) beserta pengawasan kualitas data awal.
   - Mengoordinasikan integrasi antar komponen serta menyusun bagian Pendahuluan, Arsitektur Sistem, dan Kesimpulan laporan akhir.
2. **Ghina Audhiya Khairunisa (`H1101241015`) — *Data Engineer & Analyst***
   - Mengembangkan dan menjalankan skrip ETL PySpark (`etl_spark.py`) meliputi *data cleaning*, imputasi *missing value*, *feature engineering*, dan agregasi multi-bulan (Januari–Maret 2025) melalui Google Colab.
   - Menghasilkan 7 tabel data mart CSV serta dataset Parquet terpartisi (`cleaned_trips/`).
   - Menyusun dokumentasi metodologi pengolahan data dan tabel evaluasi sebelum vs sesudah *cleaning*.
3. **Tesa Firna Ananta (`H1101241057`) — *Visualization & QA Analyst***
   - Merancang dan mengimplementasikan prototype dashboard lokal interaktif menggunakan Streamlit + Plotly (`app.py`) yang mendukung filter multi-bulan (`Semua Bulan`, `Januari`, `Februari`, `Maret 2025`).
   - Melakukan validasi konsistensi angka KPI, grafik, rata-rata tertimbang gabungan 3 bulan, serta menyusun dokumentasi *insight* hasil analisis.

#### Lini Masa Pelaksanaan (*Timeline* 7 Fase)
1. **Fase 1–2 (*Data Discovery & Architecture*):** Eksplorasi dataset NYC TLC, audit kualitas data, penetapan ruang lingkup dan arsitektur pipeline.
2. **Fase 3–4 (*Pipeline & Ingestion*):** Akuisisi file Parquet Januari–Maret 2025 dan penyiapan skrip ingestion/validasi skema.
3. **Fase 5–6 (*Transformation & Analysis*):** Implementasi *cleaning*, *feature engineering*, dan agregasi PySpark hingga menghasilkan data mart tervalidasi.
4. **Fase 7 (*Dashboard, Review & Handover*):** Pembangunan dan pengujian prototype dashboard Streamlit (`app.py`), validasi akhir, dan penyusunan laporan akhir.

---

## BAB 4. HASIL ANALISIS, IMPLEMENTASI DASHBOARD, DAN PEMBAHASAN

### 4.1 Ringkasan KPI & Tren Antar Bulan (Januari–Maret 2025)
Hasil agregasi `kpi.csv` untuk ketiga periode dan gabungannya disajikan pada tabel berikut:

| Periode | Total Trip Valid | Rata-rata Jarak (mil) | Rata-rata Durasi (menit) | Tarif Dasar Rata-rata | Total Bayar Rata-rata |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Januari 2025** | 3.251.142 | 5,51 | 14,7 | $18,22 | $27,08 |
| **Februari 2025** | 3.305.008 | 5,84 | 15,1 | $18,07 | $26,64 |
| **Maret 2025** | 3.825.570 | 6,10 | 15,7 | $19,18 | $27,94 |
| **Semua Bulan (Jan–Mar 2025)** | **10.381.720** | **5,83** | **15,2** | **$18,52** | **$27,26** |

**Pembahasan Tren Bulanan:**
- Volume perjalanan mengalami pertumbuhan berkelanjutan dari **3.251.142** trip pada Januari, naik **+1,66%** pada Februari (**3.305.008** trip meskipun jumlah hari Februari lebih sedikit), lalu melonjak tajam pada Maret menjadi **3.825.570** trip (**+17,67%** dibandingkan Januari).
- Sejalan dengan kenaikan volume di bulan Maret, rata-rata jarak tempuh meningkat dari **5,51 mil** (Januari) menjadi **6,10 mil** (Maret), durasi rata-rata naik dari **14,7 menit** menjadi **15,7 menit**, dan rata-rata total biaya naik dari **$27,08** menjadi **$27,94**. Hal ini mengindikasikan meningkatnya aktivitas mobilitas dan perjalanan jarak lebih jauh memasuki awal musim semi di New York City.

> *[Sisipkan Screenshot Tampilan Utama Dashboard `app.py` — Mode `Semua Bulan (Januari–Maret 2025)`]*

---

### 4.2 Analisis Pola Waktu per Jam (`trip_by_hour.csv`)
Berdasarkan agregasi 24 jam (`00.00`–`23.00`) pada ketiga bulan:

| Periode | Jam Terendah | Volume Jam Terendah | Jam Puncak (*Peak Hour*) | Volume Jam Puncak | Rasio Puncak / Terendah |
| :--- | :---: | ---: | :---: | ---: | :---: |
| **Januari 2025** | 04.00 | 17.925 | 18.00 | 236.393 | 13,2× |
| **Februari 2025** | 04.00 | 20.818 | 18.00 | 237.606 | 11,4× |
| **Maret 2025** | 04.00 | 30.299 | 18.00 | 264.692 | 8,7× |
| **Gabungan (Jan–Mar)** | **04.00** | **69.042** | **18.00** | **738.691** | **10,7×** |

**Pembahasan:**
- Pola harian sangat konsisten di seluruh bulan: aktivitas mulai menurun setelah tengah malam hingga titik terendah pada pukul **04.00 dini hari**, kemudian naik tajam sejak pukul **06.00–08.00** seiring jam berangkat kerja, stabil tinggi pada siang hari (**12.00–16.00**), dan mencapai puncaknya pada pukul **18.00** (jam pulang kerja dan aktivitas malam).
- Pada bulan Maret, aktivitas malam hari (`19.00–22.00`) juga meningkat signifikan (masing-masing di atas 226 ribu trip per jam), memperkuat lonjakan total volume di bulan Maret.

---

### 4.3 Analisis Perbandingan *Weekday* vs *Weekend* (`weekday_vs_weekend.csv`)

| Periode | Kelompok Hari | Jumlah Trip | Porsi (%) | Rata-rata Jarak (mil) | Tarif Dasar Rata-rata |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **Januari 2025** | Weekday | 2.421.131 | 74,5% | 5,52 | $18,39 |
| | Weekend | 830.011 | 25,5% | 5,49 | $17,72 |
| **Februari 2025** | Weekday | 2.324.368 | 70,3% | 5,70 | $18,17 |
| | Weekend | 980.640 | 29,7% | 6,17 | $17,81 |
| **Maret 2025** | Weekday | 2.532.188 | 66,2% | 5,75 | $19,15 |
| | Weekend | 1.293.382 | 33,8% | 6,78 | $19,23 |
| **Gabungan (Jan–Mar)** | **Weekday** | **7.277.687** | **70,1%** | **5,66** | **$18,58** |
| | **Weekend** | **3.104.033** | **29,9%** | **6,24** | **$18,38** |

**Pembahasan:**
- Secara keseluruhan, **70,1%** perjalanan berlangsung pada hari kerja (*Weekday*), sedangkan **29,9%** terjadi pada akhir pekan (*Weekend*).
- Menariknya, porsi perjalanan *Weekend* terus meningkat dari **25,5%** (Januari) menjadi **29,7%** (Februari) dan **33,8%** (Maret). Pada bulan Februari dan Maret, rata-rata jarak perjalanan *Weekend* (**6,17 mil** dan **6,78 mil**) juga lebih panjang dibandingkan *Weekday* (**5,70 mil** dan **5,75 mil**).

---

### 4.4 Analisis Distribusi Jarak Perjalanan (`distance_dist.csv`)

| Kategori Jarak | Januari 2025 | Februari 2025 | Maret 2025 | Total (Jan–Mar) | Porsi Gabungan |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **0–2 mil** | 1.891.463 | 1.883.753 | 2.091.180 | **5.866.396** | **56,5%** |
| **2–4 mil** | 739.542 | 780.200 | 916.146 | **2.435.888** | **23,5%** |
| **4–6 mil** | 200.704 | 223.845 | 276.566 | **701.115** | **6,8%** |
| **6–8 mil** | 99.887 | 112.068 | 138.761 | **350.716** | **3,4%** |
| **8–10 mil** | 94.329 | 97.712 | 124.377 | **316.418** | **3,0%** |
| **>10 mil** | 225.217 | 207.430 | 278.540 | **711.187** | **6,9%** |
| **Total** | **3.251.142** | **3.305.008** | **3.825.570** | **10.381.720** | **100,0%** |

**Pembahasan:**
- Mayoritas perjalanan taksi kuning bersifat jarak pendek: **56,5%** berada pada rentang **0–2 mil** dan **23,5%** pada rentang **2–4 mil**. Artinya, **80,0%** dari 10,38 juta perjalanan memiliki jarak $\le 4$ mil.
- Terdapat lonjakan kembali pada kategori **>10 mil** (**6,9%**, lebih besar dari kategori 6–8 mil maupun 8–10 mil), yang umumnya mencerminkan perjalanan antar-borough atau menuju/dari bandara (sejalan dengan munculnya zona bandara seperti `LocationID #132` pada Top Pickup).

---

### 4.5 Analisis Metode Pembayaran & Struktur Tarif (`payment_dist.csv`)

| Metode Pembayaran | Jumlah Trip (Jan–Mar) | Porsi (%) | Tarif Dasar Rata-rata | Total Bayar Rata-rata |
| :--- | ---: | ---: | ---: | ---: |
| **Credit Card** | 7.397.990 | 71,3% | $18,13 | $28,33 |
| **Other** | 1.767.838 | 17,0% | $19,62 | $24,35 |
| **Cash** | 1.062.662 | 10,2% | $18,13 | $23,77 |
| **Dispute** | 115.354 | 1,1% | $29,10 | $35,25 |
| **No Charge** | 37.876 | 0,4% | $21,62 | $27,41 |

**Pembahasan:**
- **Credit Card** mendominasi transaksi sebesar **71,3%** (7,40 juta trip), diikuti kategori **Other** (**17,0%**) dan **Cash** (**10,2%**).
- Meskipun tarif dasar rata-rata antara *Credit Card* dan *Cash* identik (**$18,13**), rata-rata **total bayar** pada *Credit Card* jauh lebih tinggi (**$28,33** vs **$23,77**). Selisih sebesar **+$4,56** tersebut terjadi karena tip pada pembayaran kartu kredit tercatat otomatis ke dalam `total_amount` di sistem TLC, sedangkan tip tunai tidak terekam pada kolom tersebut.
- Transaksi **Dispute** hanya mencakup **1,1%** namun memiliki rata-rata tarif dasar paling tinggi (**$29,10**; total **$35,25**), yang mengindikasikan sengketa pembayaran lebih sering muncul pada perjalanan bernilai besar.

> *[Sisipkan Screenshot Bagian Detail Grafik Jarak & Metode Pembayaran dari `app.py`]*

---

### 4.6 Analisis Zona Penjemputan & Tujuan Terpadat (`top_pu_zones.csv` & `top_do_zones.csv`)

Daftar **Top 10 Zona Gabungan (Januari–Maret 2025)** berdasarkan kode resmi `LocationID` TLC:

| Peringkat | Top Pickup (`PULocationID`) | Volume Pickup | Top Drop-off (`DOLocationID`) | Volume Drop-off |
| :---: | :---: | ---: | :---: | ---: |
| 1 | **Zona #161** | 485.413 | **Zona #236** | 456.486 |
| 2 | **Zona #237** | 471.340 | **Zona #237** | 426.685 |
| 3 | **Zona #236** | 435.093 | **Zona #161** | 375.582 |
| 4 | **Zona #132** | 397.876 | **Zona #230** | 308.674 |
| 5 | **Zona #230** | 352.451 | **Zona #170** | 299.438 |
| 6 | **Zona #186** | 348.212 | **Zona #239** | 280.887 |
| 7 | **Zona #162** | 342.824 | **Zona #142** | 280.520 |
| 8 | **Zona #142** | 315.252 | **Zona #162** | 276.253 |
| 9 | **Zona #234** | 293.099 | **Zona #141** | 269.723 |
| 10 | **Zona #170** | 282.974 | **Zona #68** | 268.746 |

**Pembahasan:**
- Tiga zona—**#161**, **#237**, dan **#236**—secara konsisten mendominasi posisi tiga teratas baik untuk penjemputan maupun tujuan di seluruh bulan Januari, Februari, dan Maret 2025.
- Zona **#132** menempati peringkat ke-4 pada *Pickup* (**397.876** trip) namun tidak masuk Top 10 *Drop-off*, yang menunjukkan karakteristik titik kedatangan/hub transportasi di mana penumpang lebih banyak dijemput daripada diturunkan oleh taksi kuning.

> *[Sisipkan Screenshot Top 10 Zona Pickup & Drop-off serta Grafik Tren Bulanan dari `app.py`]*

---

### 4.7 Implementasi Prototype Dashboard Lokal (`app.py`)
Dashboard lokal dibangun menggunakan **Streamlit** dan **Plotly** dengan struktur antarmuka terpadu:
1. **Top Navigation Bar:** Menampilkan identitas aplikasi (`NYCTaxiAnalytics`), indikator status *pipeline* (`Engine: Apache Spark • Batch ETL`), serta periode aktif.
2. **Panel Profil & KPI (Kiri):** Menampilkan ringkasan total perjalanan valid, rata-rata total biaya, metrik rata-rata jarak, durasi, tarif dasar, metadata tim, serta pemilih periode (**Semua Bulan (Januari–Maret 2025)**, **Januari 2025**, **Februari 2025**, **Maret 2025**).
3. **Panel Eksplorasi Interaktif & Daftar Zona (Tengah):** Menyediakan tombol segmen untuk berpindah dimensi (*Pola Jam*, *Distribusi Jarak*, *Weekday vs Weekend*, *Tren Bulanan*), *slider* sorot rentang jam *pickup* (`00:00–23:00`), serta daftar peringkat zona *Pickup* dan *Drop-off*.
4. **Panel Analytics Inspector (Kanan):** Merangkum jam puncak, jarak dominan, zona terpadat, perbandingan Weekday vs Weekend, matriks 2×2 metode pembayaran, serta 3 kartu temuan utama dilengkapi indikator persentase.
5. **Bagian Detail Grafik & Tabel Lengkap (Bawah):** Menampilkan seluruh visualisasi distribusi jarak, pembayaran, Top 10 Pickup & Drop-off, grafik perbandingan volume antar bulan, dan tabel ringkasan metrik per bulan secara sekaligus.

---

## BAB 5. KESIMPULAN DAN SARAN

### 5.1 Kesimpulan
1. *Batch pipeline* berbasis **Apache Spark (PySpark)** berhasil mengolah **11.198.026** record mentah NYC Yellow Taxi periode Januari–Maret 2025 menjadi **10.381.720** record bersih (92,71% data valid) beserta data mart agregat CSV dan Parquet terpartisi (`cleaned_trips/`).
2. Pola permintaan taksi menunjukkan puncak aktivitas pada pukul **18.00** (**738.691** trip), dominasi hari kerja **Weekday (70,1%)**, dominasi perjalanan jarak dekat **0–2 mil (56,5%)**, serta dominasi pembayaran non-tunai **Credit Card (71,3%)**.
3. Perbandingan antar bulan menunjukkan tren kenaikan permintaan dari **3,25 juta** trip (Januari) menjadi **3,31 juta** (Februari) dan **3,83 juta** trip (Maret), dengan zona **#161**, **#237**, dan **#236** secara konsisten menjadi pusat mobilitas tertinggi.
4. Prototype dashboard lokal **Streamlit + Plotly** berhasil menyajikan ringkasan KPI, grafik interaktif, dan *insight* secara ringan di perangkat lokal dengan membaca file hasil agregasi PySpark.

### 5.2 Saran Pengembangan
1. **Integrasi *Taxi Zone Lookup Table*:** Menggabungkan kolom `PULocationID` dan `DOLocationID` dengan tabel referensi resmi NYC TLC agar dashboard menampilkan nama kawasan/distrik (seperti Midtown, Upper East Side, atau Bandara JFK) secara langsung.
2. **Penambahan Metrik Median & Kuartil:** Menambahkan perhitungan median (`percentile_approx`) untuk tarif dan jarak pada skrip PySpark guna melengkapi analisis sebaran data yang memiliki *outlier* jarak jauh.
3. **Perluasan Periode Musiman:** Menambahkan data kuartal berikutnya (April–Desember) untuk melihat pengaruh perubahan musim penuh terhadap volume perjalanan dan tarif.

---

## LAMPIRAN

### A. Struktur Direktori Proyek
```text
nyc_taxi_bigdata_project/
├── etl_spark.py                  # Skrip batch ETL PySpark (cleaning, feature engineering, agregasi)
├── app.py                        # Aplikasi dashboard prototype lokal (Streamlit + Plotly)
├── requirements.txt              # Dependensi penuh (termasuk PySpark untuk lingkungan ETL)
├── requirements-ui.txt           # Dependensi ringan khusus menjalankan dashboard UI lokal
├── README.md                     # Panduan instalasi dan eksekusi sistem
├── LAPORAN_AKHIR.md              # Laporan akhir proyek
├── data/
│   └── raw/                      # Tempat file Parquet mentah NYC TLC (2025-01 s.d. 2025-03)
└── output_agregasi/
    ├── kpi.csv                   # Ringkasan KPI global dan bulanan
    ├── trip_by_hour.csv          # Agregasi volume per jam
    ├── weekday_vs_weekend.csv    # Agregasi Weekday vs Weekend
    ├── distance_dist.csv         # Distribusi kategori jarak
    ├── top_pu_zones.csv          # Top 10 zona pickup per bulan & gabungan
    ├── top_do_zones.csv          # Top 10 zona drop-off per bulan & gabungan
    ├── payment_dist.csv          # Distribusi metode pembayaran & rata-rata biaya
    └── cleaned_trips/            # Output Parquet bersih terpartisi per month_label
```

### B. Ringkasan Cara Menjalankan Sistem
1. **Tahap ETL Batch (PySpark — Google Colab / Lingkungan Spark):**
   Jalankan `python etl_spark.py` setelah meletakkan 3 file Parquet (`2025-01`, `2025-02`, `2025-03`) ke `data/raw/`.
2. **Tahap Dashboard Lokal (Streamlit):**
   ```bat
   cd /d D:\nyc_taxi_bigdata_project
   .venv\Scripts\activate.bat
   streamlit run app.py
   ```
   Buka alamat lokal `http://localhost:8501` di browser.

---

## DAFTAR PUSTAKA
1. New York City Taxi & Limousine Commission (TLC). (2025). *TLC Trip Record Data (Yellow Taxi Parquet & Data Dictionary)*. Diakses dari https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
2. Apache Software Foundation. (2024). *Apache Spark 3.5.3 Documentation — Spark SQL, DataFrames and Datasets Guide*. Diakses dari https://spark.apache.org/docs/3.5.3/
3. Streamlit Inc. *Streamlit Documentation*. Diakses dari https://docs.streamlit.io/
4. Plotly Technologies Inc. *Plotly Open Source Graphing Library for Python*. Diakses dari https://plotly.com/python/
