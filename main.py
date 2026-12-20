import csv
import json
from collections import Counter
from pathlib import Path

from src.validator import validate_row
from src.database import init_db, save_clean_flights, save_quality_run

RAW_CSV = Path("data/raw/flights.csv")
OUTPUT_DIR = Path("data/output")
CLEAN_CSV = OUTPUT_DIR / "clean_flights.csv"
QUARANTINE_CSV = OUTPUT_DIR / "quarantine_flights.csv"
REPORT_JSON = OUTPUT_DIR / "quality_report.json"


def run_pipeline(input_path: Path = RAW_CSV) -> None:
    if not input_path.exists():
        raise FileNotFoundError(f"Girdi dosyası bulunamadı: {input_path}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    clean_rows = []
    quarantine_rows = []
    error_counter = Counter()
    seen_keys = set()

    with input_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []

        for row in reader:
            errors = validate_row(row, seen_keys)
            if errors:
                row_copy = dict(row)
                row_copy["error_reasons"] = " | ".join(errors)
                quarantine_rows.append(row_copy)
                error_counter.update(errors)
            else:
                clean_rows.append(row)

    # 1. Temiz verileri CSV olarak yaz
    with CLEAN_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(clean_rows)

    # 2. Hatalı satırları sebepleriyle birlikte karantinaya yaz
    with QUARANTINE_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames + ["error_reasons"])
        writer.writeheader()
        writer.writerows(quarantine_rows)

    # 3. Sağlık raporu oluştur (JSON)
    total = len(clean_rows) + len(quarantine_rows)
    pass_rate = round((len(clean_rows) / total) * 100, 2) if total else 0.0
    report = {
        "source_file": input_path.name,
        "total_rows": total,
        "clean_rows": len(clean_rows),
        "quarantine_rows": len(quarantine_rows),
        "pass_rate_percent": pass_rate,
        "error_breakdown": dict(error_counter.most_common()),
    }
    REPORT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # 4. SQLite veritabanına kaydet
    with init_db() as conn:
        save_clean_flights(conn, clean_rows)
        save_quality_run(conn, input_path.name, total, len(clean_rows), len(quarantine_rows))

    # 5. Terminal özeti
    print("=" * 45)
    print("UÇUŞ VERİ KALİTESİ KONTROL RAPORU")
    print("=" * 45)
    print(f"Kaynak Dosya    : {input_path.name}")
    print(f"Toplam Satır    : {total}")
    print(f"Temiz Satır     : {len(clean_rows)} (%{pass_rate})")
    print(f"Karantina       : {len(quarantine_rows)}")
    print("-" * 45)
    if error_counter:
        print("Hata Dağılımı:")
        for err, count in error_counter.most_common():
            print(f"  - {err}: {count} kayıt")
    else:
        print("Tebrikler! Hiçbir hatalı satır bulunamadı.")
    print("=" * 45)
    print(f"Çıktılar kaydedildi -> {OUTPUT_DIR}/")


if __name__ == "__main__":
    run_pipeline()