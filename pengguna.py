class Pengguna:
    def __init__(self, id_pengguna, nama):
        if not id_pengguna.strip() or not nama.strip():
            raise ValueError("ID pengguna dan nama wajib diisi.")
        self.__id_pengguna = id_pengguna.strip().upper()
        self.__nama = nama.strip()
        self.__riwayat_perubahan = []

    @property
    def id_pengguna(self):
        return self.__id_pengguna

    @property
    def nama(self):
        return self.__nama

    @property
    def riwayat_perubahan(self):
        return self.__riwayat_perubahan.copy()

    def _ubah_identitas(self, identitas, nama):
        if not isinstance(identitas, str) or not isinstance(nama, str):
            return False, "ID dan nama harus berupa teks."
        if not identitas.strip() or not nama.strip():
            return False, "ID dan nama wajib diisi."
        self.__id_pengguna = identitas.strip().upper()
        self.__nama = nama.strip()
        return True, "Identitas diperbarui."

    def catat_koreksi(self, sebelum, alasan):
        self.__riwayat_perubahan.append(
            f"Alasan: {alasan} | Sebelum: {sebelum} | Sesudah: {self.info_pengguna()}"
        )

    def info_pengguna(self):
        return f"{self.id_pengguna} | {self.nama}"


class Anggota(Pengguna):
    def __init__(self, id_pengguna, nama, unit_organisasi):
        super().__init__(id_pengguna, nama)
        self.__unit_organisasi = unit_organisasi.strip()

    @property
    def unit_organisasi(self):
        return self.__unit_organisasi

    def perbarui_data(self, identitas, nama, keterangan):
        if not isinstance(keterangan, str):
            return False, "Unit organisasi harus berupa teks."
        berhasil, pesan = self._ubah_identitas(identitas, nama)
        if berhasil:
            self.__unit_organisasi = keterangan.strip()
        return berhasil, pesan

    def info_pengguna(self):
        return f"{super().info_pengguna()} | Anggota | Unit: {self.unit_organisasi}"


class Admin(Pengguna):
    def __init__(self, id_pengguna, nama, jabatan):
        super().__init__(id_pengguna, nama)
        self.__jabatan = jabatan.strip()

    @property
    def jabatan(self):
        return self.__jabatan

    def perbarui_data(self, identitas, nama, keterangan):
        if not isinstance(keterangan, str):
            return False, "Jabatan harus berupa teks."
        berhasil, pesan = self._ubah_identitas(identitas, nama)
        if berhasil:
            self.__jabatan = keterangan.strip()
        return berhasil, pesan

    def info_pengguna(self):
        return f"{super().info_pengguna()} | Admin | Jabatan: {self.jabatan}"
