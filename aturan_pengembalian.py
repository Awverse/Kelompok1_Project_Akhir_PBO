from kontrak import AturanPengembalian


class PengembalianBaik(AturanPengembalian):
    kode = "baik"

    def terapkan(self, barang, jumlah):
        return barang.terima_kembali_baik(jumlah)


class PengembalianRusak(AturanPengembalian):
    kode = "rusak"

    def terapkan(self, barang, jumlah):
        return barang.terima_kembali_rusak(jumlah)


class PengembalianHilang(AturanPengembalian):
    kode = "hilang"

    def terapkan(self, barang, jumlah):
        return barang.catat_hilang(jumlah)
