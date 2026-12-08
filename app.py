import os
import secrets
from datetime import date

from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFError, CSRFProtect

from barang import Barang
from pengguna import Anggota, Admin
from inventaris import Inventaris
from penyimpanan import DataMemori
from aturan_pengembalian import PengembalianBaik, PengembalianRusak, PengembalianHilang
from tampilan import ringkasan_transaksi
from validasi import baca_angka


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
CSRFProtect(app)
data = DataMemori()
aturan = [PengembalianBaik(), PengembalianRusak(), PengembalianHilang()]
inventaris = Inventaris(data, data, aturan)

inventaris.tambah_barang(Barang("B001", "Proyektor", "Elektronik", 2))
inventaris.tambah_barang(Barang("B002", "Mikrofon", "Audio", 4))
inventaris.tambah_pengguna(Anggota("A001", "Dina", "Divisi Acara"))
inventaris.tambah_pengguna(Anggota("A002", "Raka", "Divisi Perlengkapan"))
inventaris.tambah_pengguna(Admin("D001", "Admin Organisasi", "Pengelola Inventaris"))


def cari_transaksi(identitas):
    transaksi = inventaris.cari_transaksi(identitas)
    if transaksi is None:
        abort(404)
    return transaksi


def pilihan_pengguna():
    anggota = [p for p in inventaris.daftar_pengguna if isinstance(p, Anggota)]
    admin = [p for p in inventaris.daftar_pengguna if isinstance(p, Admin)]
    return anggota, admin


def baca_pilihan_barang():
    kode = request.form.getlist("kode_barang")
    jumlah = request.form.getlist("jumlah")
    if not kode or len(kode) != len(jumlah):
        raise ValueError("Daftar barang dan jumlah tidak sesuai.")
    pilihan = []
    for k, teks in zip(kode, jumlah):
        nilai = baca_angka(teks)
        if nilai is None or nilai < 0:
            raise ValueError("Jumlah harus bilangan bulat nol atau lebih.")
        if nilai > 0:
            pilihan.append((k, nilai))
    return pilihan


@app.route("/")
def beranda():
    return render_template(
        "beranda.html", judul="Beranda", menu="beranda", inventaris=inventaris,
        aktif=inventaris.daftar_transaksi_aktif(),
        jumlah_barang=len(inventaris.daftar_barang),
        jumlah_tersedia=sum(b.jumlah_tersedia for b in inventaris.daftar_barang),
        jumlah_rusak=sum(b.jumlah_rusak for b in inventaris.daftar_barang),
        jumlah_hilang=sum(b.jumlah_hilang for b in inventaris.daftar_barang),
    )


@app.route("/barang", methods=["GET", "POST"])
def halaman_barang():
    if request.method == "POST":
        try:
            barang = Barang(
                request.form.get("kode_barang", ""), request.form.get("nama", ""),
                request.form.get("kategori", ""), baca_angka(request.form.get("jumlah_total", "")),
            )
            berhasil, pesan = inventaris.tambah_barang(barang)
        except ValueError as kesalahan:
            berhasil, pesan = False, str(kesalahan)
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("halaman_barang"))
    pencarian = request.args.get("q", "").strip()
    daftar = [
        b for b in inventaris.daftar_barang
        if pencarian.lower() in (b.kode_barang + " " + b.nama).lower()
    ]
    return render_template(
        "barang.html", judul="Barang", menu="barang", daftar=daftar,
        inventaris=inventaris, pencarian=pencarian,
    )


@app.route("/barang/<kode>/ubah", methods=["GET", "POST"])
def ubah_barang(kode):
    barang = inventaris.cari_barang(kode)
    if barang is None:
        abort(404)
    if request.method == "POST":
        jumlah = baca_angka(request.form.get("jumlah_total", ""))
        if jumlah is None:
            berhasil, pesan = False, "Total harus bilangan bulat."
        else:
            berhasil, pesan = inventaris.perbarui_data_barang(
                kode, request.form.get("nama", ""), request.form.get("kategori", ""),
                jumlah, request.form.get("alasan", ""),
            )
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("halaman_barang"))
    return render_template("ubah_barang.html", judul="Koreksi barang", menu="barang", barang=barang)


@app.route("/pengguna", methods=["GET", "POST"])
def halaman_pengguna():
    if request.method == "POST":
        try:
            jenis = request.form.get("jenis", "")
            nilai = (
                request.form.get("id_pengguna", ""), request.form.get("nama", ""),
                request.form.get("keterangan", ""),
            )
            if jenis == "anggota":
                pengguna = Anggota(*nilai)
            elif jenis == "admin":
                pengguna = Admin(*nilai)
            else:
                raise ValueError("Pilih peran Anggota atau Admin.")
            berhasil, pesan = inventaris.tambah_pengguna(pengguna)
        except ValueError as kesalahan:
            berhasil, pesan = False, str(kesalahan)
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("halaman_pengguna"))
    anggota, admin = pilihan_pengguna()
    return render_template(
        "pengguna.html", judul="Pengguna", menu="pengguna", anggota=anggota, admin=admin
    )


@app.route("/pengguna/<identitas>/ubah", methods=["GET", "POST"])
def ubah_pengguna(identitas):
    pengguna = inventaris.cari_pengguna(identitas)
    if pengguna is None:
        abort(404)
    if request.method == "POST":
        berhasil, pesan = inventaris.perbarui_pengguna(
            identitas, request.form.get("id_pengguna", ""), request.form.get("nama", ""),
            request.form.get("keterangan", ""), request.form.get("alasan", ""),
        )
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("halaman_pengguna"))
    keterangan = pengguna.unit_organisasi if isinstance(pengguna, Anggota) else pengguna.jabatan
    return render_template(
        "ubah_pengguna.html", judul="Koreksi pengguna", menu="pengguna",
        pengguna=pengguna, keterangan=keterangan,
    )


def tampilkan_form_pinjam(transaksi=None):
    anggota, admin = pilihan_pengguna()
    nilai = {}
    if transaksi:
        nilai = {i.barang.kode_barang: i.jumlah for i in transaksi.rincian}
    if request.method == "POST":
        nilai = dict(zip(request.form.getlist("kode_barang"), request.form.getlist("jumlah")))
    return render_template(
        "peminjaman.html", judul="Koreksi transaksi" if transaksi else "Peminjaman",
        menu="peminjaman", transaksi=transaksi, anggota=anggota, admin=admin,
        daftar_barang=inventaris.daftar_barang, nilai=nilai, hari_ini=date.today().isoformat(),
    )


@app.route("/peminjaman", methods=["GET", "POST"])
def halaman_peminjaman():
    if request.method == "POST":
        identitas = request.form.get("id_transaksi", "")
        try:
            pilihan = baca_pilihan_barang()
            berhasil, pesan = inventaris.proses_peminjaman_banyak(
                identitas, request.form.get("id_anggota", ""), request.form.get("id_admin", ""),
                pilihan, request.form.get("tanggal_pinjam", ""), request.form.get("rencana_kembali", ""),
            )
        except ValueError as kesalahan:
            berhasil, pesan = False, str(kesalahan)
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("detail_transaksi", identitas=identitas.strip().upper()))
    return tampilkan_form_pinjam()


@app.route("/transaksi/<identitas>/ubah", methods=["GET", "POST"])
def ubah_transaksi(identitas):
    transaksi = cari_transaksi(identitas)
    if request.method == "POST":
        try:
            if baca_angka(request.form.get("versi")) != transaksi.versi:
                raise ValueError("Form sudah lama. Periksa data terbaru sebelum menyimpan lagi.")
            pilihan = baca_pilihan_barang()
            berhasil, pesan = inventaris.koreksi_peminjaman(
                identitas, request.form.get("id_anggota", ""), request.form.get("id_admin", ""),
                pilihan, request.form.get("tanggal_pinjam", ""),
                request.form.get("rencana_kembali", ""), request.form.get("alasan", ""),
            )
        except ValueError as kesalahan:
            berhasil, pesan = False, str(kesalahan)
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("detail_transaksi", identitas=transaksi.id_transaksi))
    return tampilkan_form_pinjam(transaksi)


@app.route("/pengembalian")
def halaman_pengembalian():
    identitas = request.args.get("id_transaksi", "").strip()
    if identitas:
        transaksi = inventaris.cari_transaksi(identitas)
        if transaksi:
            return redirect(url_for("proses_pengembalian", identitas=transaksi.id_transaksi))
        flash("Transaksi tidak ditemukan.", "gagal")
    return render_template(
        "pengembalian.html", judul="Pengembalian / kehilangan", menu="pengembalian",
        aktif=inventaris.daftar_transaksi_aktif(), identitas=identitas,
    )


@app.route("/pengembalian/<identitas>", methods=["GET", "POST"])
def proses_pengembalian(identitas):
    transaksi = cari_transaksi(identitas)
    if request.method == "POST":
        try:
            if baca_angka(request.form.get("versi")) != transaksi.versi:
                raise ValueError("Form sudah dipakai atau data berubah. Periksa sisa pinjaman terbaru.")
            kode = request.form.getlist("kode_barang")
            kondisi = inventaris.daftar_kondisi()
            if not kode or any(len(request.form.getlist("jumlah_" + k)) != len(kode) for k in kondisi):
                raise ValueError("Form penyelesaian tidak lengkap.")
            baris = []
            for n, k in enumerate(kode):
                hasil = {c: baca_angka(request.form.getlist("jumlah_" + c)[n]) for c in kondisi}
                baris.append({"kode_barang": k, "kondisi": hasil})
            berhasil, pesan = inventaris.proses_penyelesaian(
                identitas, request.form.get("tanggal_kembali", ""), baris,
                request.form.get("catatan", ""),
            )
        except ValueError as kesalahan:
            berhasil, pesan = False, str(kesalahan)
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("detail_transaksi", identitas=transaksi.id_transaksi))
    if transaksi.status != "aktif":
        if request.method == "GET":
            flash("Transaksi sudah selesai.", "gagal")
        return redirect(url_for("detail_transaksi", identitas=transaksi.id_transaksi))
    return render_template(
        "form_pengembalian.html", judul="Catat pengembalian / kehilangan", menu="pengembalian",
        transaksi=transaksi, kondisi=inventaris.daftar_kondisi(), hari_ini=date.today().isoformat(),
    )


@app.route("/transaksi")
def halaman_transaksi():
    status = request.args.get("status", "semua")
    pencarian = request.args.get("q", "").strip()
    if status not in ("semua", "aktif", "selesai"):
        status = "semua"
    daftar = []
    for transaksi in inventaris.daftar_transaksi_aktif() + inventaris.riwayat_peminjaman():
        teks = (
            transaksi.id_transaksi + " " + transaksi.anggota.id_pengguna + " " +
            transaksi.anggota.nama + " " + transaksi.ringkasan_barang + " " +
            " ".join(i.barang.kode_barang for i in transaksi.rincian)
        )
        if (status == "semua" or transaksi.status == status) and pencarian.lower() in teks.lower():
            daftar.append(transaksi)
    return render_template(
        "transaksi.html", judul="Transaksi", menu="transaksi",
        daftar=daftar, status=status, pencarian=pencarian,
    )


@app.route("/transaksi/<identitas>")
def detail_transaksi(identitas):
    transaksi = cari_transaksi(identitas)
    return render_template(
        "detail_transaksi.html", judul="Detail transaksi", menu="transaksi",
        transaksi=transaksi, ringkasan=ringkasan_transaksi(transaksi), inventaris=inventaris,
    )


@app.errorhandler(CSRFError)
def form_kedaluwarsa(kesalahan):
    return render_template(
        "kesalahan.html", judul="Form perlu dimuat ulang", menu="",
        pesan="Form kedaluwarsa atau token tidak sesuai. Buka ulang formulir dan kirim kembali.",
    ), 400


@app.errorhandler(404)
def tidak_ditemukan(kesalahan):
    return render_template(
        "kesalahan.html", judul="Data tidak ditemukan", menu="",
        pesan="Halaman atau data tidak ditemukan. Kembali ke menu.",
    ), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=False)
