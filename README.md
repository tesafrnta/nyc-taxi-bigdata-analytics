# NYC Yellow Taxi Trip Analytics — Big Data Final Project

Proyek batch analytics Yellow Taxi NYC periode Januari–Maret 2025 menggunakan PySpark dan dashboard Streamlit.

## Struktur folder

```text
nyc_taxi_bigdata_project/
├── etl_spark.py
├── app.py
├── requirements.txt
├── requirements-ui.txt
├── README.md
├── data/
│   └── raw/
│       ├── yellow_tripdata_2025-01.parquet
│       ├── yellow_tripdata_2025-02.parquet
│       └── yellow_tripdata_2025-03.parquet
└── output_agregasi/
    ├── kpi.csv
    ├── trip_by_hour.csv
    ├── weekday_vs_weekend.csv
    ├── distance_dist.csv
    ├── top_pu_zones.csv
    ├── top_do_zones.csv
    ├── payment_dist.csv
    └── cleaned_trips/   (Parquet hasil transformasi)
```

## 1. Persiapan

- Python 3.10 atau 3.11 direkomendasikan.
- Java 17 (JDK) diperlukan oleh Apache Spark jika menjalankan ETL secara lokal (tidak diperlukan jika ETL dijalankan di Google Colab dan laptop hanya menjalankan dashboard UI).
- Sediakan ruang disk yang cukup untuk file Parquet Januari–Maret 2025 dan hasil transformasi.
- Unduh Yellow Taxi Trip Records Januari, Februari, dan Maret 2025 dari portal resmi NYC TLC: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
- Letakkan file di `data/raw/` dan pastikan nama file sama persis seperti struktur di atas.

> Jumlah total baris mentah untuk Januari–Maret 2025 sekitar 11,2 juta baris. Jumlah aktual setelah cleaning dan filter durasi akan lebih kecil dari jumlah baris mentah. Script mencetak jumlah baris yang benar-benar dipakai.

## 2. Instalasi paket

Buka terminal/Command Prompt di folder proyek.

Windows (PowerShell):
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Jika PowerShell memblokir aktivasi:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Untuk menjalankan **hanya dashboard UI lokal** (tanpa PySpark, misalnya setelah ETL dijalankan di Google Colab):
```powershell
pip install -r requirements-ui.txt
```

Pastikan Java terdeteksi (jika menjalankan ETL lokal):
```bash
java -version
```

## 3. Menjalankan ETL PySpark

Pastikan file Parquet Januari–Maret 2025 sudah berada di `data/raw/`, lalu:
```bash
python etl_spark.py
```

Script menjalankan Spark dalam `local[*]`, melakukan cleaning, feature engineering, agregasi, lalu menyimpan CSV kecil dan Parquet hasil transformasi. File CSV hasil agregasi ditulis sebagai satu file per nama agar mudah dibaca Streamlit.

### Aturan cleaning dan transformasi

- Pickup timestamp harus valid dan berada pada bulan sesuai file masing-masing (Januari, Februari, atau Maret 2025).
- `fare_amount`, `total_amount`, dan `trip_distance` harus lebih besar dari nol.
- `trip_duration_min` harus > 0 dan <= 180 menit.
- `passenger_count` kosong diisi median per file/bulan; jika median tidak tersedia, gunakan 1.
- `RatecodeID` kosong/tidak tersedia diberi kode -1; `store_and_fwd_flag` menjadi `Unknown`; surcharge kosong menjadi 0.
- Payment type dipetakan: 1 Credit Card, 2 Cash, 3 No Charge, 4 Dispute, 5 Unknown, 6 Voided Trip.
- Hari pickup menggunakan nama hari Indonesia; Weekend adalah Sabtu dan Minggu.

Catatan: `app.py` otomatis menyesuaikan filter periode (1 bulan atau 3 bulan + opsi Semua Bulan) berdasarkan isi `output_agregasi/kpi.csv`.

## 4. Menjalankan dashboard

Setelah ETL selesai:
```bash
streamlit run app.py
```
Browser akan membuka alamat lokal, biasanya `http://localhost:8501`.

Jika file agregasi belum tersedia, dashboard otomatis memakai dummy data sintetis untuk preview. Dummy data diberi peringatan dan tidak boleh digunakan sebagai hasil analisis atau laporan final.

## 5. Catatan penggunaan dan interpretasi

- Top zone menggunakan `PULocationID` dan `DOLocationID`, bukan nama borough/neighborhood. Untuk menampilkan nama zona, gabungkan hasilnya dengan Taxi Zone Lookup Table resmi TLC.
- KPI rata-rata tarif pada kartu dashboard adalah `fare_amount` (tarif dasar); `total_amount` juga tersedia di `kpi.csv`.
- `trip_by_hour.csv`, `weekday_vs_weekend.csv`, `distance_dist.csv`, `payment_dist.csv`, serta top zone memiliki kolom `month_label`, sehingga filter bulan dapat bekerja.
- CSV agregasi merupakan data mart untuk visualisasi, sedangkan `cleaned_trips/` adalah output Parquet hasil transformasi.
- Jalankan ulang `python etl_spark.py` setelah mengganti atau memperbarui file input.

## 6. Troubleshooting singkat

**Java gateway process exited**
- Pastikan JDK 17 terpasang dan `java -version` berhasil.
- Atur `JAVA_HOME` ke folder JDK 17, lalu buka terminal baru.

**File Parquet tidak ditemukan**
- Periksa nama file dan lokasi folder `data/raw/`.
- Pastikan ekstensi `.parquet` dan nama file menggunakan format `yellow_tripdata_2025-01.parquet`.

**Kehabisan RAM**
- Tutup aplikasi lain.
- Kurangi `spark.sql.shuffle.partitions` menjadi 4 atau 2.
- Jalankan per bulan jika RAM sangat terbatas (dengan modifikasi pipeline untuk menulis agregasi bertahap). Local mode tetap menggunakan memori dan CPU komputer lokal.

**Dashboard masih menampilkan Dummy Data**
- Pastikan semua 7 file CSV hasil ETL sudah ada di `output_agregasi/`.
- Jalankan ulang ETL dan refresh dashboard.

## Sumber data

NYC Taxi & Limousine Commission (TLC), Yellow Taxi Trip Records:
https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
