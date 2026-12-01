"""Antarmuka pencatatan peminjaman barang."""

from validasi import baca_angka
from tampilan import ringkasan_transaksi


def menu_peminjaman(inventaris):
    """Meminta data peminjaman dan meneruskannya kepada inventaris."""
    while True:
        print("\nPEMINJAMAN BARANG")
        print("DAFTAR STOK TERSEDIA")
        if not inventaris.daftar_barang:
            print("Belum ada data barang. Tambahkan barang terlebih dahulu.")
            return
        for barang in inventaris.daftar_barang:
            print(
                f"{barang.kode_barang} | {barang.nama} | "
                f"Tersedia: {barang.jumlah_tersedia}"
            )

        id_transaksi = input("ID transaksi (0 untuk batal): ").strip().upper()
        if id_transaksi == "0":
            return
        id_anggota = input("ID anggota: ").strip().upper()
        id_admin = input("ID admin: ").strip().upper()
        kode_barang = input("Kode barang: ").strip().upper()
        jumlah = baca_angka(input("Jumlah yang dipinjam: ").strip())
        tanggal_pinjam = input("Tanggal pinjam (YYYY-MM-DD): ").strip()
        rencana_kembali = input("Rencana kembali (YYYY-MM-DD): ").strip()

        berhasil, pesan = inventaris.proses_peminjaman(
            id_transaksi,
            id_anggota,
            id_admin,
            kode_barang,
            jumlah,
            tanggal_pinjam,
            rencana_kembali,
        )
        print(pesan)
        if berhasil:
            transaksi = inventaris.cari_transaksi(id_transaksi)
            print(ringkasan_transaksi(transaksi))
            barang = inventaris.cari_barang(kode_barang)
            print(f"Stok {barang.nama} yang tersedia: {barang.jumlah_tersedia}")
            return

        print("Silakan isi kembali data peminjaman.")
