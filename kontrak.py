from abc import ABC, abstractmethod

class PembacaData(ABC):
    @abstractmethod
    def semua_barang(self):
        pass

    @abstractmethod
    def semua_pengguna(self):
        pass

    @abstractmethod
    def semua_transaksi(self):
        pass


class PenulisData(ABC):
    @abstractmethod
    def tambah_barang(self, barang):
        pass

    @abstractmethod
    def tambah_pengguna(self, pengguna):
        pass

    @abstractmethod
    def tambah_transaksi(self, transaksi):
        pass


class AturanPengembalian(ABC):
    kode = ""

    @abstractmethod
    def terapkan(self, barang, jumlah):
        pass
