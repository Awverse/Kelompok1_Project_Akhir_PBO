from tampilan import ringkasan_transaksi, tampilkan_barang
from validasi import baca_angka


def menu_pengembalian(inventaris):
    print("\nPENGEMBALIAN / KEHILANGAN")
    for transaksi in inventaris.daftar_transaksi_aktif():
        print(f"{transaksi.id_transaksi} | {transaksi.anggota.nama} | {transaksi.ringkasan_barang}")
    identitas = input("ID transaksi (0 batal): ").strip().upper()
    if identitas == "0":
        return
    transaksi = inventaris.cari_transaksi(identitas)
    if transaksi is None or transaksi.status != "aktif":
        print("Transaksi tidak ditemukan atau sudah selesai.")
        return
    print(ringkasan_transaksi(transaksi))
    tanggal = input("Tanggal pencatatan (YYYY-MM-DD): ").strip()
    baris = []
    for item in transaksi.rincian:
        print(f"{item.barang.kode_barang} - {item.barang.nama}, sisa {item.sisa}")
        hasil = {}
        for kondisi in inventaris.daftar_kondisi():
            teks = input(f"Jumlah {kondisi} (Enter = 0): ").strip()
            hasil[kondisi] = 0 if not teks else baca_angka(teks)
        baris.append({"kode_barang": item.barang.kode_barang, "kondisi": hasil})
    catatan = input("Catatan (wajib jika hilang): ").strip()
    berhasil, pesan = inventaris.proses_penyelesaian(identitas, tanggal, baris, catatan)
    print(pesan)
    if berhasil:
        print(ringkasan_transaksi(transaksi))
        tampilkan_barang(inventaris)
