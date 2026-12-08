from validasi import tanggal_valid
from detail_peminjaman import DetailPeminjaman


class Peminjaman:
    """Identitas transaksi dicatat sekali untuk beberapa rincian barang."""

    def __init__(self, id_transaksi, anggota, admin, rincian,
                 tanggal_pinjam, rencana_kembali):
        if not id_transaksi.strip() or not rincian:
            raise ValueError("ID transaksi dan rincian wajib diisi.")
        if not all(isinstance(item, DetailPeminjaman) for item in rincian):
            raise ValueError("Rincian transaksi tidak valid.")
        self.__id_transaksi = id_transaksi.strip().upper()
        self.__anggota = anggota
        self.__admin = admin
        self.__rincian = rincian.copy()
        self.__tanggal_pinjam = tanggal_pinjam
        self.__rencana_kembali = rencana_kembali
        self.__tanggal_kembali = ""
        self.__tanggal_terakhir = ""
        self.__status = "aktif"
        self.__versi = 0
        self.__riwayat_perubahan = []
        self.__riwayat_penyelesaian = []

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
    def rincian(self):
        return self.__rincian.copy()

    @property
    def jumlah(self):
        return sum(item.jumlah for item in self.__rincian)

    @property
    def ringkasan_barang(self):
        return ", ".join(
            f"{item.barang.nama} x{item.jumlah}" for item in self.__rincian
        )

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
    def status(self):
        return self.__status

    @property
    def ada_penyelesaian(self):
        return bool(self.__riwayat_penyelesaian)

    @property
    def kondisi_pengembalian(self):
        hasil = []
        for item in self.__rincian:
            for kode, jumlah in item.hasil.items():
                if jumlah > 0 and kode not in hasil:
                    hasil.append(kode)
        return ", ".join(hasil)

    @property
    def riwayat_perubahan(self):
        return self.__riwayat_perubahan.copy()

    @property
    def riwayat_penyelesaian(self):
        return self.__riwayat_penyelesaian.copy()

    @property
    def versi(self):
        return self.__versi

    def cari_detail(self, kode):
        for item in self.__rincian:
            if item.barang.kode_barang == kode.strip().upper():
                return item
        return None

    def validasi_penyelesaian(self, tanggal):
        if self.__status != "aktif":
            return False, "Transaksi sudah selesai."
        if not tanggal_valid(tanggal):
            return False, "Tanggal penyelesaian harus valid (YYYY-MM-DD)."
        if tanggal < self.__tanggal_pinjam:
            return False, "Tanggal penyelesaian tidak boleh mendahului pinjam."
        if self.__tanggal_terakhir and tanggal < self.__tanggal_terakhir:
            return False, "Tanggal tidak boleh mendahului penyelesaian sebelumnya."
        return True, "Tanggal valid."

    def catat_penyelesaian(self, tanggal, baris, catatan):
        teks = []
        for item, hasil in baris:
            item.catat_penyelesaian(hasil)
            bagian = ", ".join(f"{k}: {j}" for k, j in hasil.items() if j > 0)
            teks.append(f"{item.barang.kode_barang} ({bagian})")
        self.__versi += 1
        self.__tanggal_terakhir = tanggal
        self.__riwayat_penyelesaian.append(
            f"{tanggal} | {' | '.join(teks)} | {catatan or '-'}"
        )
        if all(item.sisa == 0 for item in self.__rincian):
            self.__status = "selesai"
            self.__tanggal_kembali = tanggal

    def koreksi(self, anggota, admin, rincian, tanggal, rencana, alasan):
        sebelum = (
            f"{self.__anggota.id_pengguna}, admin {self.__admin.id_pengguna}, "
            f"{self.ringkasan_barang}, {self.__tanggal_pinjam}/{self.__rencana_kembali}"
        )
        self.__versi += 1
        self.__anggota = anggota
        self.__admin = admin
        self.__rincian = rincian.copy()
        self.__tanggal_pinjam = tanggal
        self.__rencana_kembali = rencana
        sesudah = (
            f"{anggota.id_pengguna}, admin {admin.id_pengguna}, "
            f"{self.ringkasan_barang}, {tanggal}/{rencana}"
        )
        self.__riwayat_perubahan.append(
            f"Alasan: {alasan} | Sebelum: {sebelum} | Sesudah: {sesudah}"
        )
