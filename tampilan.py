def ringkasan_transaksi(transaksi):
    teks = (
        f"ID transaksi   : {transaksi.id_transaksi}\n"
        f"Anggota        : {transaksi.anggota.id_pengguna} - {transaksi.anggota.nama}\n"
        f"Admin pencatat : {transaksi.admin.id_pengguna} - {transaksi.admin.nama}\n"
        f"Tanggal pinjam : {transaksi.tanggal_pinjam}\n"
        f"Rencana kembali: {transaksi.rencana_kembali}\n"
        f"Status         : {transaksi.status}\n"
        "Rincian barang :\n"
    )
    for item in transaksi.rincian:
        teks += (
            f"  {item.barang.kode_barang} - {item.barang.nama}: "
            f"pinjam {item.jumlah}, sisa {item.sisa}\n"
        )
        for kondisi, jumlah in item.hasil.items():
            if jumlah:
                teks += f"    {kondisi}: {jumlah}\n"
    if transaksi.tanggal_kembali:
        teks += f"Tanggal selesai: {transaksi.tanggal_kembali}\n"
    return teks.rstrip()


def tampilkan_barang(inventaris):
    print("\nDAFTAR BARANG")
    for barang in inventaris.daftar_barang:
        print(f"{barang.kode_barang} | {barang.nama} | {barang.kategori}")
        print(
            f"  Total tercatat {barang.jumlah_total} | Tersedia {barang.jumlah_tersedia} | "
            f"Dipinjam {inventaris.jumlah_dipinjam(barang.kode_barang)} | "
            f"Rusak {barang.jumlah_rusak} | Hilang {barang.jumlah_hilang}"
        )


def tampilkan_transaksi(inventaris):
    for judul, daftar in [
        ("PEMINJAMAN AKTIF", inventaris.daftar_transaksi_aktif()),
        ("RIWAYAT SELESAI", inventaris.riwayat_peminjaman()),
    ]:
        print("\n" + judul)
        if not daftar:
            print("Belum ada transaksi.")
        for transaksi in daftar:
            print(ringkasan_transaksi(transaksi))
            for catatan in transaksi.riwayat_penyelesaian + transaksi.riwayat_perubahan:
                print(catatan)
            print("-" * 50)
