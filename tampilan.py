def ringkasan_transaksi(transaksi):
    """Menampilkan ringkasan transaksi peminjaman barang."""

    anggota = transaksi.anggota
    admin = transaksi.admin
    barang = transaksi.barang

    ringkasan = f"""
==================================================
             RINGKASAN PEMINJAMAN
==================================================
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
==================================================
"""
    return ringkasan