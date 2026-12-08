from pengguna import Anggota, Admin


def menu_pengguna(inventaris):
    while True:
        print("\nMENU PENGGUNA")
        print("1. Tambah anggota")
        print("2. Tambah admin")
        print("3. Lihat semua pengguna")
        print("4. Koreksi pengguna")
        print("0. Kembali")
        pilihan = input("Pilihan: ").strip()

        if pilihan == "1":
            id_pengguna = input("ID anggota (0 untuk batal): ").strip().upper()
            if id_pengguna == "0":
                continue

            nama = input("Nama anggota: ").strip()
            unit = input("Unit organisasi (boleh kosong): ").strip()

            try:
                anggota = Anggota(id_pengguna, nama, unit)
            except ValueError as kesalahan:
                print(kesalahan)
                continue

            berhasil, pesan = inventaris.tambah_pengguna(anggota)
            print(pesan)

        elif pilihan == "2":
            id_pengguna = input("ID admin (0 untuk batal): ").strip().upper()
            if id_pengguna == "0":
                continue

            nama = input("Nama admin: ").strip()
            jabatan = input("Jabatan admin (boleh kosong): ").strip()

            try:
                admin = Admin(id_pengguna, nama, jabatan)
            except ValueError as kesalahan:
                print(kesalahan)
                continue

            berhasil, pesan = inventaris.tambah_pengguna(admin)
            print(pesan)

        elif pilihan == "3":
            print("\nDAFTAR PENGGUNA")
            if not inventaris.daftar_pengguna:
                print("Belum ada data pengguna.")
            else:
                for pengguna in inventaris.daftar_pengguna:
                    print(pengguna.info_pengguna())

        elif pilihan == "4":
            lama = input("ID pengguna yang dikoreksi: ").strip().upper()
            pengguna = inventaris.cari_pengguna(lama)
            if pengguna is None:
                print("Pengguna tidak ditemukan.")
                continue
            print(pengguna.info_pengguna())
            baru = input("ID baru (Enter untuk tetap): ").strip() or lama
            nama = input("Nama baru (Enter untuk tetap): ").strip() or pengguna.nama
            ket_lama = pengguna.unit_organisasi if isinstance(pengguna, Anggota) else pengguna.jabatan
            keterangan = input("Unit / jabatan baru (Enter untuk tetap): ").strip() or ket_lama
            alasan = input("Alasan koreksi: ").strip()
            print(inventaris.perbarui_pengguna(lama, baru, nama, keterangan, alasan)[1])
            for catatan in pengguna.riwayat_perubahan:
                print(catatan)

        elif pilihan == "0":
            return

        else:
            print("Pilihan tidak tersedia.")