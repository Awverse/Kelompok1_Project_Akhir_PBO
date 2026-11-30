from datetime import datetime


def tanggal_valid(tanggal):
    # Format yang dipakai selalu tahun-bulan-hari, misalnya 2026-11-02.
    if not isinstance(tanggal, str) or len(tanggal) != 10:
        return False
    if tanggal[4] != "-" or tanggal[7] != "-":
        return False
    # Tolak spasi dan karakter lain sebelum tanggal dibandingkan sebagai string.
    for karakter in tanggal:
        if karakter not in "0123456789-":
            return False

    try:
        datetime.strptime(tanggal, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def baca_angka(teks):
    try:
        return int(teks)
    except (ValueError, TypeError):
        return None

