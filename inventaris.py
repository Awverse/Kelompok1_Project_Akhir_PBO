from barang import Barang
from pengguna import Anggota, Admin
from peminjaman import Peminjaman
from detail_peminjaman import DetailPeminjaman
from validasi import tanggal_valid
from kontrak import PembacaData, PenulisData, AturanPengembalian


class Inventaris:
    def __init__(self, pembaca, penulis, aturan_pengembalian):
        if not isinstance(pembaca, PembacaData) or not isinstance(penulis, PenulisData):
            raise ValueError("Penyimpanan harus memenuhi kontrak baca dan tulis.")
        self.__pembaca = pembaca
        self.__penulis = penulis
        self.__aturan = []
        for aturan in aturan_pengembalian:
            if not isinstance(aturan, AturanPengembalian):
                raise ValueError("Aturan harus memenuhi kontrak AturanPengembalian.")
            if not isinstance(aturan.kode, str) or not aturan.kode:
                raise ValueError("Kode aturan wajib diisi.")
            if aturan.kode != aturan.kode.strip().lower():
                raise ValueError("Kode aturan menggunakan huruf kecil tanpa spasi tepi.")
            if any(lama.kode == aturan.kode for lama in self.__aturan):
                raise ValueError("Kode aturan tidak boleh sama.")
            self.__aturan.append(aturan)
        if not self.__aturan:
            raise ValueError("Minimal satu aturan diperlukan.")

    @property
    def daftar_barang(self):
        return self.__pembaca.semua_barang()

    @property
    def daftar_pengguna(self):
        return self.__pembaca.semua_pengguna()

    def daftar_kondisi(self):
        return [aturan.kode for aturan in self.__aturan]

    def cari_aturan(self, kode):
        for aturan in self.__aturan:
            if aturan.kode == kode:
                return aturan
        return None

    def cari_barang(self, kode):
        for barang in self.daftar_barang:
            if barang.kode_barang == kode.strip().upper():
                return barang
        return None

    def cari_pengguna(self, identitas):
        for pengguna in self.daftar_pengguna:
            if pengguna.id_pengguna == identitas.strip().upper():
                return pengguna
        return None

    def cari_transaksi(self, identitas):
        for transaksi in self.__pembaca.semua_transaksi():
            if transaksi.id_transaksi == identitas.strip().upper():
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

    def perbarui_pengguna(self, id_lama, id_baru, nama, keterangan, alasan):
        pengguna = self.cari_pengguna(id_lama)
        if pengguna is None:
            return False, "Pengguna tidak ditemukan."
        if not alasan.strip():
            return False, "Alasan koreksi wajib diisi."
        lain = self.cari_pengguna(id_baru)
        if lain is not None and lain is not pengguna:
            return False, "ID baru sudah digunakan pengguna lain."
        sebelum = pengguna.info_pengguna()
        berhasil, pesan = pengguna.perbarui_data(id_baru, nama, keterangan)
        if berhasil:
            pengguna.catat_koreksi(sebelum, alasan.strip())
            return True, "Data pengguna berhasil dikoreksi."
        return False, pesan

    def perbarui_data_barang(self, kode, nama, kategori, jumlah_total=None, alasan=""):
        barang = self.cari_barang(kode)
        if barang is None:
            return False, "Barang tidak ditemukan."
        if not nama.strip() or not kategori.strip():
            return False, "Nama dan kategori wajib diisi."
        if jumlah_total is not None:
            if not alasan.strip():
                return False, "Alasan koreksi stok wajib diisi."
            berhasil, pesan = barang.validasi_total_baru(jumlah_total)
            if not berhasil:
                return False, pesan
        sebelum = f"{barang.nama}, {barang.kategori}, total {barang.jumlah_total}"
        if jumlah_total is not None:
            barang.perbarui_total(jumlah_total)
        barang.nama = nama
        barang.kategori = kategori
        barang.catat_koreksi(sebelum, alasan.strip() or "Koreksi identitas barang")
        return True, "Data barang berhasil diperbarui."

    def _data_peminjam(self, id_anggota, id_admin, tanggal, rencana):
        anggota = self.cari_pengguna(id_anggota)
        admin = self.cari_pengguna(id_admin)
        if not isinstance(anggota, Anggota):
            raise ValueError("Pilih ID anggota yang terdaftar.")
        if not isinstance(admin, Admin):
            raise ValueError("Pilih ID admin yang terdaftar.")
        if not tanggal_valid(tanggal) or not tanggal_valid(rencana):
            raise ValueError("Tanggal harus valid dengan format YYYY-MM-DD.")
        if rencana < tanggal:
            raise ValueError("Rencana kembali tidak boleh mendahului pinjam.")
        return anggota, admin

    def _buat_rincian(self, pilihan):
        if not isinstance(pilihan, (list, tuple)) or not pilihan:
            raise ValueError("Pilih minimal satu barang dengan jumlah positif.")
        rincian = []
        sudah = []
        for baris in pilihan:
            if not isinstance(baris, (list, tuple)) or len(baris) != 2:
                raise ValueError("Format rincian barang tidak valid.")
            kode, jumlah = baris
            if not isinstance(kode, str):
                raise ValueError("Kode barang harus berupa teks.")
            kode = kode.strip().upper()
            barang = self.cari_barang(kode)
            if barang is None:
                raise ValueError(f"Barang {kode} tidak ditemukan.")
            if kode in sudah:
                raise ValueError("Barang yang sama cukup dicatat satu baris.")
            rincian.append(DetailPeminjaman(barang, jumlah))
            sudah.append(kode)
        return rincian

    def proses_peminjaman_banyak(self, identitas, id_anggota, id_admin,
                                pilihan, tanggal, rencana):
        if not identitas.strip():
            return False, "ID transaksi wajib diisi."
        if self.cari_transaksi(identitas) is not None:
            return False, "ID transaksi sudah digunakan."
        try:
            anggota, admin = self._data_peminjam(id_anggota, id_admin, tanggal, rencana)
            rincian = self._buat_rincian(pilihan)
        except ValueError as kesalahan:
            return False, str(kesalahan)
        # Seluruh baris diperiksa sebelum stok barang mana pun diubah.
        for item in rincian:
            if not item.barang.cek_ketersediaan(item.jumlah):
                return False, f"Stok {item.barang.nama} tidak mencukupi."
        transaksi = Peminjaman(identitas, anggota, admin, rincian, tanggal, rencana)
        for item in rincian:
            item.barang.kurangi_stok(item.jumlah)
        self.__penulis.tambah_transaksi(transaksi)
        return True, "Peminjaman berhasil dicatat dalam satu transaksi."

    def proses_peminjaman(self, identitas, anggota, admin, kode, jumlah, tanggal, rencana):
        """Pemanggilan satu barang tetap dapat memakai nama method lama."""
        return self.proses_peminjaman_banyak(
            identitas, anggota, admin, [(kode, jumlah)], tanggal, rencana
        )

    def koreksi_peminjaman(self, identitas, id_anggota, id_admin,
                          pilihan, tanggal, rencana, alasan):
        transaksi = self.cari_transaksi(identitas)
        if transaksi is None:
            return False, "Transaksi tidak ditemukan."
        if not alasan.strip():
            return False, "Alasan koreksi wajib diisi."
        try:
            anggota, admin = self._data_peminjam(id_anggota, id_admin, tanggal, rencana)
            baru = self._buat_rincian(pilihan)
        except ValueError as kesalahan:
            return False, str(kesalahan)
        lama = transaksi.rincian
        if transaksi.ada_penyelesaian:
            lama_map = {i.barang.kode_barang: i.jumlah for i in lama}
            baru_map = {i.barang.kode_barang: i.jumlah for i in baru}
            if lama_map != baru_map or tanggal != transaksi.tanggal_pinjam:
                return False, "Barang, jumlah, dan tanggal pinjam terkunci setelah ada penyelesaian."
            if transaksi.status == "selesai" and rencana != transaksi.rencana_kembali:
                return False, "Rencana kembali transaksi selesai tidak dapat diubah."
            # Gunakan rincian lama agar catatan baik/rusak/hilang tidak terhapus.
            baru = lama
        else:
            for item in baru:
                dulu = transaksi.cari_detail(item.barang.kode_barang)
                jatah_lama = dulu.jumlah if dulu else 0
                if item.jumlah > item.barang.jumlah_tersedia + jatah_lama:
                    return False, f"Stok {item.barang.nama} tidak mencukupi untuk koreksi."
            semua = {i.barang.kode_barang: i.barang for i in lama + baru}
            for kode, barang in semua.items():
                dulu = transaksi.cari_detail(kode)
                jumlah_lama = dulu.jumlah if dulu else 0
                jumlah_baru = sum(i.jumlah for i in baru if i.barang is barang)
                barang.ubah_alokasi(jumlah_lama, jumlah_baru)
        transaksi.koreksi(anggota, admin, baru, tanggal, rencana, alasan.strip())
        return True, "Transaksi dikoreksi dan riwayat perubahan dicatat."

    def proses_penyelesaian(self, identitas, tanggal, baris, catatan=""):
        transaksi = self.cari_transaksi(identitas)
        if transaksi is None:
            return False, "Transaksi tidak ditemukan."
        berhasil, pesan = transaksi.validasi_penyelesaian(tanggal)
        if not berhasil:
            return False, pesan
        if not isinstance(baris, list) or not baris:
            return False, "Isi jumlah penyelesaian."
        rencana = []
        sudah = []
        total = 0
        for data in baris:
            if not isinstance(data, dict):
                return False, "Format penyelesaian tidak valid."
            kode = data.get("kode_barang", "")
            if not isinstance(kode, str):
                return False, "Kode barang tidak valid."
            kode = kode.strip().upper()
            item = transaksi.cari_detail(kode)
            if item is None or kode in sudah:
                return False, "Rincian tidak dikenal atau barang dicatat dua kali."
            sudah.append(kode)
            hasil = data.get("kondisi", {})
            if not isinstance(hasil, dict) or not hasil:
                return False, "Rincian kondisi tidak valid."
            jumlah = 0
            for kondisi, nilai in hasil.items():
                if self.cari_aturan(kondisi) is None:
                    return False, "Kondisi penyelesaian tidak dikenal."
                if type(nilai) != int or nilai < 0:
                    return False, "Jumlah tiap kondisi harus bilangan bulat nol atau lebih."
                jumlah += nilai
            if jumlah > item.sisa:
                return False, f"Jumlah penyelesaian {item.barang.nama} melebihi sisa pinjaman."
            if hasil.get("hilang", 0) > 0 and not catatan.strip():
                return False, "Catatan kehilangan wajib diisi."
            if jumlah:
                rencana.append((item, hasil.copy()))
                total += jumlah
        if total == 0:
            return False, "Isi minimal satu unit baik, rusak, atau hilang."
        # Simpan keadaan awal agar kegagalan satu aturan membatalkan seluruh proses.
        cadangan = [(item.barang, item.barang.keadaan_stok()) for item, hasil in rencana]
        try:
            for item, hasil in rencana:
                for kondisi, jumlah in hasil.items():
                    if jumlah:
                        berhasil, pesan = self.cari_aturan(kondisi).terapkan(item.barang, jumlah)
                        if not berhasil:
                            raise ValueError(pesan)
        except Exception:
            for barang, keadaan in cadangan:
                barang.pulihkan_stok(keadaan)
            return False, "Penyelesaian gagal. Stok dan transaksi tidak diubah."
        transaksi.catat_penyelesaian(tanggal, rencana, catatan.strip())
        if transaksi.status == "selesai":
            return True, "Seluruh barang sudah ditangani. Transaksi selesai."
        return True, "Penyelesaian sebagian dicatat. Transaksi masih aktif."

    def proses_pengembalian(self, identitas, tanggal, kondisi, catatan=""):
        """Cara singkat menyelesaikan semua sisa dengan satu kondisi."""
        transaksi = self.cari_transaksi(identitas)
        if transaksi is None:
            return False, "Transaksi tidak ditemukan."
        kondisi = kondisi.strip().lower()
        baris = [
            {"kode_barang": i.barang.kode_barang, "kondisi": {kondisi: i.sisa}}
            for i in transaksi.rincian if i.sisa > 0
        ]
        return self.proses_penyelesaian(identitas, tanggal, baris, catatan)

    def daftar_transaksi_aktif(self):
        return [t for t in self.__pembaca.semua_transaksi() if t.status == "aktif"]

    def riwayat_peminjaman(self):
        return [t for t in self.__pembaca.semua_transaksi() if t.status == "selesai"]

    def jumlah_dipinjam(self, kode_barang):
        jumlah = 0
        for transaksi in self.daftar_transaksi_aktif():
            for item in transaksi.rincian:
                if item.barang.kode_barang == kode_barang.strip().upper():
                    jumlah += item.sisa
        return jumlah
