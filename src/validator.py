def validate_row(row: dict, seen_keys: set[tuple]) -> list[str]:
    """Tek bir uçuş özet satırını veri kalitesi kurallarına göre kontrol eder.
    Hata varsa sebeplerini liste olarak döndürür; boş liste satırın temiz olduğunu gösterir.
    """
    errors = []

    yr_raw = (row.get("yr") or "").strip()
    mo_raw = (row.get("mo") or "").strip()
    carrier = (row.get("carrier") or "").strip()
    flights_raw = (row.get("flights") or "").strip()
    cancelled_raw = (row.get("cancelled") or "").strip()
    diverted_raw = (row.get("diverted") or "").strip()
    dep_del15_raw = (row.get("dep_del15") or "").strip()
    arr_del15_raw = (row.get("arr_del15") or "").strip()
    distance_raw = (row.get("distance_miles_total") or "").strip()

    # 1. Zorunlu alan (boş / NULL) kontrolü
    if not yr_raw or not mo_raw or not carrier:
        errors.append("Boş yr/mo/carrier alanı")

    # 2. Yıl ve Ay mantık kontrolü
    yr, mo = None, None
    try:
        yr = int(yr_raw)
        if not (2000 <= yr <= 2030):
            errors.append(f"Geçersiz yıl: {yr}")
    except ValueError:
        errors.append("Yıl sayısal değil")

    try:
        mo = int(mo_raw)
        if not (1 <= mo <= 12):
            errors.append(f"Geçersiz ay: {mo}")
    except ValueError:
        errors.append("Ay sayısal değil")

    # 3. Tekrarlayan kayıt (Duplicate) kontrolü: Aynı (yıl, ay, havayolu) iki kez olamaz
    if yr is not None and mo is not None and carrier:
        key = (yr, mo, carrier)
        if key in seen_keys:
            errors.append(f"Tekrarlayan kayıt: {yr}-{mo:02d} {carrier}")
        else:
            seen_keys.add(key)

    # 4. Sayısal alan ve iş kuralı kontrolleri
    flights = None
    try:
        flights = int(float(flights_raw))
        if flights < 0:
            errors.append("Uçuş sayısı negatif olamaz")
    except ValueError:
        errors.append("Geçersiz flights değeri")

    try:
        cancelled = int(float(cancelled_raw))
        if cancelled < 0:
            errors.append("İptal sayısı negatif olamaz")
        elif flights is not None and cancelled > flights:
            errors.append("İptal sayısı toplam uçuş sayısından büyük olamaz")
    except ValueError:
        errors.append("Geçersiz cancelled değeri")

    try:
        diverted = int(float(diverted_raw))
        if diverted < 0:
            errors.append("Yönlendirilen uçuş sayısı negatif olamaz")
        elif flights is not None and diverted > flights:
            errors.append("Yönlendirilen uçuş toplam uçuş sayısından büyük olamaz")
    except ValueError:
        errors.append("Geçersiz diverted değeri")

    try:
        dep_del15 = int(float(dep_del15_raw))
        if dep_del15 < 0:
            errors.append("dep_del15 negatif olamaz")
    except ValueError:
        errors.append("Geçersiz dep_del15 değeri")

    try:
        arr_del15 = int(float(arr_del15_raw))
        if arr_del15 < 0:
            errors.append("arr_del15 negatif olamaz")
    except ValueError:
        errors.append("Geçersiz arr_del15 değeri")

    try:
        distance = float(distance_raw)
        if distance < 0:
            errors.append("Toplam mesafe negatif olamaz")
    except ValueError:
        errors.append("Geçersiz distance_miles_total değeri")

    return errors