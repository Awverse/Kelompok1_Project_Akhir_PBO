from barang import Barang


class DetailPeminjaman:
    """Satu jenis barang di dalam satu transaksi."""

    def __init__(self, barang, jumlah):
        if not isinstance(barang, Barang):
            raise ValueError("Rincian harus menggunakan objek Barang.")
        if type(jumlah) != int or jumlah <= 0:
            raise ValueError("Jumlah barang harus bilangan bulat positif.")
        self.__barang = barang
        self.__jumlah = jumlah
        self.__hasil = {}

    @property
    def barang(self):
        return self.__barang

    @property
    def jumlah(self):
        return self.__jumlah

    @property
    def hasil(self):
        return self.__hasil.copy()

    @property
    def sisa(self):
        return self.__jumlah - sum(self.__hasil.values())

    def catat_penyelesaian(self, hasil):
        if any(type(j) != int or j < 0 for j in hasil.values()) or sum(hasil.values()) > self.sisa:
            raise ValueError("Jumlah penyelesaian melebihi sisa atau tidak valid.")
        for kondisi, jumlah in hasil.items():
            self.__hasil[kondisi] = self.__hasil.get(kondisi, 0) + jumlah
