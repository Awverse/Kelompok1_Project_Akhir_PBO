from kontrak import PembacaData, PenulisData


class DataMemori(PembacaData, PenulisData):

    def __init__(self):
        self.__barang = []
        self.__pengguna = []
        self.__transaksi = []

    def semua_barang(self):
        return self.__barang.copy()

    def semua_pengguna(self):
        return self.__pengguna.copy()

    def semua_transaksi(self):
        return self.__transaksi.copy()

    def tambah_barang(self, barang):
        self.__barang.append(barang)

    def tambah_pengguna(self, pengguna):
        self.__pengguna.append(pengguna)

    def tambah_transaksi(self, transaksi):
        self.__transaksi.append(transaksi)
