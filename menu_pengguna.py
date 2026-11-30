from pengguna import Anggota, Admin


def menu_pengguna(inventaris):
    while True:
        print("\nMENU PENGGUNA")
        print("1. Tambah anggota")
        print("2. Tambah admin")
        print("3. Lihat semua pengguna")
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

        elif pilihan == "0":
            return

        else:
            print("Pilihan tidak tersedia.")