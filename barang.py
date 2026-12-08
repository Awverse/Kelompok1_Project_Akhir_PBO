class Barang:
    def __init__(self, kode_barang, nama, kategori, jumlah_total):
        if kode_barang.strip() == "" or nama.strip() == "" or kategori.strip() == "":
            raise ValueError("Kode, nama, dan kategori barang wajib diisi.")
        if type(jumlah_total) != int or jumlah_total < 0:
            raise ValueError("Jumlah awal harus bilangan bulat nol atau lebih.")

        self.__kode_barang = kode_barang.strip().upper()
        self.__nama = nama.strip()
        self.__kategori = kategori.strip()
        self.__jumlah_total = jumlah_total
        self.__jumlah_tersedia = jumlah_total
        self.__jumlah_rusak = 0
        self.__jumlah_hilang = 0
        self.__riwayat_perubahan = []

    @property
    def kode_barang(self):
        return self.__kode_barang

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai_baru):
        if nilai_baru.strip() == "":
            raise ValueError("Nama barang wajib diisi.")
        self.__nama = nilai_baru.strip()

    @property
    def kategori(self):
        return self.__kategori

    @kategori.setter
    def kategori(self, nilai_baru):
        if nilai_baru.strip() == "":
            raise ValueError("Kategori barang wajib diisi.")
        self.__kategori = nilai_baru.strip()

    @property
    def jumlah_total(self):
        return self.__jumlah_total

    @property
    def jumlah_tersedia(self):
        return self.__jumlah_tersedia

    @property
    def jumlah_rusak(self):
        return self.__jumlah_rusak

    def cek_ketersediaan(self, jumlah):
        return type(jumlah) == int and jumlah > 0 and jumlah <= self.__jumlah_tersedia

    def kurangi_stok(self, jumlah):
        if not self.cek_ketersediaan(jumlah):
            return False, "Jumlah peminjaman tidak valid atau stok tidak cukup."
        self.__jumlah_tersedia -= jumlah
        return True, "Stok tersedia berhasil dikurangi."

    def validasi_jumlah_kembali(self, jumlah):
        if type(jumlah) != int or jumlah <= 0:
            return False, "Jumlah pengembalian harus bilangan bulat positif."
        belum_kembali = self.__jumlah_total - self.__jumlah_tersedia - self.__jumlah_rusak - self.__jumlah_hilang
        if jumlah > belum_kembali:
            return False, "Jumlah pengembalian melebihi barang yang dipinjam."
        return True, "Jumlah pengembalian valid."

    def terima_kembali_baik(self, jumlah):
        berhasil, pesan = self.validasi_jumlah_kembali(jumlah)
        if not berhasil:
            return False, pesan
        self.__jumlah_tersedia += jumlah
        return True, "Jumlah barang berhasil diperbarui."

    def terima_kembali_rusak(self, jumlah):
        berhasil, pesan = self.validasi_jumlah_kembali(jumlah)
        if not berhasil:
            return False, pesan
        self.__jumlah_rusak += jumlah
        return True, "Jumlah barang berhasil diperbarui."

    @property
    def jumlah_hilang(self):
        return self.__jumlah_hilang

    @property
    def riwayat_perubahan(self):
        return self.__riwayat_perubahan.copy()

    def catat_hilang(self, jumlah):
        berhasil, pesan = self.validasi_jumlah_kembali(jumlah)
        if not berhasil:
            return False, pesan
        self.__jumlah_hilang += jumlah
        return True, "Kehilangan barang berhasil dicatat."

    def ubah_alokasi(self, jumlah_lama, jumlah_baru):
        """Mengganti jatah transaksi saat koreksi, bukan pengembalian fisik."""
        if type(jumlah_lama) != int or type(jumlah_baru) != int or min(jumlah_lama, jumlah_baru) < 0:
            return False, "Alokasi harus bilangan bulat nol atau lebih."
        dipinjam = self.__jumlah_total - self.__jumlah_tersedia - self.__jumlah_rusak - self.__jumlah_hilang
        if jumlah_lama > dipinjam:
            return False, "Alokasi lama melebihi jumlah yang dipinjam."
        tersedia_baru = self.__jumlah_tersedia + jumlah_lama - jumlah_baru
        if tersedia_baru < 0:
            return False, "Stok tidak cukup."
        self.__jumlah_tersedia = tersedia_baru
        return True, "Alokasi stok diperbarui."

    def validasi_total_baru(self, jumlah):
        if type(jumlah) != int or jumlah < 0:
            return False, "Total harus bilangan bulat nol atau lebih."
        tidak_tersedia = self.__jumlah_total - self.__jumlah_tersedia
        if jumlah < tidak_tersedia:
            return False, "Total tidak boleh kurang dari jumlah dipinjam, rusak, dan hilang."
        return True, "Total valid."

    def perbarui_total(self, jumlah):
        berhasil, pesan = self.validasi_total_baru(jumlah)
        if not berhasil:
            return False, pesan
        selisih = jumlah - self.__jumlah_total
        self.__jumlah_total = jumlah
        self.__jumlah_tersedia += selisih
        return True, "Total tercatat diperbarui."

    def catat_koreksi(self, sebelum, alasan):
        sesudah = f"{self.nama}, {self.kategori}, total {self.jumlah_total}"
        self.__riwayat_perubahan.append(
            f"Alasan: {alasan} | Sebelum: {sebelum} | Sesudah: {sesudah}"
        )

    def keadaan_stok(self):
        return (self.__jumlah_total, self.__jumlah_tersedia,
                self.__jumlah_rusak, self.__jumlah_hilang)

    def pulihkan_stok(self, keadaan):
        if len(keadaan) != 4 or any(type(n) != int or n < 0 for n in keadaan):
            raise ValueError("Cadangan stok tidak valid.")
        if sum(keadaan[1:]) > keadaan[0]:
            raise ValueError("Cadangan stok tidak seimbang.")
        self.__jumlah_total, self.__jumlah_tersedia, \
            self.__jumlah_rusak, self.__jumlah_hilang = keadaan
