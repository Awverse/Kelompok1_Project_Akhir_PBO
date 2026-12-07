import os
import secrets
from datetime import date

from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFError, CSRFProtect

from barang import Barang
from pengguna import Anggota, Admin
from inventaris import Inventaris
from penyimpanan import DataMemori
from aturan_pengembalian import PengembalianBaik, PengembalianRusak
from tampilan import ringkasan_transaksi
from validasi import baca_angka


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
CSRFProtect(app)

# Objek dibuat sekali saat server mulai, bukan setiap halaman dibuka.
data = DataMemori()
aturan = [PengembalianBaik(), PengembalianRusak()]
inventaris = Inventaris(data, data, aturan)

inventaris.tambah_barang(Barang("B001", "Proyektor", "Elektronik", 2))
inventaris.tambah_barang(Barang("B002", "Mikrofon", "Audio", 4))
inventaris.tambah_pengguna(Anggota("A001", "Dina", "Divisi Acara"))
inventaris.tambah_pengguna(Anggota("A002", "Raka", "Divisi Perlengkapan"))
inventaris.tambah_pengguna(Admin("D001", "Admin Organisasi", "Pengelola Inventaris"))


@app.route("/")
def beranda():
    jumlah_tersedia = 0
    jumlah_rusak = 0
    for barang in inventaris.daftar_barang:
        jumlah_tersedia += barang.jumlah_tersedia
        jumlah_rusak += barang.jumlah_rusak
    return render_template(
        "beranda.html", judul="Beranda", menu="beranda",
        jumlah_barang=len(inventaris.daftar_barang),
        jumlah_tersedia=jumlah_tersedia, jumlah_rusak=jumlah_rusak,
        aktif=inventaris.daftar_transaksi_aktif(),
    )


@app.route("/barang", methods=["GET", "POST"])
def halaman_barang():
    if request.method == "POST":
        jumlah = baca_angka(request.form.get("jumlah_total", ""))
        try:
            barang = Barang(
                request.form.get("kode_barang", ""),
                request.form.get("nama", ""),
                request.form.get("kategori", ""), jumlah,
            )
            berhasil, pesan = inventaris.tambah_barang(barang)
        except ValueError as kesalahan:
            berhasil, pesan = False, str(kesalahan)
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("halaman_barang"))

    pencarian = request.args.get("q", "").strip()
    daftar = []
    for barang in inventaris.daftar_barang:
        if pencarian.lower() in (barang.kode_barang + " " + barang.nama).lower():
            daftar.append(barang)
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
        berhasil, pesan = inventaris.perbarui_data_barang(
            kode, request.form.get("nama", ""), request.form.get("kategori", "")
        )
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("halaman_barang"))
    return render_template(
        "ubah_barang.html", judul="Ubah barang", menu="barang", barang=barang,
    )


@app.route("/pengguna", methods=["GET", "POST"])
def halaman_pengguna():
    if request.method == "POST":
        jenis = request.form.get("jenis", "")
        identitas = request.form.get("id_pengguna", "")
        nama = request.form.get("nama", "")
        keterangan = request.form.get("keterangan", "")
        try:
            if jenis == "anggota":
                pengguna = Anggota(identitas, nama, keterangan)
            elif jenis == "admin":
                pengguna = Admin(identitas, nama, keterangan)
            else:
                raise ValueError("Pilih peran Anggota atau Admin.")
            berhasil, pesan = inventaris.tambah_pengguna(pengguna)
        except ValueError as kesalahan:
            berhasil, pesan = False, str(kesalahan)
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("halaman_pengguna"))
    anggota = []
    admin = []
    for pengguna in inventaris.daftar_pengguna:
        if isinstance(pengguna, Anggota):
            anggota.append(pengguna)
        elif isinstance(pengguna, Admin):
            admin.append(pengguna)
    return render_template(
        "pengguna.html", judul="Pengguna", menu="pengguna", anggota=anggota, admin=admin,
    )


@app.route("/peminjaman", methods=["GET", "POST"])
def halaman_peminjaman():
    if request.method == "POST":
        identitas = request.form.get("id_transaksi", "")
        berhasil, pesan = inventaris.proses_peminjaman(
            identitas, request.form.get("id_anggota", ""),
            request.form.get("id_admin", ""), request.form.get("kode_barang", ""),
            baca_angka(request.form.get("jumlah", "")),
            request.form.get("tanggal_pinjam", ""), request.form.get("rencana_kembali", ""),
        )
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("detail_transaksi", identitas=identitas.strip().upper()))
    anggota = []
    admin = []
    for pengguna in inventaris.daftar_pengguna:
        if isinstance(pengguna, Anggota):
            anggota.append(pengguna)
        elif isinstance(pengguna, Admin):
            admin.append(pengguna)
    return render_template(
        "peminjaman.html", judul="Peminjaman", menu="peminjaman",
        anggota=anggota, admin=admin, daftar_barang=inventaris.daftar_barang,
        jumlah_dipinjam=inventaris.jumlah_dipinjam,
        hari_ini=date.today().isoformat(),
    )


@app.route("/pengembalian")
def halaman_pengembalian():
    identitas = request.args.get("id_transaksi", "").strip()
    if identitas:
        transaksi = inventaris.cari_transaksi(identitas)
        if transaksi is not None:
            return redirect(url_for("proses_pengembalian", identitas=transaksi.id_transaksi))
        flash("Transaksi tidak ditemukan.", "gagal")
    return render_template(
        "pengembalian.html", judul="Pengembalian", menu="pengembalian",
        aktif=inventaris.daftar_transaksi_aktif(), identitas=identitas,
    )


@app.route("/pengembalian/<identitas>", methods=["GET", "POST"])
def proses_pengembalian(identitas):
    transaksi = inventaris.cari_transaksi(identitas)
    if transaksi is None:
        abort(404)
    if request.method == "POST":
        berhasil, pesan = inventaris.proses_pengembalian(
            identitas, request.form.get("tanggal_kembali", ""), request.form.get("kondisi", ""),
        )
        flash(pesan, "sukses" if berhasil else "gagal")
        if berhasil:
            return redirect(url_for("detail_transaksi", identitas=transaksi.id_transaksi))
    if transaksi.status != "aktif":
        if request.method == "GET":
            flash("Transaksi sudah selesai dan tidak dapat dikembalikan lagi.", "gagal")
        return redirect(url_for("detail_transaksi", identitas=transaksi.id_transaksi))
    return render_template(
        "form_pengembalian.html", judul="Catat pengembalian", menu="pengembalian",
        transaksi=transaksi, kondisi=inventaris.daftar_kondisi(), hari_ini=date.today().isoformat(),
    )


@app.route("/transaksi")
def halaman_transaksi():
    status = request.args.get("status", "semua")
    pencarian = request.args.get("q", "").strip()
    if status not in ("semua", "aktif", "selesai"):
        status = "semua"
    semua = inventaris.daftar_transaksi_aktif() + inventaris.riwayat_peminjaman()
    daftar = []
    for transaksi in semua:
        teks = transaksi.id_transaksi + " " + transaksi.anggota.nama + " " + transaksi.barang.nama
        if status == "semua" or transaksi.status == status:
            if pencarian.lower() in teks.lower():
                daftar.append(transaksi)
    return render_template(
        "transaksi.html", judul="Transaksi", menu="transaksi", daftar=daftar,
        status=status, pencarian=pencarian,
    )


@app.route("/transaksi/<identitas>")
def detail_transaksi(identitas):
    transaksi = inventaris.cari_transaksi(identitas)
    if transaksi is None:
        abort(404)
    return render_template(
        "detail_transaksi.html", judul="Detail transaksi", menu="transaksi",
        transaksi=transaksi, ringkasan=ringkasan_transaksi(transaksi),
        tersedia=transaksi.barang.jumlah_tersedia,
        dipinjam=inventaris.jumlah_dipinjam(transaksi.barang.kode_barang),
    )


@app.errorhandler(CSRFError)
def form_kedaluwarsa(kesalahan):
    return render_template(
        "kesalahan.html", judul="Form perlu dimuat ulang", menu="",
        pesan="Form sudah kedaluwarsa atau tokennya tidak sesuai. Buka kembali halaman form lalu kirim ulang.",
    ), 400


@app.errorhandler(404)
def tidak_ditemukan(kesalahan):
    return render_template(
        "kesalahan.html", judul="Data tidak ditemukan", menu="",
        pesan="Halaman atau data yang dituju tidak ditemukan. Kembali ke menu untuk memilih data yang tersedia.",
    ), 404


if __name__ == "__main__":
    # Satu proses untuk demo. Restart server mengembalikan data contoh.
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=False)
