"""Antarmuka pencatatan pengembalian barang."""

from tampilan import ringkasan_transaksi


def menu_pengembalian(inventaris):
    """Memeriksa transaksi sebelum meminta data pengembalian."""
    print("\nPENGEMBALIAN BARANG")
    transaksi_aktif = inventaris.daftar_transaksi_aktif()
    if not transaksi_aktif:
        print("Tidak ada peminjaman aktif. Masukkan 0 untuk kembali.")
    else:
        print("DAFTAR PEMINJAMAN AKTIF")
    for transaksi in transaksi_aktif:
        print(
            f"{transaksi.id_transaksi} | {transaksi.anggota.nama} | "
            f"{transaksi.barang.nama} | Jumlah: {transaksi.jumlah}"
        )

    while True:
        id_transaksi = input("ID transaksi (0 untuk batal): ").strip().upper()
        if id_transaksi == "0":
            return
        transaksi = inventaris.cari_transaksi(id_transaksi)
        if transaksi is None:
            print("Transaksi tidak ditemukan. Periksa kembali ID transaksi.")
            continue
        if transaksi.status.lower() != "aktif":
            print("Transaksi sudah selesai dan tidak dapat dikembalikan lagi.")
            continue

        print("\nRINCIAN PEMINJAMAN")
        print(ringkasan_transaksi(transaksi))
        print("Pengembalian dilakukan untuk seluruh jumlah dalam transaksi.")
        print("Gunakan satu kondisi yang sama untuk seluruh barang.")

        while True:
            tanggal_kembali = input(
                "Tanggal kembali (YYYY-MM-DD, 0 untuk batal): "
            ).strip()
            if tanggal_kembali == "0":
                return
            pilihan_kondisi = "/".join(inventaris.daftar_kondisi())
            kondisi = input(
                f"Kondisi barang ({pilihan_kondisi}): "
            ).strip().lower()

            berhasil, pesan = inventaris.proses_pengembalian(
                id_transaksi, tanggal_kembali, kondisi
            )
            print(pesan)
            if berhasil:
                print(ringkasan_transaksi(transaksi))
                barang = transaksi.barang
                print(
                    f"Stok {barang.nama}: "
                    f"tersedia {barang.jumlah_tersedia}, "
                    f"rusak {barang.jumlah_rusak}."
                )
                return

            print("Silakan isi kembali tanggal dan kondisi pengembalian.")
