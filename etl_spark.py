"""
ETL batch NYC Yellow Taxi Januari–Maret 2025 (3 bulan)
Jalankan dari root proyek:
    python etl_spark.py
Input:
    data/raw/yellow_tripdata_2025-01.parquet
    data/raw/yellow_tripdata_2025-02.parquet
    data/raw/yellow_tripdata_2025-03.parquet
Output: output_agregasi/*.csv dan output_agregasi/cleaned_trips/
"""
from pathlib import Path
import sys
from functools import reduce

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import DoubleType

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "output_agregasi"
MONTH_FILES = [
    ("2025-01", RAW_DIR / "yellow_tripdata_2025-01.parquet"),
    ("2025-02", RAW_DIR / "yellow_tripdata_2025-02.parquet"),
    ("2025-03", RAW_DIR / "yellow_tripdata_2025-03.parquet"),
]

REQUIRED = [
    "tpep_pickup_datetime", "tpep_dropoff_datetime", "trip_distance",
    "PULocationID", "DOLocationID", "fare_amount", "total_amount",
    "payment_type"
]

def write_csv(df, filename):
    """Tulis hasil agregasi kecil ke satu CSV yang mudah dibaca Streamlit."""
    pdf = df.toPandas()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pdf.to_csv(OUT_DIR / filename, index=False, encoding="utf-8-sig")
    print(f"[OK] {filename}: {len(pdf):,} baris")

def main():
    missing = [str(p) for _, p in MONTH_FILES if not p.exists()]
    if missing:
        print("File Parquet belum ditemukan:")
        for p in missing:
            print(" -", p)
        print("\nUnduh file TLC Januari-Maret 2025 dan letakkan di data/raw/.")
        sys.exit(1)

    spark = (SparkSession.builder
             .appName("NYC Yellow Taxi Batch Analytics")
             .master("local[*]")
             .config("spark.sql.shuffle.partitions", "4")
             .config("spark.driver.memory", "2g")
             .config("spark.sql.session.timeZone", "America/New_York")
             .getOrCreate())
    spark.sparkContext.setLogLevel("WARN")

    monthly_frames = []
    for month, path in MONTH_FILES:
        print(f"\n[READ] {path.name}")
        df = spark.read.parquet(str(path))
        absent = [c for c in REQUIRED if c not in df.columns]
        if absent:
            raise ValueError(f"Kolom wajib tidak ditemukan pada {path.name}: {absent}")

        # Pilih kolom yang tersedia; beberapa kolom TLC dapat berubah/null.
        optional = [c for c in ["passenger_count", "RatecodeID",
                    "store_and_fwd_flag", "congestion_surcharge", "Airport_fee"]
                    if c in df.columns]
        keep = list(dict.fromkeys(REQUIRED + optional))
        df = df.select(*keep)

        # Normalisasi tipe data dan timestamp.
        df = (df
              .withColumn("tpep_pickup_datetime", F.to_timestamp("tpep_pickup_datetime"))
              .withColumn("tpep_dropoff_datetime", F.to_timestamp("tpep_dropoff_datetime"))
              .withColumn("trip_distance", F.col("trip_distance").cast(DoubleType()))
              .withColumn("fare_amount", F.col("fare_amount").cast(DoubleType()))
              .withColumn("total_amount", F.col("total_amount").cast(DoubleType()))
              .withColumn("payment_type", F.col("payment_type").cast("int"))
              .withColumn("PULocationID", F.col("PULocationID").cast("int"))
              .withColumn("DOLocationID", F.col("DOLocationID").cast("int"))
              .withColumn("source_month", F.lit(month)))

        if "passenger_count" in df.columns:
            df = df.withColumn("passenger_count", F.col("passenger_count").cast(DoubleType()))
            # Median dihitung per file/bulan. Jika seluruhnya null, gunakan 1.
            median = df.approxQuantile("passenger_count", [0.5], 0.01)
            fill_value = median[0] if median and median[0] is not None else 1.0
            df = df.fillna({"passenger_count": float(fill_value)})
        else:
            df = df.withColumn("passenger_count", F.lit(1.0))

        # Missing value atribut tambahan: label eksplisit atau 0 untuk biaya surcharge.
        if "RatecodeID" in df.columns:
            df = df.withColumn("RatecodeID", F.coalesce(F.col("RatecodeID").cast("double"), F.lit(-1.0)))
        else:
            df = df.withColumn("RatecodeID", F.lit(-1.0))
        if "store_and_fwd_flag" in df.columns:
            df = df.withColumn("store_and_fwd_flag", F.coalesce(F.col("store_and_fwd_flag").cast("string"), F.lit("Unknown")))
        else:
            df = df.withColumn("store_and_fwd_flag", F.lit("Unknown"))
        for c in ["congestion_surcharge", "Airport_fee"]:
            if c in df.columns:
                df = df.withColumn(c, F.coalesce(F.col(c).cast("double"), F.lit(0.0)))
            else:
                df = df.withColumn(c, F.lit(0.0))

        # Cleaning: tanggal sesuai bulan file masing-masing, tarif dan jarak positif.
        target_year, target_month = map(int, month.split("-"))
        df = df.filter(
            (F.col("tpep_pickup_datetime").isNotNull()) &
            (F.col("tpep_dropoff_datetime").isNotNull()) &
            (F.year("tpep_pickup_datetime") == target_year) &
            (F.month("tpep_pickup_datetime") == target_month) &
            (F.col("fare_amount") > 0) &
            (F.col("total_amount") > 0) &
            (F.col("trip_distance") > 0)
        )

        # Feature engineering.
        df = (df
              .withColumn("pickup_hour", F.hour("tpep_pickup_datetime"))
              .withColumn("pickup_day_num", F.dayofweek("tpep_pickup_datetime"))
              .withColumn("pickup_day",
                  F.element_at(F.array(
                      F.lit("Minggu"), F.lit("Senin"), F.lit("Selasa"),
                      F.lit("Rabu"), F.lit("Kamis"), F.lit("Jumat"),
                      F.lit("Sabtu")), F.col("pickup_day_num")))
              .withColumn("is_weekend",
                  F.when(F.col("pickup_day_num").isin(1, 7), "Weekend").otherwise("Weekday"))
              .withColumn("trip_duration_min",
                  (F.col("tpep_dropoff_datetime").cast("long") -
                   F.col("tpep_pickup_datetime").cast("long")) / 60.0)
              .withColumn("distance_category",
                  F.when(F.col("trip_distance") <= 2, "0-2 mil")
                   .when(F.col("trip_distance") <= 4, "2-4 mil")
                   .when(F.col("trip_distance") <= 6, "4-6 mil")
                   .when(F.col("trip_distance") <= 8, "6-8 mil")
                   .when(F.col("trip_distance") <= 10, "8-10 mil")
                   .otherwise(">10 mil"))
              .withColumn("payment_label",
                  F.when(F.col("payment_type") == 1, "Credit Card")
                   .when(F.col("payment_type") == 2, "Cash")
                   .when(F.col("payment_type") == 3, "No Charge")
                   .when(F.col("payment_type") == 4, "Dispute")
                   .when(F.col("payment_type") == 5, "Unknown")
                   .when(F.col("payment_type") == 6, "Voided Trip")
                   .otherwise("Other"))
              .withColumn("pickup_month", F.month("tpep_pickup_datetime"))
              .withColumn("month_label", F.date_format("tpep_pickup_datetime", "yyyy-MM")))

        # Durasi tidak wajar dikeluarkan.
        df = df.filter((F.col("trip_duration_min") > 0) & (F.col("trip_duration_min") <= 180))
        monthly_frames.append(df)

    trips = reduce(lambda a, b: a.unionByName(b, allowMissingColumns=True), monthly_frames)
    # Hindari cache seluruh dataset di RAM; cocok untuk laptop dengan memori terbatas.
    total = trips.count()
    print(f"\n[RESULT] Baris bersih yang digunakan: {total:,}")

    # KPI global dan per bulan. Angka KPI merupakan hasil setelah seluruh filter.
    kpi = (trips.groupBy("month_label")
           .agg(F.count("*").alias("total_trip"),
                F.avg("trip_distance").alias("avg_distance_miles"),
                F.avg("trip_duration_min").alias("avg_duration_min"),
                F.avg("fare_amount").alias("avg_fare"),
                F.avg("total_amount").alias("avg_total_amount"))
           .orderBy("month_label"))
    global_kpi = (trips.agg(F.count("*").alias("total_trip"),
                  F.avg("trip_distance").alias("avg_distance_miles"),
                  F.avg("trip_duration_min").alias("avg_duration_min"),
                  F.avg("fare_amount").alias("avg_fare"),
                  F.avg("total_amount").alias("avg_total_amount"))
                  .withColumn("month_label", F.lit("Semua Bulan"))
                  .select("month_label", "total_trip", "avg_distance_miles",
                          "avg_duration_min", "avg_fare", "avg_total_amount"))
    write_csv(global_kpi.unionByName(kpi), "kpi.csv")

    # Volume per jam, dengan dimensi bulan agar filter dashboard berfungsi.
    by_hour = (trips.groupBy("month_label", "pickup_hour")
               .agg(F.count("*").alias("trip_count"))
               .orderBy("month_label", "pickup_hour"))
    write_csv(by_hour, "trip_by_hour.csv")

    weekday = (trips.groupBy("month_label", "is_weekend")
               .agg(F.count("*").alias("trip_count"),
                    F.avg("trip_distance").alias("avg_distance_miles"),
                    F.avg("fare_amount").alias("avg_fare"))
               .orderBy("month_label", "is_weekend"))
    write_csv(weekday, "weekday_vs_weekend.csv")

    dist_order = F.when(F.col("distance_category") == "0-2 mil", 1) \
        .when(F.col("distance_category") == "2-4 mil", 2) \
        .when(F.col("distance_category") == "4-6 mil", 3) \
        .when(F.col("distance_category") == "6-8 mil", 4) \
        .when(F.col("distance_category") == "8-10 mil", 5).otherwise(6)
    distance = (trips.groupBy("month_label", "distance_category")
                .agg(F.count("*").alias("trip_count"))
                .withColumn("sort_order", dist_order)
                .orderBy("month_label", "sort_order")
                .drop("sort_order"))
    write_csv(distance, "distance_dist.csv")

    pu_monthly = (trips.groupBy("month_label", F.col("PULocationID").alias("zone_id"))
                  .agg(F.count("*").alias("trip_count"))
                  .withColumn("zone_type", F.lit("Pickup")))
    do_monthly = (trips.groupBy("month_label", F.col("DOLocationID").alias("zone_id"))
                  .agg(F.count("*").alias("trip_count"))
                  .withColumn("zone_type", F.lit("Drop-off")))
    # Top 10 per bulan dan Top 10 global ("Semua Bulan").
    from pyspark.sql.window import Window
    w = Window.partitionBy("month_label").orderBy(F.desc("trip_count"))
    pu_monthly = pu_monthly.withColumn("rank", F.row_number().over(w)).filter(F.col("rank") <= 10).drop("rank")
    do_monthly = do_monthly.withColumn("rank", F.row_number().over(w)).filter(F.col("rank") <= 10).drop("rank")

    pu_global = (trips.groupBy(F.col("PULocationID").alias("zone_id"))
                 .agg(F.count("*").alias("trip_count"))
                 .withColumn("month_label", F.lit("Semua Bulan"))
                 .withColumn("zone_type", F.lit("Pickup"))
                 .orderBy(F.desc("trip_count"))
                 .limit(10)
                 .select("month_label", "zone_id", "trip_count", "zone_type"))
    do_global = (trips.groupBy(F.col("DOLocationID").alias("zone_id"))
                 .agg(F.count("*").alias("trip_count"))
                 .withColumn("month_label", F.lit("Semua Bulan"))
                 .withColumn("zone_type", F.lit("Drop-off"))
                 .orderBy(F.desc("trip_count"))
                 .limit(10)
                 .select("month_label", "zone_id", "trip_count", "zone_type"))

    write_csv(pu_global.unionByName(pu_monthly).orderBy("month_label", F.desc("trip_count")), "top_pu_zones.csv")
    write_csv(do_global.unionByName(do_monthly).orderBy("month_label", F.desc("trip_count")), "top_do_zones.csv")

    payment = (trips.groupBy("month_label", "payment_label")
               .agg(F.count("*").alias("trip_count"),
                    F.avg("fare_amount").alias("avg_fare"),
                    F.avg("total_amount").alias("avg_total_amount"))
               .orderBy("month_label", F.desc("trip_count")))
    write_csv(payment, "payment_dist.csv")

    # Simpan dataset bersih tertransformasi sebagai Parquet partisi bulanan.
    cleaned_path = OUT_DIR / "cleaned_trips"
    (trips.drop("pickup_day_num")
          .write.mode("overwrite")
          .partitionBy("month_label")
          .parquet(str(cleaned_path)))
    print(f"\n[SELESAI] Data mart: {OUT_DIR}")
    print(f"[SELESAI] Cleaned Parquet: {cleaned_path}")
    spark.stop()

if __name__ == "__main__":
    main()
