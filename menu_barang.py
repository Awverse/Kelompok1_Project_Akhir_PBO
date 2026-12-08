"""Antarmuka pencatatan dan perubahan identitas barang."""

from barang import Barang
from validasi import baca_angka
from tampilan import tampilkan_barang


def menu_barang(inventaris):
    """Menu pencatatan dan perubahan identitas barang."""
    while True:
        print("\nMENU BARANG")
        print("1. Tambah barang")
        print("2. Lihat semua barang")
        print("3. Cari barang")
        print("4. Koreksi identitas atau total barang")
        print("0. Kembali")
        pilihan = input("Pilihan: ").strip()

        if pilihan == "1":
            kode = input("Kode barang (0 untuk batal): ").strip().upper()
            if kode == "0":
                continue
            nama = input("Nama barang: ").strip()
            kategori = input("Kategori barang: ").strip()
            jumlah = baca_angka(input("Jumlah total barang: ").strip())
            if jumlah is None:
                print("Jumlah total harus berupa bilangan bulat.")
                continue
            try:
                barang = Barang(kode, nama, kategori, jumlah)
            except ValueError as kesalahan:
                print(kesalahan)
                continue

            berhasil, pesan = inventaris.tambah_barang(barang)
            print(pesan)

        elif pilihan == "2":
            tampilkan_barang(inventaris)

        elif pilihan == "3":
            kode = input("Kode barang yang dicari: ").strip().upper()
            barang = inventaris.cari_barang(kode)
            if barang is None:
                print("Barang tidak ditemukan.")
                continue
            dipinjam = inventaris.jumlah_dipinjam(barang.kode_barang)
            print(f"Kode: {barang.kode_barang}")
            print(f"Nama: {barang.nama}")
            print(f"Kategori: {barang.kategori}")
            print(f"Jumlah total: {barang.jumlah_total}")
            print(f"Jumlah tersedia: {barang.jumlah_tersedia}")
            print(f"Jumlah dipinjam: {dipinjam}")
            print(f"Jumlah rusak: {barang.jumlah_rusak}")
            print(f"Jumlah hilang: {barang.jumlah_hilang}")

        elif pilihan == "4":
            kode = input("Kode barang (0 untuk batal): ").strip().upper()
            if kode == "0":
                continue
            barang = inventaris.cari_barang(kode)
            if barang is None:
                print("Barang tidak ditemukan.")
                continue
            print(f"Nama saat ini: {barang.nama}")
            print(f"Kategori saat ini: {barang.kategori}")
            nama = input("Nama baru (Enter untuk tetap): ").strip()
            kategori = input("Kategori baru (Enter untuk tetap): ").strip()
            if not nama:
                nama = barang.nama
            if not kategori:
                kategori = barang.kategori
            teks_total = input("Total tercatat baru (Enter untuk tetap): ").strip()
            total = barang.jumlah_total if not teks_total else baca_angka(teks_total)
            if total is None:
                print("Total harus bilangan bulat.")
                continue
            alasan = input("Alasan koreksi: ").strip()
            berhasil, pesan = inventaris.perbarui_data_barang(
                kode, nama, kategori, total, alasan
            )
            print(pesan)

        elif pilihan == "0":
            return

        else:
            print("Pilihan tidak tersedia.")

