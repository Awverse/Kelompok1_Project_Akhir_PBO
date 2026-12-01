def ringkasan_transaksi(transaksi):
    """Menampilkan ringkasan transaksi peminjaman barang."""

    anggota = transaksi.anggota
    admin = transaksi.admin
    barang = transaksi.barang

    ringkasan = f"""
             RINGKASAN PEMINJAMAN
ID Transaksi       : {transaksi.id_transaksi}
ID Anggota         : {anggota.id_pengguna}
Nama Anggota       : {anggota.nama}
Nama Admin         : {admin.nama}
Kode Barang        : {barang.kode_barang}
Nama Barang        : {barang.nama}
Jumlah Dipinjam    : {transaksi.jumlah}
Tanggal Peminjaman : {transaksi.tanggal_pinjam}
Rencana Kembali    : {transaksi.rencana_kembali}
Status             : {transaksi.status}
"""
    return ringkasan
"""Pemformatan dan penampilan informasi program inventaris."""


def ringkasan_transaksi(transaksi):
    """Menyusun informasi transaksi tanpa mengubah data domain."""
    teks = f"ID transaksi   : {transaksi.id_transaksi}\n"
    teks += (
        f"Anggota        : {transaksi.anggota.nama} "
        f"({transaksi.anggota.id_pengguna})\n"
    )
    teks += (
        f"Admin pencatat : {transaksi.admin.nama} "
        f"({transaksi.admin.id_pengguna})\n"
    )
    teks += (
        f"Barang         : {transaksi.barang.nama} "
        f"({transaksi.barang.kode_barang})\n"
    )
    teks += f"Jumlah         : {transaksi.jumlah}\n"
    teks += f"Tanggal pinjam : {transaksi.tanggal_pinjam}\n"
    teks += f"Rencana kembali: {transaksi.rencana_kembali}\n"
    teks += f"Status         : {transaksi.status}"
    if transaksi.status == "selesai":
        teks += f"\nTanggal kembali: {transaksi.tanggal_kembali}"
        teks += f"\nKondisi kembali: {transaksi.kondisi_pengembalian}"
    return teks


def tampilkan_barang(inventaris):
    """Menampilkan identitas dan pembagian jumlah barang."""
    print("\nDAFTAR BARANG")
    if not inventaris.daftar_barang:
        print("Belum ada data barang.")
        return

    for barang in inventaris.daftar_barang:
        dipinjam = inventaris.jumlah_dipinjam(barang.kode_barang)
        print(f"{barang.kode_barang} | {barang.nama} | {barang.kategori}")
        print(
            f"  Total: {barang.jumlah_total} | "
            f"Tersedia: {barang.jumlah_tersedia} | "
            f"Dipinjam: {dipinjam} | Rusak: {barang.jumlah_rusak}"
        )


def tampilkan_transaksi(inventaris):
    """Menampilkan transaksi aktif dan transaksi yang sudah selesai."""
    print("\nPEMINJAMAN AKTIF")
    transaksi_aktif = inventaris.daftar_transaksi_aktif()
    if not transaksi_aktif:
        print("Tidak ada peminjaman aktif.")
    else:
        for transaksi in transaksi_aktif:
            print(ringkasan_transaksi(transaksi))
            print("-" * 50)

    print("\nRIWAYAT PEMINJAMAN SELESAI")
    riwayat = inventaris.riwayat_peminjaman()
    if not riwayat:
        print("Belum ada peminjaman yang selesai.")
    else:
        for transaksi in riwayat:
            print(ringkasan_transaksi(transaksi))
            print("-" * 50)
