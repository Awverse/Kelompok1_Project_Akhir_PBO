from validasi import tanggal_valid


class Peminjaman:
    def __init__(self, id_transaksi, anggota, admin, barang, jumlah,
                 tanggal_pinjam, rencana_kembali):
        self.__id_transaksi = id_transaksi.strip().upper()
        self.__anggota = anggota
        self.__admin = admin
        self.__barang = barang
        self.__jumlah = jumlah
        self.__tanggal_pinjam = tanggal_pinjam
        self.__rencana_kembali = rencana_kembali
        self.__tanggal_kembali = ""
        self.__kondisi_pengembalian = ""
        self.__status = "aktif"

    @property
    def id_transaksi(self):
        return self.__id_transaksi

    @property
    def anggota(self):
        return self.__anggota

    @property
    def admin(self):
        return self.__admin

    @property
    def barang(self):
        return self.__barang

    @property
    def jumlah(self):
        return self.__jumlah

    @property
    def tanggal_pinjam(self):
        return self.__tanggal_pinjam

    @property
    def rencana_kembali(self):
        return self.__rencana_kembali

    @property
    def tanggal_kembali(self):
        return self.__tanggal_kembali

    @property
    def kondisi_pengembalian(self):
        return self.__kondisi_pengembalian

    @property
    def status(self):
        return self.__status

    def validasi_penyelesaian(self, tanggal, kondisi):
        if self.__status != "aktif":
            return False, "Transaksi sudah selesai dan tidak dapat dikembalikan lagi."
        if not tanggal_valid(tanggal):
            return False, "Tanggal kembali harus valid dengan format YYYY-MM-DD."
        if tanggal < self.__tanggal_pinjam:
            return False, "Tanggal kembali tidak boleh mendahului tanggal pinjam."
        if not isinstance(kondisi, str) or kondisi.strip() == "":
            return False, "Kondisi pengembalian wajib diisi."
        return True, "Data penyelesaian transaksi valid."

    def selesaikan_transaksi(self, tanggal, kondisi):
        berhasil, pesan = self.validasi_penyelesaian(tanggal, kondisi)
        if not berhasil:
            return False, pesan
        self.__tanggal_kembali = tanggal
        self.__kondisi_pengembalian = kondisi
        self.__status = "selesai"
        return True, "Transaksi berhasil diselesaikan."

