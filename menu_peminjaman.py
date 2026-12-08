from validasi import baca_angka
from tampilan import ringkasan_transaksi, tampilkan_barang


def input_barang(inventaris):
    tampilkan_barang(inventaris)
    hasil = []
    print("Masukkan beberapa kode barang. Ketik 0 jika daftar sudah selesai.")
    while True:
        kode = input("Kode barang (0 selesai): ").strip().upper()
        if kode == "0":
            return hasil
        hasil.append((kode, baca_angka(input("Jumlah: "))))


def menu_peminjaman(inventaris):
    identitas = input("ID transaksi (0 batal): ").strip().upper()
    if identitas == "0":
        return
    anggota = input("ID anggota: ").strip()
    admin = input("ID admin: ").strip()
    tanggal = input("Tanggal pinjam (YYYY-MM-DD): ").strip()
    rencana = input("Rencana kembali (YYYY-MM-DD): ").strip()
    berhasil, pesan = inventaris.proses_peminjaman_banyak(
        identitas, anggota, admin, input_barang(inventaris), tanggal, rencana
    )
    print(pesan)
    if berhasil:
        print(ringkasan_transaksi(inventaris.cari_transaksi(identitas)))


def koreksi_transaksi(inventaris):
    identitas = input("ID transaksi (0 batal): ").strip().upper()
    if identitas == "0":
        return
    transaksi = inventaris.cari_transaksi(identitas)
    if transaksi is None:
        print("Transaksi tidak ditemukan.")
        return
    print(ringkasan_transaksi(transaksi))
    anggota = input("ID anggota baru (Enter tetap): ").strip() or transaksi.anggota.id_pengguna
    admin = input("ID admin baru (Enter tetap): ").strip() or transaksi.admin.id_pengguna
    tanggal = transaksi.tanggal_pinjam
    rencana = transaksi.rencana_kembali
    pilihan = [(i.barang.kode_barang, i.jumlah) for i in transaksi.rincian]
    if not transaksi.ada_penyelesaian:
        tanggal = input("Tanggal pinjam baru (Enter tetap): ").strip() or tanggal
        if input("Ubah daftar barang (y/t): ").strip().lower() == "y":
            pilihan = input_barang(inventaris)
    else:
        print("Barang, jumlah, dan tanggal pinjam terkunci setelah ada penyelesaian.")
    if transaksi.status == "aktif":
        rencana = input("Rencana kembali baru (Enter tetap): ").strip() or rencana
    alasan = input("Alasan koreksi: ").strip()
    print(inventaris.koreksi_peminjaman(
        identitas, anggota, admin, pilihan, tanggal, rencana, alasan
    )[1])
    print(ringkasan_transaksi(transaksi))
