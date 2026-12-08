from barang import Barang
from pengguna import Anggota, Admin
from inventaris import Inventaris
from penyimpanan import DataMemori
from aturan_pengembalian import PengembalianBaik, PengembalianRusak, PengembalianHilang
from menu_barang import menu_barang
from menu_pengguna import menu_pengguna
from menu_peminjaman import menu_peminjaman, koreksi_transaksi
from menu_pengembalian import menu_pengembalian
from tampilan import tampilkan_transaksi


def isi_data_awal(inventaris):
    """Menambahkan contoh data untuk mencoba alur program."""
    inventaris.tambah_barang(Barang("B001", "Proyektor", "Elektronik", 2))
    inventaris.tambah_barang(Barang("B002", "Mikrofon", "Audio", 4))
    inventaris.tambah_pengguna(Anggota("A001", "Dina", "Divisi Acara"))
    inventaris.tambah_pengguna(Anggota("A002", "Raka", "Divisi Perlengkapan"))
    inventaris.tambah_pengguna(
        Admin("D001", "Admin Organisasi", "Pengelola Inventaris")
    )


def main():
    """Menyediakan penyimpanan dan aturan yang dipakai inventaris."""
    data = DataMemori()
    daftar_aturan = [PengembalianBaik(), PengembalianRusak(), PengembalianHilang()]
    inventaris = Inventaris(data, data, daftar_aturan)
    isi_data_awal(inventaris)
    print("SISTEM INVENTARIS DAN PEMINJAMAN BARANG")
    print("Data contoh dimuat setiap program dimulai.")
    print("Perubahan data hanya tersimpan selama program berjalan.")
    print("Contoh ID: barang B001/B002, anggota A001/A002, admin D001.")

    while True:
        print("\nMENU UTAMA")
        print("1. Barang")
        print("2. Pengguna")
        print("3. Peminjaman")
        print("4. Pengembalian")
        print("5. Transaksi")
        print("6. Koreksi transaksi")
        print("0. Keluar")
        pilihan = input("Pilihan: ").strip()

        if pilihan == "1":
            menu_barang(inventaris)
        elif pilihan == "2":
            menu_pengguna(inventaris)
        elif pilihan == "3":
            menu_peminjaman(inventaris)
        elif pilihan == "4":
            menu_pengembalian(inventaris)
        elif pilihan == "5":
            tampilkan_transaksi(inventaris)
        elif pilihan == "6":
            koreksi_transaksi(inventaris)
        elif pilihan == "0":
            print("Program selesai.")
            return
        else:
            print("Pilihan tidak tersedia.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nProgram dihentikan.")
