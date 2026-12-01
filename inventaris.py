from barang import Barang
from pengguna import Anggota, Admin
from peminjaman import Peminjaman
from validasi import tanggal_valid
from kontrak import PembacaData, PenulisData, AturanPengembalian


class Inventaris:
    def __init__(self, pembaca, penulis, aturan_pengembalian):
        if not isinstance(pembaca, PembacaData):
            raise ValueError("Pembaca harus memenuhi kontrak PembacaData.")
        if not isinstance(penulis, PenulisData):
            raise ValueError("Penulis harus memenuhi kontrak PenulisData.")
        self.__pembaca = pembaca
        self.__penulis = penulis
        self.__aturan = []
        for aturan in aturan_pengembalian:
            if not isinstance(aturan, AturanPengembalian):
                raise ValueError("Aturan harus memenuhi kontrak AturanPengembalian.")
            if not isinstance(aturan.kode, str) or aturan.kode == "":
                raise ValueError("Kode aturan wajib diisi.")
            if aturan.kode != aturan.kode.strip().lower():
                raise ValueError("Kode aturan menggunakan huruf kecil tanpa spasi tepi.")
            for aturan_lama in self.__aturan:
                if aturan_lama.kode == aturan.kode:
                    raise ValueError("Kode aturan pengembalian tidak boleh sama.")
            self.__aturan.append(aturan)
        if not self.__aturan:
            raise ValueError("Minimal satu aturan pengembalian diperlukan.")

    @property
    def daftar_barang(self):
        return self.__pembaca.semua_barang()

    @property
    def daftar_pengguna(self):
        return self.__pembaca.semua_pengguna()

    def daftar_kondisi(self):
        hasil = []
        for aturan in self.__aturan:
            hasil.append(aturan.kode)
        return hasil

    def cari_aturan(self, kode):
        for aturan in self.__aturan:
            if aturan.kode == kode:
                return aturan
        return None

    def cari_barang(self, kode):
        for barang in self.__pembaca.semua_barang():
            if barang.kode_barang == kode.strip().upper():
                return barang
        return None

    def cari_pengguna(self, id_pengguna):
        for pengguna in self.__pembaca.semua_pengguna():
            if pengguna.id_pengguna == id_pengguna.strip().upper():
                return pengguna
        return None

    def cari_transaksi(self, id_transaksi):
        for transaksi in self.__pembaca.semua_transaksi():
            if transaksi.id_transaksi == id_transaksi.strip().upper():
                return transaksi
        return None

    def tambah_barang(self, barang):
        if not isinstance(barang, Barang):
            return False, "Data harus berupa objek Barang."
        if self.cari_barang(barang.kode_barang) is not None:
            return False, "Kode barang sudah digunakan."
        self.__penulis.tambah_barang(barang)
        return True, "Barang berhasil ditambahkan."

    def tambah_pengguna(self, pengguna):
        if not isinstance(pengguna, (Anggota, Admin)):
            return False, "Pengguna harus berupa Anggota atau Admin."
        if self.cari_pengguna(pengguna.id_pengguna) is not None:
            return False, "ID pengguna sudah digunakan."
        self.__penulis.tambah_pengguna(pengguna)
        return True, "Pengguna berhasil ditambahkan."

    def perbarui_data_barang(self, kode, nama, kategori):
        barang = self.cari_barang(kode)
        if barang is None:
            return False, "Barang tidak ditemukan."
        if nama.strip() == "" or kategori.strip() == "":
            return False, "Nama dan kategori barang wajib diisi."


        barang.nama = nama
        barang.kategori = kategori
        return True, "Identitas barang berhasil diperbarui."

    def proses_peminjaman(self, id_transaksi, id_anggota, id_admin,
                          kode_barang, jumlah, tanggal_pinjam, rencana_kembali):
        if id_transaksi.strip() == "":
            return False, "ID transaksi wajib diisi."
        if self.cari_transaksi(id_transaksi) is not None:
            return False, "ID transaksi sudah digunakan."

        anggota = self.cari_pengguna(id_anggota)
        admin = self.cari_pengguna(id_admin)
        barang = self.cari_barang(kode_barang)
        if not isinstance(anggota, Anggota):
            return False, "ID anggota tidak ditemukan atau perannya bukan Anggota."
        if not isinstance(admin, Admin):
            return False, "ID admin tidak ditemukan atau perannya bukan Admin."
        if barang is None:
            return False, "Kode barang tidak ditemukan."

        if not tanggal_valid(tanggal_pinjam) or not tanggal_valid(rencana_kembali):
            return False, "Tanggal harus valid dengan format YYYY-MM-DD."
        # String tanggal dapat dibandingkan karena formatnya sama dan lengkap.
        if rencana_kembali < tanggal_pinjam:
            return False, "Rencana kembali tidak boleh mendahului tanggal pinjam."
        if type(jumlah) != int or jumlah <= 0:
            return False, "Jumlah harus berupa bilangan bulat positif."
        if not barang.cek_ketersediaan(jumlah):
            return False, "Stok tersedia tidak mencukupi."

        transaksi = Peminjaman(id_transaksi, anggota, admin, barang, jumlah,
                               tanggal_pinjam, rencana_kembali)
        berhasil, pesan = barang.kurangi_stok(jumlah)
        if not berhasil:
            return False, pesan
        self.__penulis.tambah_transaksi(transaksi)
        return True, "Peminjaman berhasil dicatat."

    def proses_pengembalian(self, id_transaksi, tanggal_kembali, kondisi):
        transaksi = self.cari_transaksi(id_transaksi)
        if transaksi is None:
            return False, "Transaksi tidak ditemukan."
        kondisi = kondisi.strip().lower()
        berhasil, pesan = transaksi.validasi_penyelesaian(tanggal_kembali, kondisi)
        if not berhasil:
            return False, pesan
        aturan = self.cari_aturan(kondisi)
        if aturan is None:
            pilihan = " atau ".join(self.daftar_kondisi())
            return False, f"Kondisi hanya boleh {pilihan}."

        berhasil, pesan = aturan.terapkan(transaksi.barang, transaksi.jumlah)
        if not berhasil:
            return False, pesan
        berhasil, pesan = transaksi.selesaikan_transaksi(tanggal_kembali, kondisi)
        if not berhasil:
            return False, pesan
        return True, "Pengembalian berhasil dicatat."

    def daftar_transaksi_aktif(self):
        hasil = []
        for transaksi in self.__pembaca.semua_transaksi():
            if transaksi.status == "aktif":
                hasil.append(transaksi)
        return hasil

    def riwayat_peminjaman(self):
        hasil = []
        for transaksi in self.__pembaca.semua_transaksi():
            if transaksi.status == "selesai":
                hasil.append(transaksi)
        return hasil

    def jumlah_dipinjam(self, kode_barang):
        jumlah = 0
        for transaksi in self.__pembaca.semua_transaksi():
            if transaksi.status == "aktif" and transaksi.barang.kode_barang == kode_barang.strip().upper():
                jumlah += transaksi.jumlah
        return jumlah
