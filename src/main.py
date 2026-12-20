"""Keuangan Keluarga - aplikasi pencatat & penghitung keuangan keluarga.

Dibuat dengan Python + Flet. Bisa dijalankan di komputer (VS Code) dan
dibuat menjadi aplikasi Android (APK) yang bisa dibagikan.
"""
from datetime import date, datetime, timedelta

import flet as ft

from data import (NAMA_BULAN, Keuangan, hari_ini_teks, parse_tanggal, parse_uang, rp,
                  rp_singkat, tampil_tanggal, tanggal_panjang)
from tema import (BIRU, GRADIEN_UTAMA, HIJAU, IKON_JENIS, LABEL_JENIS, MERAH, ORANYE, PRIMER,
                  PUTIH, TIPS, UNGU, WARNA_JENIS, gaya_kategori, gradien)

W = ft.FontWeight
TENGAH = ft.alignment.center
JUDUL_LAYAR = {"utang": ("Hutang & Piutang", "Pinjaman, cicilan, dan tagihan"),
               "laporan": ("Laporan", "Ringkasan bulanan dan tahunan"),
               "dompet": ("Dompet", "Tunai, rekening bank, e-wallet"),
               "anggota": ("Anggota Keluarga", "Siapa saja yang mengeluarkan uang"),
               "kategori": ("Kategori", "Atur kategori pemasukan & pengeluaran"),
               "cadangan": ("Cadangan & Data", "Amankan dan pindahkan data Anda"),
               "pengaturan": ("Pengaturan", "Tampilan dan keamanan"),
               "tentang": ("Tentang", "Keuangan Keluarga")}


def main(page: ft.Page):
    kk = Keuangan()
    hari = date.today()
    s = {"tab": 0, "layar": None, "y": hari.year, "m": hari.month, "filter": "semua",
         "cari": "", "sembunyi": False}

    page.title = "Keuangan Keluarga"
    page.padding = 0
    page.spacing = 0
    page.theme = ft.Theme(color_scheme_seed=PRIMER, use_material3=True)
    page.theme_mode = ft.ThemeMode.DARK if kk.d["pengaturan"]["gelap"] else ft.ThemeMode.LIGHT

    body = ft.Column(scroll=ft.ScrollMode.AUTO, spacing=0, expand=True,
                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    # ============================================================ GAYA DASAR
    def gelap():
        return page.theme_mode == ft.ThemeMode.DARK

    def bg_halaman():
        return "#0E1514" if gelap() else "#F1F6F5"

    def bg_kartu():
        return "#18211F" if gelap() else PUTIH

    def redup():
        return "#9DB2AD" if gelap() else "#5E736F"

    def buram(warna, a):
        return ft.Colors.with_opacity(a, warna)

    def tx(teks, size=14, tebal=False, warna=None, **kw):
        return ft.Text(teks, size=size, weight=W.BOLD if tebal else None, color=warna, **kw)

    def pad_h(c, h=16, v=0):
        return ft.Container(content=c, padding=ft.padding.symmetric(horizontal=h, vertical=v))

    def isi(*kontrol):
        """Wadah isi halaman (di bawah header): jarak samping + ruang untuk tombol Catat."""
        return ft.Container(
            padding=ft.padding.only(left=16, right=16, top=16, bottom=100),
            content=ft.Column(list(kontrol), spacing=14, horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    def kartu(konten, padding=16, gradien=None, klik=None, radius=22):
        return ft.Container(
            content=konten, padding=padding, border_radius=radius, gradient=gradien,
            bgcolor=None if gradien else bg_kartu(), on_click=klik, ink=bool(klik),
            shadow=None if gelap() else ft.BoxShadow(
                blur_radius=16, color=buram(ft.Colors.BLACK, 0.07), offset=ft.Offset(0, 5)),
            animate=ft.Animation(250, ft.AnimationCurve.EASE_OUT))

    def lingkaran_ikon(ikon, warna, ukuran=44):
        return ft.Container(width=ukuran, height=ukuran, border_radius=ukuran * 0.34,
                            bgcolor=buram(warna, 0.15), alignment=TENGAH,
                            content=ft.Icon(ikon, color=warna, size=ukuran * 0.5))

    def bar(rasio, warna, tinggi=10):
        rasio = max(0.0, min(rasio, 1.0))
        bagian = []
        if rasio > 0:
            bagian.append(ft.Container(bgcolor=warna, border_radius=tinggi / 2,
                                       expand=max(1, int(rasio * 100))))
        if rasio < 1:
            bagian.append(ft.Container(expand=max(1, int((1 - rasio) * 100))))
        return ft.Container(height=tinggi, border_radius=tinggi / 2, bgcolor=buram(warna, 0.16),
                            clip_behavior=ft.ClipBehavior.HARD_EDGE,
                            content=ft.Row(bagian, spacing=0))

    def label_status(teks, warna):
        return ft.Container(content=tx(teks, 11, True, warna), border_radius=20,
                            padding=ft.padding.symmetric(horizontal=10, vertical=3), bgcolor=buram(warna, 0.14))

    def pil(teks, aktif, warna, klik, ikon=None):
        isi_pil = ([ft.Icon(ikon, size=16, color=PUTIH if aktif else warna)] if ikon else []) + [
            tx(teks, 12, True, PUTIH if aktif else None)]
        return ft.Container(
            content=ft.Row(isi_pil, spacing=6, tight=True), on_click=klik, ink=True, border_radius=20,
            padding=ft.padding.symmetric(horizontal=12, vertical=8),
            bgcolor=warna if aktif else buram(warna, 0.10),
            border=ft.border.all(1, warna if aktif else buram(warna, 0.30)))

    def tombol(label, ikon=None, klik=None, warna=PRIMER, garis=False, tonal=False):
        gaya = ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=14),
            padding=ft.padding.symmetric(horizontal=18, vertical=14),
            bgcolor=None if garis else (buram(warna, 0.15) if tonal else warna),
            color=warna if (garis or tonal) else PUTIH,
            side=ft.BorderSide(1.2, warna) if garis else None)
        kelas = ft.OutlinedButton if garis else ft.FilledButton
        return kelas(label, icon=ikon, on_click=klik, style=gaya)

    def kosong(emoji, judul_k, keterangan, label=None, aksi=None):
        isi_k = [tx(emoji, 54), tx(judul_k, 16, True), tx(keterangan, 13, warna=redup(), text_align=ft.TextAlign.CENTER)]
        if label:
            isi_k.append(tombol(label, ft.Icons.ADD, lambda e: aksi()))
        return kartu(ft.Column(isi_k, spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                     padding=ft.padding.symmetric(horizontal=20, vertical=26))

    def info(pesan):
        page.open(ft.SnackBar(content=tx(pesan, 13, warna=PUTIH), behavior=ft.SnackBarBehavior.FLOATING,
                              shape=ft.RoundedRectangleBorder(radius=14)))

    def angka_tampil(nilai):
        return "Rp ••••••" if s["sembunyi"] else rp(nilai)

    # ---- isian formulir
    def isian(label, nilai="", **kw):
        return ft.TextField(label=label, value=nilai, border_radius=14, filled=True,
                            border_color=ft.Colors.TRANSPARENT, focused_border_color=PRIMER, **kw)

    def isian_uang(label, nilai=""):
        return isian(label, str(nilai) if nilai != "" else "", prefix_text="Rp ",
                     keyboard_type=ft.KeyboardType.NUMBER)

    def isian_tgl(label="Tanggal (HH-BB-TTTT)", iso=None):
        return isian(label, tampil_tanggal(iso).replace("/", "-") if iso else hari_ini_teks())

    def pilihan(label, opsi, nilai=None, **kw):
        o = [ft.dropdown.Option(key=x[0], text=x[1]) if isinstance(x, tuple) else ft.dropdown.Option(x)
             for x in opsi]
        return ft.Dropdown(label=label, options=o, value=nilai, border_radius=14, filled=True,
                           border_color=ft.Colors.TRANSPARENT, **kw)

    def opsi_dompet():
        return [(w["id"], f"{w['nama']}  ({rp(kk.saldo_dompet(w['id']))})") for w in kk.d["dompet"]]

    def konfirmasi(pesan, aksi, label="Ya, lanjut", warna=PRIMER):
        def ya(e):
            page.close(dlg)
            aksi()
        dlg = ft.AlertDialog(
            shape=ft.RoundedRectangleBorder(radius=24), title=tx("Konfirmasi", 18, True),
            content=tx(pesan, 14),
            actions=[ft.TextButton("Batal", on_click=lambda e: page.close(dlg)),
                     ft.FilledButton(label, on_click=ya, style=ft.ButtonStyle(bgcolor=warna, color=PUTIH))])
        page.open(dlg)

    def lebar_dialog():
        return int(min(420, (page.width or 420) - 24 - 40))

    def form(judul_dlg, kontrol, simpan_fn, label="Simpan", hapus_fn=None, hapus_pesan="",
             ikon=ft.Icons.EDIT_NOTE, warna=PRIMER):
        """Dialog isian. simpan_fn boleh melempar ValueError -> tampil sebagai pesan merah."""
        pesan = tx("", 12, warna=MERAH)

        def ok(e):
            try:
                simpan_fn()
            except ValueError as ex:
                pesan.value = str(ex)
                page.update()
                return
            page.close(dlg)
            refresh()

        def hapus(e):
            def lakukan():
                hapus_fn()
                page.close(dlg)
                refresh()
            konfirmasi(hapus_pesan or "Hapus data ini?", lakukan, "Ya, hapus", MERAH)

        aksi = [ft.TextButton("Batal", on_click=lambda e: page.close(dlg)),
                ft.FilledButton(label, on_click=ok, style=ft.ButtonStyle(
                    bgcolor=warna, color=PUTIH, shape=ft.RoundedRectangleBorder(radius=12)))]
        if hapus_fn:
            aksi.insert(0, ft.TextButton("Hapus", style=ft.ButtonStyle(color=MERAH), on_click=hapus))
        dlg = ft.AlertDialog(
            modal=True, shape=ft.RoundedRectangleBorder(radius=26),
            inset_padding=ft.padding.symmetric(horizontal=12, vertical=24),
            content_padding=ft.padding.symmetric(horizontal=16, vertical=6),
            title=ft.Row([lingkaran_ikon(ikon, warna, 38), tx(judul_dlg, 17, True)], spacing=10),
            content=ft.Container(width=lebar_dialog(), content=ft.Column(
                [*kontrol, pesan], tight=True, scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH, spacing=12)),
            actions=aksi, actions_alignment=ft.MainAxisAlignment.END)
        page.open(dlg)

    def grid_kategori(daftar_fn, st, jenis_fn, sesudah=None):
        """Kotak pilihan kategori berwarna. Mengembalikan (kontrol, fungsi_render)."""
        baris = ft.Row(wrap=True, spacing=8, run_spacing=8)

        def render():
            baris.controls = []
            for k in daftar_fn():
                ikon, warna = gaya_kategori(k)
                baris.controls.append(pil(k, st["kat"] == k, warna, lambda e, k=k: pilih(k), ikon))

        def pilih(k):
            st["kat"] = k
            render()
            if sesudah:
                sesudah()
            page.update()
        render()
        return baris, render

    # ============================================================ KOMPONEN HALAMAN
    def header(judul_h, sub="", kiri=None, kanan=None, bawah=None):
        atas = ft.Row(
            ([kiri] if kiri else []) + [ft.Column([
                tx(judul_h, 22, True, PUTIH),
                tx(sub, 12, warna=buram(PUTIH, 0.82)) if sub else ft.Container(height=0)],
                spacing=0, expand=True)] + ([kanan] if kanan else []),
            vertical_alignment=ft.CrossAxisAlignment.CENTER)
        konten = ft.Column([atas] + ([bawah] if bawah else []), spacing=12)
        susun = ft.Stack([
            ft.Container(width=170, height=170, border_radius=85, bgcolor=buram(PUTIH, 0.08), right=-50, top=-70),
            ft.Container(width=110, height=110, border_radius=55, bgcolor=buram(PUTIH, 0.06), left=-35, bottom=-40),
            ft.Container(content=konten, padding=ft.padding.only(left=18, right=18, top=16, bottom=26))])
        return ft.Container(content=susun, gradient=GRADIEN_UTAMA, clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                            border_radius=ft.border_radius.only(bottom_left=32, bottom_right=32))

    def nav_bulan():
        def geser(d):
            m, y = s["m"] + d, s["y"]
            if m == 0:
                m, y = 12, y - 1
            if m == 13:
                m, y = 1, y + 1
            s["m"], s["y"] = m, y
            refresh()

        def sekarang(e):
            s["m"], s["y"] = hari.month, hari.year
            refresh()
        return ft.Container(
            bgcolor=buram(PUTIH, 0.17), border_radius=24, padding=ft.padding.symmetric(horizontal=2),
            content=ft.Row([
                ft.IconButton(ft.Icons.CHEVRON_LEFT, icon_color=PUTIH, on_click=lambda e: geser(-1)),
                ft.Container(on_click=sekarang, tooltip="Ketuk untuk kembali ke bulan ini", content=tx(
                    f"{NAMA_BULAN[s['m'] - 1]} {s['y']}", 15, True, PUTIH)),
                ft.IconButton(ft.Icons.CHEVRON_RIGHT, icon_color=PUTIH, on_click=lambda e: geser(1))],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN))

    def mini_ringkas(label, nilai, ikon):
        return ft.Container(
            expand=1, bgcolor=buram(PUTIH, 0.16), border_radius=16, padding=12,
            content=ft.Row([ft.Icon(ikon, color=PUTIH, size=20), ft.Column([
                tx(label, 11, warna=buram(PUTIH, 0.85)), tx(angka_tampil(nilai), 13, True, PUTIH)],
                spacing=0, expand=True)], spacing=8))

    def aksi_cepat(ikon, label, warna, fungsi):
        return ft.Container(on_click=lambda e: fungsi(), ink=True, border_radius=16,
                            padding=ft.padding.symmetric(horizontal=6, vertical=4),
                            content=ft.Column([lingkaran_ikon(ikon, warna, 54), tx(label, 11, True)],
                                              spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER))

    def buka_layar(nama):
        s["layar"] = nama
        refresh()

    def ke_tab(i):
        s["tab"], s["layar"] = i, None
        page.navigation_bar.selected_index = i
        refresh()

    # ============================================================ TRANSAKSI
    def form_transaksi(t=None, jenis_awal="keluar"):
        st = {"jenis": t["jenis"] if t else jenis_awal,
              "kat": t["kategori"] if (t and t["jenis"] != "transfer") else None}
        jenis_baris = ft.Row(spacing=8)
        jumlah = isian("Jumlah", str(t["jumlah"]) if t else "", prefix_text="Rp ", text_size=24,
                       keyboard_type=ft.KeyboardType.NUMBER, text_style=ft.TextStyle(weight=W.BOLD))
        cepat = ft.Row(wrap=True, spacing=6, run_spacing=6)
        tgl = isian_tgl(iso=t["tanggal"] if t else None)
        tgl_cepat = ft.Row(spacing=6)
        dompet = pilihan("Dompet", opsi_dompet(), t["dompet"] if t else kk.d["dompet"][0]["id"])
        tujuan = pilihan("Ke dompet", opsi_dompet(), t.get("tujuan") if t else None)
        anggota = pilihan("Anggota (opsional)", [("-", "(tidak dipilih)")] + kk.d["anggota"],
                          (t.get("anggota") or "-") if t else "-")
        catatan = isian("Catatan (opsional)", t["catatan"] if t else "")
        label_kat = tx("Kategori", 12, True, warna=redup())
        kat_grid, kat_render = grid_kategori(lambda: kk.daftar_kategori(st["jenis"]), st, lambda: st["jenis"])

        def tambah_jumlah(x):
            try:
                sekarang = parse_uang(jumlah.value or "0", boleh_nol=True)
            except ValueError:
                sekarang = 0
            jumlah.value = str(sekarang + x)
            page.update()

        cepat.controls = [pil(f"+{rp_singkat(x)}", False, PRIMER, lambda e, x=x: tambah_jumlah(x))
                          for x in (10000, 20000, 50000, 100000, 500000)]

        def set_tgl(d):
            tgl.value = d.strftime("%d-%m-%Y")
            page.update()
        tgl_cepat.controls = [pil("Hari ini", False, BIRU, lambda e: set_tgl(date.today()), ft.Icons.TODAY),
                              pil("Kemarin", False, BIRU, lambda e: set_tgl(date.today() - timedelta(days=1)),
                                  ft.Icons.HISTORY)]

        def render(update=True):
            jenis_baris.controls = [
                pil(LABEL_JENIS[j], st["jenis"] == j, WARNA_JENIS[j], lambda e, j=j: pilih_jenis(j), IKON_JENIS[j])
                for j in ("keluar", "masuk", "transfer")]
            transfer = st["jenis"] == "transfer"
            kat_render()
            label_kat.visible = kat_grid.visible = anggota.visible = not transfer
            tujuan.visible = transfer
            dompet.label = "Dari dompet" if transfer else "Dompet"
            if update:
                page.update()

        def pilih_jenis(j):
            if st["jenis"] != j:
                st["jenis"], st["kat"] = j, None
            render()
        render(update=False)

        def simpan():
            a = anggota.value
            args = dict(jenis=st["jenis"], tanggal=parse_tanggal(tgl.value), jumlah=parse_uang(jumlah.value),
                        dompet_id=dompet.value, kategori=st["kat"] or "",
                        anggota="" if a in (None, "-") else a, catatan=catatan.value or "", tujuan=tujuan.value)
            if t:
                kk.ubah_transaksi(t["id"], **args)
            else:
                kk.tambah_transaksi(**args)
            info("Transaksi disimpan ✔")

        form("Ubah transaksi" if t else "Catat transaksi",
             [jenis_baris, jumlah, cepat, label_kat, kat_grid, tgl, tgl_cepat, dompet, tujuan, anggota, catatan],
             simpan, ikon=ft.Icons.RECEIPT_LONG, warna=WARNA_JENIS[st["jenis"]],
             hapus_fn=(lambda: kk.hapus_transaksi(t["id"])) if t else None,
             hapus_pesan="Hapus transaksi ini?")

    def baris_transaksi(trx):
        ikon, warna = gaya_kategori(trx["kategori"])
        tanda = {"masuk": "+", "keluar": "-", "transfer": ""}[trx["jenis"]]
        warna_jml = WARNA_JENIS[trx["jenis"]]
        sub = [kk.nama_dompet(trx["dompet"]) + (f" → {kk.nama_dompet(trx.get('tujuan'))}" if trx["jenis"] == "transfer" else "")]
        if trx.get("anggota"):
            sub.append(trx["anggota"])
        kolom = [tx(trx["kategori"], 14, True), tx(" • ".join(sub), 12, warna=redup())]
        if trx.get("catatan"):
            kolom.append(tx(trx["catatan"], 12, warna=redup(), italic=True, max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS))
        return ft.Container(
            on_click=lambda e: form_transaksi(trx), ink=True, border_radius=16,
            padding=ft.padding.symmetric(horizontal=12, vertical=10),
            content=ft.Row([lingkaran_ikon(ikon, warna), ft.Column(kolom, spacing=1, expand=True),
                            tx(f"{tanda}{rp(trx['jumlah'])}", 13, True, warna_jml)], spacing=12))

    def daftar_berkelompok(data):
        if not data:
            return [kosong("🧾", "Belum ada transaksi", "Tekan tombol Catat untuk mulai mencatat uang masuk dan keluar.",
                           "Catat transaksi", lambda: form_transaksi())]
        grup = {}
        for trx in data:
            grup.setdefault(trx["tanggal"], []).append(trx)
        keluar = []
        for tgl, items in grup.items():
            net = sum(x["jumlah"] if x["jenis"] == "masuk" else -x["jumlah"] if x["jenis"] == "keluar" else 0
                      for x in items)
            keluar.append(ft.Row([tx(tanggal_panjang(tgl), 12, True, redup()),
                                  tx(("+" if net > 0 else "") + rp(net) if net else "", 12, True,
                                     HIJAU if net > 0 else MERAH)],
                                 alignment=ft.MainAxisAlignment.SPACE_BETWEEN))
            keluar.append(kartu(ft.Column([baris_transaksi(x) for x in items], spacing=0),
                                padding=ft.padding.symmetric(vertical=4, horizontal=2)))
        return keluar

    def view_transaksi():
        r = kk.ringkasan(s["y"], s["m"])
        daftar = ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        ket = tx("", 12, warna=redup())

        def isi_daftar(update=True):
            jf = None if s["filter"] == "semua" else s["filter"]
            data = kk.transaksi_bulan(s["y"], s["m"], jf)
            q = s["cari"].lower().strip()
            if q:
                data = [x for x in data if q in (x["kategori"] + x.get("catatan", "") + x.get("anggota", "")).lower()]
            daftar.controls = daftar_berkelompok(data)
            ket.value = f"{len(data)} transaksi"
            if update:
                page.update()

        def pilih(f):
            s["filter"] = f
            refresh()

        def cari(e):
            s["cari"] = e.control.value or ""
            isi_daftar()
        isi_daftar(update=False)
        head = header("Transaksi", "Riwayat uang masuk dan keluar", bawah=ft.Column([
            nav_bulan(), ft.Row([mini_ringkas("Masuk", r["masuk"], ft.Icons.TRENDING_UP),
                                 mini_ringkas("Keluar", r["keluar"], ft.Icons.TRENDING_DOWN)], spacing=10)],
            spacing=10))
        filt = ft.Row([pil("Semua", s["filter"] == "semua", PRIMER, lambda e: pilih("semua")),
                       pil("Masuk", s["filter"] == "masuk", HIJAU, lambda e: pilih("masuk")),
                       pil("Keluar", s["filter"] == "keluar", MERAH, lambda e: pilih("keluar"))], spacing=8)
        return [head, isi(filt, isian("Cari kategori, catatan, atau anggota", s["cari"],
                                      prefix_icon=ft.Icons.SEARCH, on_change=cari), ket, daftar)]

    # ============================================================ BERANDA
    def langkah_awal():
        langkah = [
            ("Atur saldo awal dompet", any(w["saldo_awal"] > 0 for w in kk.d["dompet"]) or bool(kk.d["transaksi"]),
             lambda: buka_layar("dompet")),
            ("Tambahkan anggota keluarga", kk.d["anggota"] != ["Ayah", "Ibu"], lambda: buka_layar("anggota")),
            ("Catat transaksi pertama", bool(kk.d["transaksi"]), lambda: form_transaksi()),
            ("Buat anggaran bulanan", bool(kk.d["anggaran"]), lambda: ke_tab(2))]
        if all(x[1] for x in langkah) or len(kk.d["transaksi"]) > 15:
            return None
        baris = []
        for nama, selesai, aksi in langkah:
            baris.append(ft.Container(
                on_click=(lambda e, a=aksi: a()), ink=True, border_radius=12, padding=ft.padding.symmetric(vertical=6, horizontal=4),
                content=ft.Row([ft.Icon(ft.Icons.CHECK_CIRCLE if selesai else ft.Icons.RADIO_BUTTON_UNCHECKED,
                                        color=HIJAU if selesai else redup(), size=22),
                                tx(nama, 14, not selesai, redup() if selesai else None, expand=True),
                                ft.Icon(ft.Icons.CHEVRON_RIGHT, size=18, color=redup())], spacing=10)))
        selesai_n = sum(1 for x in langkah if x[1])
        return kartu(ft.Column([ft.Row([tx("🚀 Mulai dalam 4 langkah", 15, True),
                                        label_status(f"{selesai_n}/4", PRIMER)],
                                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                bar(selesai_n / 4, PRIMER, 8), *baris], spacing=8))

    def kartu_skor(y, m):
        sk = kk.skor_kesehatan(y, m)
        if not sk:
            return kartu(ft.Row([lingkaran_ikon(ft.Icons.FAVORITE, MERAH, 48), ft.Column([
                tx("Skor kesehatan keuangan", 14, True),
                tx("Catat beberapa transaksi dulu agar skor bisa dihitung.", 12, warna=redup())],
                spacing=2, expand=True)], spacing=12))
        warna = HIJAU if sk["skor"] >= 80 else BIRU if sk["skor"] >= 60 else ORANYE if sk["skor"] >= 40 else MERAH
        cincin = ft.Stack([
            ft.ProgressRing(value=sk["skor"] / 100, stroke_width=9, width=88, height=88, color=warna,
                            bgcolor=buram(warna, 0.16)),
            ft.Container(width=88, height=88, alignment=TENGAH, content=ft.Column(
                [tx(str(sk["skor"]), 26, True, warna), tx("dari 100", 9, warna=redup())],
                spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER))])
        rincian = []
        if sk["rasio"] is not None:
            rincian.append(tx(f"Rasio menabung: {sk['rasio'] * 100:.0f}% (target 20%)", 12, warna=redup()))
        if sk["bulan_dana"] is not None:
            rincian.append(tx(f"Dana darurat: ±{sk['bulan_dana']:.1f} bulan (target 6)", 12, warna=redup()))
        return kartu(ft.Row([cincin, ft.Column([
            tx("Skor kesehatan keuangan", 14, True), label_status(sk["label"], warna), *rincian],
            spacing=5, expand=True)], spacing=16))

    def kartu_pie(r):
        if not r["per_kategori"]:
            return None
        item = list(r["per_kategori"].items())
        atas = item[:5]
        sisa = sum(v for _, v in item[5:])
        if sisa:
            atas.append(("Lainnya", sisa))
        total = r["keluar"]
        bagian, legenda = [], []
        for k, v in atas:
            warna = "#94A3B8" if k == "Lainnya" else gaya_kategori(k)[1]
            persen = v / total * 100
            bagian.append(ft.PieChartSection(
                v, title=f"{persen:.0f}%" if persen >= 8 else "", color=warna, radius=46,
                title_style=ft.TextStyle(size=11, weight=W.BOLD, color=PUTIH)))
            legenda.append(ft.Row([ft.Container(width=10, height=10, border_radius=5, bgcolor=warna),
                                   tx(k, 13, expand=True), tx(rp(v), 12, True)], spacing=8))
        grafik = ft.Stack([
            ft.PieChart(sections=bagian, sections_space=2, center_space_radius=48, height=190),
            ft.Container(left=0, right=0, top=0, bottom=0, alignment=TENGAH, content=ft.Column(
                [tx("Total", 11, warna=redup()), tx(rp_singkat(total), 16, True)], spacing=0, tight=True,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER))])
        return kartu(ft.Column([tx("Pengeluaran per kategori", 15, True), grafik, *legenda], spacing=8))

    def kartu_tren(y, m):
        data = kk.tren_bulan(y, m, 6)
        mx = max([max(a, b) for _, a, b in data] + [0])
        if mx == 0:
            return None
        H = 110

        def batang(nilai, warna):
            return ft.Container(width=11, height=max(4, int(nilai / mx * H)) if nilai else 4,
                                bgcolor=warna if nilai else buram(warna, 0.25),
                                border_radius=ft.border_radius.only(top_left=6, top_right=6))
        kolom = [ft.Column([ft.Row([batang(a, HIJAU), batang(b, MERAH)], spacing=3,
                                   vertical_alignment=ft.CrossAxisAlignment.END),
                            tx(lab, 11, warna=redup())], spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
                 for lab, a, b in data]
        legenda = ft.Row([ft.Container(width=9, height=9, border_radius=5, bgcolor=HIJAU), tx("Masuk", 11),
                          ft.Container(width=9, height=9, border_radius=5, bgcolor=MERAH), tx("Keluar", 11)],
                         spacing=6)
        return kartu(ft.Column([ft.Row([tx("Tren 6 bulan", 15, True), legenda],
                                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                ft.Row(kolom, alignment=ft.MainAxisAlignment.SPACE_AROUND,
                                       vertical_alignment=ft.CrossAxisAlignment.END)], spacing=14))

    def kartu_dompet():
        kartu_list = []
        for i, w in enumerate(kk.d["dompet"]):
            kartu_list.append(ft.Container(
                width=168, padding=14, border_radius=20, gradient=gradien(i),
                on_click=lambda e: buka_layar("dompet"), ink=True,
                content=ft.Column([ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET, color=buram(PUTIH, 0.9), size=22),
                                   tx(w["nama"], 13, warna=buram(PUTIH, 0.9), max_lines=1,
                                      overflow=ft.TextOverflow.ELLIPSIS),
                                   tx(angka_tampil(kk.saldo_dompet(w["id"])), 16, True, PUTIH)], spacing=4)))
        return ft.Row(kartu_list, scroll=ft.ScrollMode.AUTO, spacing=12)

    def view_beranda():
        y, m = s["y"], s["m"]
        r = kk.ringkasan(y, m)
        jam = datetime.now().hour
        sapa = "Selamat pagi" if jam < 11 else "Selamat siang" if jam < 15 else "Selamat sore" if jam < 18 else "Selamat malam"

        def ganti_sembunyi(e):
            s["sembunyi"] = not s["sembunyi"]
            refresh()

        def ganti_tema(e):
            kk.set_gelap(not gelap())
            page.theme_mode = ft.ThemeMode.DARK if kk.d["pengaturan"]["gelap"] else ft.ThemeMode.LIGHT
            refresh()
        bawah = ft.Column([
            nav_bulan(), ft.Container(height=2),
            tx("Total saldo semua dompet", 12, warna=buram(PUTIH, 0.85)),
            ft.Row([tx(angka_tampil(kk.total_saldo()), 32, True, PUTIH, expand=True),
                    ft.IconButton(ft.Icons.VISIBILITY_OFF if s["sembunyi"] else ft.Icons.VISIBILITY,
                                  icon_color=PUTIH, on_click=ganti_sembunyi, tooltip="Sembunyikan / tampilkan saldo")]),
            ft.Row([mini_ringkas("Pemasukan", r["masuk"], ft.Icons.SOUTH_WEST),
                    mini_ringkas("Pengeluaran", r["keluar"], ft.Icons.NORTH_EAST)], spacing=10)], spacing=4)
        head = header(f"{sapa} 👋", "Kelola keuangan keluarga dengan tenang", bawah=bawah,
                      kanan=ft.IconButton(ft.Icons.LIGHT_MODE if gelap() else ft.Icons.DARK_MODE,
                                          icon_color=PUTIH, on_click=ganti_tema, tooltip="Ganti tema"))
        cepat = kartu(ft.Row([
            aksi_cepat(ft.Icons.ADD_CIRCLE, "Pemasukan", HIJAU, lambda: form_transaksi(jenis_awal="masuk")),
            aksi_cepat(ft.Icons.REMOVE_CIRCLE, "Pengeluaran", MERAH, lambda: form_transaksi(jenis_awal="keluar")),
            aksi_cepat(ft.Icons.SWAP_HORIZ, "Transfer", BIRU, lambda: form_transaksi(jenis_awal="transfer")),
            aksi_cepat(ft.Icons.ASSESSMENT, "Laporan", ORANYE, lambda: buka_layar("laporan"))],
            alignment=ft.MainAxisAlignment.SPACE_AROUND), padding=ft.padding.symmetric(vertical=12, horizontal=4))
        bagian = [cepat]
        awal = langkah_awal()
        if awal:
            bagian.append(awal)
        bagian.append(kartu_skor(y, m))
        bagian += [tx("Dompet", 16, True), kartu_dompet()]
        peringatan = [x for x in kk.status_anggaran(y, m) if x["persen"] >= 0.8]
        if peringatan:
            bagian.append(tx("⚠️ Perhatian anggaran", 16, True))
            for x in peringatan:
                bagian.append(kartu_anggaran(x, ringkas=True))
        for k in (kartu_pie(r), kartu_tren(y, m)):
            if k:
                bagian.append(k)
        bagian.append(kartu(ft.Row([lingkaran_ikon(ft.Icons.LIGHTBULB, ORANYE, 44), ft.Column([
            tx("Tips hari ini", 13, True), tx(TIPS[hari.toordinal() % len(TIPS)], 12, warna=redup())],
            spacing=2, expand=True)], spacing=12)))
        terakhir = kk.transaksi_bulan(y, m)[:5]
        if terakhir:
            bagian.append(ft.Row([tx("Transaksi terakhir", 16, True),
                                  ft.TextButton("Lihat semua", on_click=lambda e: ke_tab(1))],
                                 alignment=ft.MainAxisAlignment.SPACE_BETWEEN))
            bagian.append(kartu(ft.Column([baris_transaksi(x) for x in terakhir], spacing=0),
                                padding=ft.padding.symmetric(vertical=4, horizontal=2)))
        return [head, isi(*bagian)]

    # ============================================================ ANGGARAN
    def form_anggaran(kategori_awal=None):
        st = {"kat": kategori_awal}
        batas = isian_uang("Batas per bulan (isi 0 untuk menghapus)", kk.d["anggaran"].get(kategori_awal, ""))

        def sesudah():
            batas.value = str(kk.d["anggaran"].get(st["kat"], ""))
        grid, _ = grid_kategori(lambda: kk.daftar_kategori("keluar"), st, lambda: "keluar", sesudah)

        def simpan():
            if not st["kat"]:
                raise ValueError("Pilih kategori.")
            kk.set_anggaran(st["kat"], parse_uang(batas.value, boleh_nol=True))
            info("Anggaran disimpan ✔")
        form("Atur anggaran", [tx("Pilih kategori", 12, True, redup()), grid, batas], simpan,
             ikon=ft.Icons.PIE_CHART, warna=UNGU)

    def kartu_anggaran(x, ringkas=False):
        ikon, warna_k = gaya_kategori(x["kategori"])
        lewat = x["sisa"] < 0
        warna = MERAH if x["persen"] >= 1 else ORANYE if x["persen"] >= 0.8 else HIJAU
        status = "Lewat batas" if x["persen"] >= 1 else "Hampir habis" if x["persen"] >= 0.8 else "Aman"
        isi_k = ft.Column([
            ft.Row([lingkaran_ikon(ikon, warna_k, 40), ft.Column([
                tx(x["kategori"], 14, True),
                tx(f"{rp(x['terpakai'])} dari {rp(x['batas'])}", 12, warna=redup())], spacing=0, expand=True),
                label_status(status, warna)], spacing=10),
            bar(x["persen"], warna),
            tx(f"Lewat {rp(-x['sisa'])}" if lewat else f"Sisa {rp(x['sisa'])} • terpakai {x['persen'] * 100:.0f}%",
               12, True, warna)], spacing=10)
        return kartu(isi_k, klik=None if ringkas else (lambda e, k=x["kategori"]: form_anggaran(k)))

    def view_anggaran():
        status = kk.status_anggaran(s["y"], s["m"])
        bawah = [nav_bulan()]
        if status:
            tb = sum(x["batas"] for x in status)
            tp = sum(x["terpakai"] for x in status)
            bawah += [tx(f"{rp(tp)} dari {rp(tb)}", 18, True, PUTIH),
                      bar(tp / tb, PUTIH, 8), tx(f"Sisa anggaran: {rp(tb - tp)}" if tb >= tp else
                                                 f"Melebihi anggaran {rp(tp - tb)}", 12, warna=buram(PUTIH, 0.9))]
        head = header("Anggaran", "Batas belanja tiap bulan", bawah=ft.Column(bawah, spacing=8))
        if status:
            konten = [tx("Ketuk kartu untuk mengubah anggaran", 12, warna=redup())] + [kartu_anggaran(x) for x in status]
        else:
            konten = [kosong("🎯", "Belum ada anggaran", "Tetapkan batas belanja per kategori agar pengeluaran terkendali.",
                             "Buat anggaran", lambda: form_anggaran())]
        return [head, isi(*konten)]

    # ============================================================ TABUNGAN
    def form_tabungan(t=None):
        nama = isian("Nama target (mis. Umroh, Motor, Dana Darurat)", t["nama"] if t else "")
        target = isian_uang("Jumlah target", t["target"] if t else "")
        tenggat = isian("Target tercapai tanggal (opsional, HH-BB-TTTT)",
                        tampil_tanggal(t["tenggat"]).replace("/", "-") if t and t["tenggat"] else "")

        def simpan():
            tg = parse_tanggal(tenggat.value) if (tenggat.value or "").strip() else ""
            if t:
                kk.ubah_tabungan(t["id"], nama.value or "", parse_uang(target.value), tg)
            else:
                kk.tambah_tabungan(nama.value or "", parse_uang(target.value), tg)
            info("Target disimpan ✔")
        form("Ubah target" if t else "Target tabungan baru", [nama, target, tenggat], simpan,
             ikon=ft.Icons.SAVINGS, warna=HIJAU, hapus_fn=(lambda: kk.hapus_tabungan(t["id"])) if t else None,
             hapus_pesan="Hapus target tabungan ini?")

    def form_setor(t):
        sisa = max(t["target"] - t["terkumpul"], 0)
        jumlah = isian_uang("Jumlah setoran")
        tgl = isian_tgl()
        dompet = pilihan("Ambil dari dompet (opsional)", [("-", "(jangan kurangi saldo dompet)")] + opsi_dompet(), "-")

        def simpan():
            kk.setor_tabungan(t["id"], parse_uang(jumlah.value), parse_tanggal(tgl.value),
                              "" if dompet.value in (None, "-") else dompet.value)
            info("Setoran tercatat ✔")
        form(f"Setor ke {t['nama']}", [tx(f"Kurang {rp(sisa)} lagi menuju target", 12, warna=redup()),
                                       jumlah, tgl, dompet], simpan, "Setor", ikon=ft.Icons.SAVINGS, warna=HIJAU)

    def view_tabungan():
        rata = kk.rata_pengeluaran(s["y"], s["m"])
        total = kk.total_saldo()
        jumlah_target = sum(x["terkumpul"] for x in kk.d["tabungan"])
        head = header("Tabungan", "Wujudkan impian keluarga", bawah=ft.Column([
            tx("Total terkumpul di semua target", 12, warna=buram(PUTIH, 0.85)),
            tx(angka_tampil(jumlah_target), 28, True, PUTIH)], spacing=2))
        konten = []
        if rata > 0:
            ideal = rata * 6
            persen = max(total, 0) / ideal
            konten.append(kartu(ft.Column([
                ft.Row([ft.Icon(ft.Icons.SHIELD, color=PUTIH, size=20), tx("Kalkulator dana darurat", 15, True, PUTIH)], spacing=8),
                tx(f"Rata-rata pengeluaran: {rp(rata)}/bulan", 12, warna=buram(PUTIH, 0.9)),
                tx(f"Dana darurat ideal (6 bulan): {rp(ideal)}", 12, warna=buram(PUTIH, 0.9)),
                bar(persen, PUTIH, 9),
                tx(f"Saldo Anda {rp(total)} • {min(persen * 100, 999):.0f}% dari ideal", 12, True, PUTIH)],
                spacing=8), gradien=gradien(0)))
        for i, t in enumerate(kk.d["tabungan"]):
            persen = t["terkumpul"] / t["target"] if t["target"] else 0
            warna = HIJAU if persen >= 1 else BIRU
            cincin = ft.Stack([
                ft.ProgressRing(value=min(persen, 1), stroke_width=7, width=64, height=64, color=warna,
                                bgcolor=buram(warna, 0.16)),
                ft.Container(width=64, height=64, alignment=TENGAH, content=tx(f"{persen * 100:.0f}%", 13, True, warna))])
            kolom = [tx(t["nama"], 15, True), tx(f"{rp(t['terkumpul'])} dari {rp(t['target'])}", 12, warna=redup())]
            if persen >= 1:
                kolom.append(label_status("🎉 Target tercapai", HIJAU))
            elif t["tenggat"]:
                try:
                    tg = datetime.strptime(t["tenggat"], "%Y-%m-%d").date()
                    bln = max((tg.year - hari.year) * 12 + tg.month - hari.month, 1)
                    kolom.append(tx(f"Sampai {tampil_tanggal(t['tenggat'])}: menabung ±{rp((t['target'] - t['terkumpul']) / bln)}/bulan",
                                    12, True, ORANYE))
                except ValueError:
                    pass
            konten.append(kartu(ft.Column([
                ft.Row([cincin, ft.Column(kolom, spacing=4, expand=True)], spacing=14),
                ft.Row([tombol("Setor", ft.Icons.ADD, lambda e, t=t: form_setor(t), HIJAU, tonal=True),
                        ft.TextButton("Ubah", on_click=lambda e, t=t: form_tabungan(t))])], spacing=8)))
        if not kk.d["tabungan"]:
            konten.append(kosong("🐷", "Belum ada target tabungan", "Buat target seperti Umroh, kendaraan, atau pendidikan anak.",
                                 "Buat target", lambda: form_tabungan()))
        return [head, isi(*konten)]

    # ============================================================ HUTANG
    def form_utang():
        jenis = pilihan("Jenis", [("hutang", "Hutang (saya berutang)"), ("piutang", "Piutang (orang berutang ke saya)")], "hutang")
        nama = isian("Nama pihak (bank, teman, dll.)")
        total = isian_uang("Jumlah total")
        tempo = isian("Jatuh tempo (opsional, HH-BB-TTTT)")
        cat = isian("Catatan (opsional)")

        def simpan():
            tg = parse_tanggal(tempo.value) if (tempo.value or "").strip() else ""
            kk.tambah_utang(jenis.value, nama.value or "", parse_uang(total.value), tg, cat.value or "")
            info("Catatan tersimpan ✔")
        form("Hutang / piutang baru", [jenis, nama, total, tempo, cat], simpan, ikon=ft.Icons.HANDSHAKE, warna=ORANYE)

    def form_bayar(u):
        sisa = u["total"] - u["dibayar"]
        jumlah = isian_uang("Jumlah", sisa)
        tgl = isian_tgl()
        dompet = pilihan("Catat ke dompet (opsional)", [("-", "(tidak mengubah saldo dompet)")] + opsi_dompet(), "-")

        def simpan():
            kk.bayar_utang(u["id"], parse_uang(jumlah.value), parse_tanggal(tgl.value),
                           "" if dompet.value in (None, "-") else dompet.value)
            info("Pembayaran tercatat ✔")
        form("Bayar hutang" if u["jenis"] == "hutang" else "Terima pembayaran",
             [tx(f"Sisa {rp(sisa)}", 12, warna=redup()), jumlah, tgl, dompet], simpan, ikon=ft.Icons.PAYMENTS, warna=HIJAU)

    def view_utang():
        hutang, piutang = kk.total_utang()
        konten = [ft.Row([ft.Container(expand=1, content=kartu(ft.Column([
            tx("Sisa hutang saya", 12, warna=redup()), tx(rp(hutang), 15, True, MERAH)], spacing=2))),
            ft.Container(expand=1, content=kartu(ft.Column([
                tx("Sisa piutang", 12, warna=redup()), tx(rp(piutang), 15, True, HIJAU)], spacing=2)))], spacing=12)]
        for u in kk.d["utang"]:
            sisa = u["total"] - u["dibayar"]
            lunas = sisa <= 0
            is_hutang = u["jenis"] == "hutang"
            warna = HIJAU if lunas else (MERAH if is_hutang else BIRU)
            kolom = [ft.Row([lingkaran_ikon(ft.Icons.CREDIT_CARD if is_hutang else ft.Icons.HANDSHAKE, warna, 40),
                             ft.Column([tx(("Hutang ke " if is_hutang else "Piutang dari ") + u["nama"], 14, True),
                                        tx(f"Dibayar {rp(u['dibayar'])} dari {rp(u['total'])}", 12, warna=redup())],
                                       spacing=0, expand=True),
                             label_status("Lunas" if lunas else rp(sisa), warna)], spacing=10),
                     bar(u["dibayar"] / u["total"], HIJAU)]
            if u["jatuh_tempo"]:
                kolom.append(tx(f"📅 Jatuh tempo: {tampil_tanggal(u['jatuh_tempo'])}", 12, warna=redup()))
            if u["catatan"]:
                kolom.append(tx(u["catatan"], 12, warna=redup(), italic=True))
            tombol_u = []
            if not lunas:
                tombol_u.append(tombol("Bayar" if is_hutang else "Terima", None, lambda e, u=u: form_bayar(u),
                                       HIJAU, tonal=True))
            tombol_u.append(ft.TextButton("Hapus", style=ft.ButtonStyle(color=MERAH), on_click=lambda e, u=u: konfirmasi(
                "Hapus catatan ini?", lambda: (kk.hapus_utang(u["id"]), refresh()), "Ya, hapus", MERAH)))
            kolom.append(ft.Row(tombol_u))
            konten.append(kartu(ft.Column(kolom, spacing=8)))
        if not kk.d["utang"]:
            konten.append(kosong("🤝", "Belum ada catatan", "Catat cicilan, pinjaman bank, atau uang yang dipinjamkan.",
                                 "Tambah catatan", form_utang))
        return konten

    # ============================================================ LAPORAN
    def view_laporan():
        teks = kk.laporan_teks(s["y"], s["m"])

        def salin(e):
            page.set_clipboard(teks)
            info("Laporan disalin. Tempel ke WhatsApp atau catatan.")

        def csv(e):
            info(f"CSV tersimpan: {kk.ekspor_csv_file(s['y'], s['m'])}")
        baris = [ft.Row([tx("Bulan", 12, True, expand=2), tx("Masuk", 12, True, expand=3),
                         tx("Keluar", 12, True, expand=3)])]
        tm = tk = 0
        for b, masuk, keluar in kk.ringkasan_tahun(s["y"]):
            tm, tk = tm + masuk, tk + keluar
            baris.append(ft.Row([tx(NAMA_BULAN[b - 1][:3], 12, expand=2, warna=redup()),
                                 tx(rp(masuk), 12, warna=HIJAU, expand=3), tx(rp(keluar), 12, warna=MERAH, expand=3)]))
        baris.append(ft.Divider(height=1))
        baris.append(ft.Row([tx("Total", 12, True, expand=2), tx(rp(tm), 12, True, expand=3), tx(rp(tk), 12, True, expand=3)]))
        return [ft.Container(content=nav_bulan_gelap(), alignment=TENGAH),
                ft.Row([tombol("Salin laporan", ft.Icons.COPY, salin),
                        tombol("Ekspor CSV", ft.Icons.TABLE_CHART, csv, garis=True)], wrap=True,
                       alignment=ft.MainAxisAlignment.CENTER),
                kartu(ft.Text(teks, selectable=True, size=12, font_family="monospace")),
                tx(f"Ringkasan tahun {s['y']}", 16, True), kartu(ft.Column(baris, spacing=6))]

    def nav_bulan_gelap():
        """Navigasi bulan versi netral (untuk di luar header)."""
        def geser(d):
            m, y = s["m"] + d, s["y"]
            if m == 0:
                m, y = 12, y - 1
            if m == 13:
                m, y = 1, y + 1
            s["m"], s["y"] = m, y
            refresh()
        return kartu(ft.Row([ft.IconButton(ft.Icons.CHEVRON_LEFT, on_click=lambda e: geser(-1)),
                             tx(f"{NAMA_BULAN[s['m'] - 1]} {s['y']}", 15, True),
                             ft.IconButton(ft.Icons.CHEVRON_RIGHT, on_click=lambda e: geser(1))],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN), padding=ft.padding.symmetric(horizontal=4))

    # ============================================================ DOMPET / ANGGOTA / KATEGORI
    def form_dompet(w=None):
        nama = isian("Nama dompet (Tunai, BCA, DANA, ...)", w["nama"] if w else "")
        saldo = isian("Saldo awal", str(w["saldo_awal"]) if w else "0", prefix_text="Rp ",
                      keyboard_type=ft.KeyboardType.NUMBER)

        def simpan():
            sa = parse_uang(saldo.value, boleh_nol=True)
            if w:
                kk.ubah_dompet(w["id"], nama.value or "", sa)
            else:
                kk.tambah_dompet(nama.value or "", sa)
            info("Dompet disimpan ✔")
        form("Ubah dompet" if w else "Dompet baru", [nama, saldo], simpan, ikon=ft.Icons.ACCOUNT_BALANCE_WALLET,
             hapus_fn=(lambda: kk.hapus_dompet(w["id"])) if w else None, hapus_pesan="Hapus dompet ini?")

    def view_dompet():
        konten = [tx("Ketuk dompet untuk mengubah nama atau saldo awal.", 12, warna=redup())]
        for i, w in enumerate(kk.d["dompet"]):
            konten.append(ft.Container(
                padding=16, border_radius=22, gradient=gradien(i), on_click=lambda e, w=w: form_dompet(w), ink=True,
                content=ft.Row([ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET, color=PUTIH, size=28),
                                ft.Column([tx(w["nama"], 15, True, PUTIH),
                                           tx(f"Saldo awal {rp(w['saldo_awal'])}", 11, warna=buram(PUTIH, 0.85))],
                                          spacing=0, expand=True),
                                tx(rp(kk.saldo_dompet(w["id"])), 16, True, PUTIH)], spacing=12)))
        return konten

    def form_anggota():
        nama = isian("Nama anggota keluarga")
        form("Anggota baru", [nama], lambda: kk.tambah_anggota(nama.value or ""), ikon=ft.Icons.PERSON_ADD)

    def view_anggota():
        konten = [tx("Anggota dipakai untuk melihat siapa yang paling banyak mengeluarkan uang.", 12, warna=redup())]
        for i, a in enumerate(kk.d["anggota"]):
            warna = [PRIMER, BIRU, UNGU, ORANYE, MERAH][i % 5]
            konten.append(kartu(ft.Row([
                ft.Container(width=42, height=42, border_radius=21, bgcolor=buram(warna, 0.18), alignment=TENGAH,
                             content=tx(a[:1].upper(), 18, True, warna)),
                tx(a, 15, True, expand=True),
                ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_color=MERAH, on_click=lambda e, a=a: konfirmasi(
                    f"Hapus {a} dari daftar?", lambda: (kk.hapus_anggota(a), refresh()), "Ya, hapus", MERAH))],
                spacing=12), padding=ft.padding.symmetric(horizontal=14, vertical=8)))
        return konten

    def form_kategori():
        st = {"jenis": "keluar"}
        nama = isian("Nama kategori")
        baris = ft.Row(spacing=8)

        def render(update=True):
            baris.controls = [pil(LABEL_JENIS[j], st["jenis"] == j, WARNA_JENIS[j], lambda e, j=j: pilih(j))
                              for j in ("keluar", "masuk")]
            if update:
                page.update()

        def pilih(j):
            st["jenis"] = j
            render()
        render(update=False)
        form("Kategori baru", [baris, nama], lambda: kk.tambah_kategori(st["jenis"], nama.value or ""),
             ikon=ft.Icons.CATEGORY)

    def view_kategori():
        konten = []
        for jenis, label in (("keluar", "Pengeluaran"), ("masuk", "Pemasukan")):
            konten.append(tx(f"Kategori {label.lower()}", 16, True))
            chips = []
            for k in kk.daftar_kategori(jenis):
                ikon, warna = gaya_kategori(k)
                chips.append(pil(k, False, warna, lambda e, j=jenis, k=k: konfirmasi(
                    f"Hapus kategori \"{k}\"? (hanya bisa jika belum dipakai transaksi)",
                    lambda: hapus_kat(j, k), "Ya, hapus", MERAH), ikon))
            konten.append(ft.Row(chips, wrap=True, spacing=8, run_spacing=8))
        konten.append(tx("Ketuk sebuah kategori untuk menghapusnya.", 12, warna=redup()))
        return konten

    def hapus_kat(jenis, nama):
        try:
            kk.hapus_kategori(jenis, nama)
            refresh()
        except ValueError as ex:
            info(str(ex))

    # ============================================================ CADANGAN & PENGATURAN
    def view_cadangan():
        kotak = isian("Tempel teks cadangan di sini untuk memulihkan", multiline=True, min_lines=3, max_lines=6)

        def salin(e):
            page.set_clipboard(kk.ekspor_json())
            info("Cadangan disalin. Kirim ke WhatsApp / Email Anda sendiri.")

        def pulihkan(e):
            def lakukan():
                try:
                    kk.impor_json(kotak.value or "")
                except ValueError as ex:
                    info(str(ex))
                    return
                info("Data berhasil dipulihkan ✔")
                refresh()
            konfirmasi("Semua data saat ini akan DIGANTI dengan data cadangan. Lanjutkan?", lakukan,
                       "Ya, pulihkan", ORANYE)

        def csv_semua(e):
            info(f"CSV tersimpan: {kk.ekspor_csv_file()}")

        def reset(e):
            def lakukan():
                kk.reset()
                info("Semua data dihapus.")
                refresh()
            konfirmasi("HAPUS SEMUA DATA? Tindakan ini tidak bisa dibatalkan. Pastikan sudah membuat cadangan.",
                       lakukan, "Ya, hapus semua", MERAH)
        return [
            kartu(ft.Row([lingkaran_ikon(ft.Icons.LOCK, PRIMER), ft.Column([
                tx("Data tersimpan offline di perangkat ini", 13, True),
                tx(kk.path, 10, warna=redup(), selectable=True)], spacing=2, expand=True)], spacing=12)),
            tx("Cadangkan", 16, True),
            kartu(ft.Column([tx("Salin seluruh data sebagai teks, lalu simpan di tempat aman.", 12, warna=redup()),
                             tombol("Salin data cadangan", ft.Icons.COPY, salin),
                             tombol("Ekspor semua transaksi (CSV)", ft.Icons.TABLE_CHART, csv_semua, garis=True)],
                            spacing=10)),
            tx("Pulihkan", 16, True),
            kartu(ft.Column([kotak, tombol("Pulihkan dari cadangan", ft.Icons.RESTORE, pulihkan, ORANYE, tonal=True)],
                            spacing=10)),
            tombol("Hapus semua data", ft.Icons.DELETE_FOREVER, reset, MERAH, garis=True)]

    def view_pengaturan():
        def ganti_gelap(e):
            kk.set_gelap(e.control.value)
            page.theme_mode = ft.ThemeMode.DARK if e.control.value else ft.ThemeMode.LIGHT
            refresh()

        def atur_pin(e):
            pin = isian("PIN baru (4-6 angka)", password=True, can_reveal_password=True,
                        keyboard_type=ft.KeyboardType.NUMBER, max_length=6)
            form("Atur PIN", [pin], lambda: kk.set_pin(pin.value or ""), ikon=ft.Icons.LOCK)

        def hapus_pin(e):
            kk.set_pin("")
            refresh()
        konten = [
            kartu(ft.Row([lingkaran_ikon(ft.Icons.DARK_MODE, UNGU), tx("Mode gelap", 15, True, expand=True),
                          ft.Switch(value=kk.d["pengaturan"]["gelap"], on_change=ganti_gelap)], spacing=12)),
            kartu(ft.Column([ft.Row([lingkaran_ikon(ft.Icons.LOCK, ORANYE), ft.Column([
                tx("Kunci PIN", 15, True), tx("Aktif" if kk.punya_pin() else "Belum aktif", 12, warna=redup())],
                spacing=0, expand=True),
                tombol("Ubah PIN" if kk.punya_pin() else "Aktifkan", None, atur_pin, ORANYE, tonal=True)], spacing=12)] +
                ([ft.TextButton("Matikan kunci PIN", on_click=hapus_pin)] if kk.punya_pin() else []), spacing=4)),
            tx("Jika lupa PIN, data tidak bisa dibuka. Buat cadangan secara berkala.", 12, warna=redup())]
        return konten

    def view_tentang():
        return [kartu(ft.Column([
            ft.Container(content=tx("Rp", 30, True, PUTIH), width=72, height=72, border_radius=22,
                         gradient=GRADIEN_UTAMA, alignment=TENGAH),
            tx("Keuangan Keluarga", 22, True), tx("Versi 1.1", 12, warna=redup()),
            tx("Aplikasi gratis untuk mencatat pemasukan, pengeluaran, anggaran, tabungan, serta "
               "hutang-piutang keluarga. Semua data tersimpan offline di perangkat Anda.", 13,
               text_align=ft.TextAlign.CENTER),
            tx("Dibuat dengan Python + Flet.", 12, warna=redup())], spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=24)]

    def view_lainnya():
        item = [("utang", ft.Icons.HANDSHAKE, ORANYE, "Hutang & Piutang"),
                ("laporan", ft.Icons.ASSESSMENT, BIRU, "Laporan"),
                ("dompet", ft.Icons.ACCOUNT_BALANCE_WALLET, PRIMER, "Dompet"),
                ("anggota", ft.Icons.FAMILY_RESTROOM, UNGU, "Anggota Keluarga"),
                ("kategori", ft.Icons.CATEGORY, "#EC4899", "Kategori"),
                ("cadangan", ft.Icons.BACKUP, HIJAU, "Cadangan & Data"),
                ("pengaturan", ft.Icons.SETTINGS, "#64748B", "Pengaturan"),
                ("tentang", ft.Icons.INFO, "#0EA5E9", "Tentang")]
        ubin = [ft.Container(col=6, content=kartu(ft.Column([
            lingkaran_ikon(ikon, warna, 50), tx(nama, 14, True)], spacing=10),
            klik=lambda e, k=k: buka_layar(k), padding=18)) for k, ikon, warna, nama in item]
        if kk.punya_pin():
            ubin.append(ft.Container(col=6, content=kartu(ft.Column([
                lingkaran_ikon(ft.Icons.LOCK_CLOCK, MERAH, 50), tx("Kunci sekarang", 14, True)], spacing=10),
                klik=lambda e: tampil_kunci(), padding=18)))
        head = header("Menu", "Fitur lengkap keuangan keluarga")
        return [head, isi(ft.ResponsiveRow(ubin, spacing=12, run_spacing=12))]

    # ============================================================ NAVIGASI
    VIEW_LAYAR = {"utang": view_utang, "laporan": view_laporan, "dompet": view_dompet,
                  "anggota": view_anggota, "kategori": view_kategori, "cadangan": view_cadangan,
                  "pengaturan": view_pengaturan, "tentang": view_tentang}
    VIEW_TAB = [view_beranda, view_transaksi, view_anggaran, view_tabungan, view_lainnya]
    FAB_TAB = {0: ("Catat", lambda: form_transaksi()), 1: ("Catat", lambda: form_transaksi()),
               2: ("Anggaran", lambda: form_anggaran()), 3: ("Target", lambda: form_tabungan())}
    FAB_LAYAR = {"utang": ("Tambah", form_utang), "dompet": ("Dompet", lambda: form_dompet()),
                 "anggota": ("Anggota", form_anggota), "kategori": ("Kategori", form_kategori)}

    def kembali(e=None):
        s["layar"] = None
        refresh()

    def refresh():
        page.bgcolor = bg_halaman()
        if page.navigation_bar:
            page.navigation_bar.bgcolor = bg_kartu()
        layar = s["layar"]
        if layar:
            judul_l, sub_l = JUDUL_LAYAR[layar]
            bagian = VIEW_LAYAR[layar]()
            head = header(judul_l, sub_l, kiri=ft.IconButton(ft.Icons.ARROW_BACK_IOS_NEW, icon_color=PUTIH,
                                                              on_click=kembali))
            body.controls = [head, isi(*bagian)]
            aksi = FAB_LAYAR.get(layar)
        else:
            body.controls = VIEW_TAB[s["tab"]]()
            aksi = FAB_TAB.get(s["tab"])
        page.floating_action_button = ft.FloatingActionButton(
            icon=ft.Icons.ADD, text=aksi[0], bgcolor=PRIMER, foreground_color=PUTIH,
            on_click=lambda e, a=aksi[1]: a()) if aksi else None
        page.update()

    def ganti_tab(e):
        s["tab"] = e.control.selected_index
        s["layar"] = None
        refresh()

    def bangun_ui():
        page.clean()
        page.navigation_bar = ft.NavigationBar(
            selected_index=s["tab"], on_change=ganti_tab, height=68, indicator_color=buram(PRIMER, 0.2),
            bgcolor=bg_kartu(), label_behavior=ft.NavigationBarLabelBehavior.ALWAYS_SHOW,
            destinations=[
                ft.NavigationBarDestination(icon=ft.Icons.HOME_OUTLINED, selected_icon=ft.Icons.HOME, label="Beranda"),
                ft.NavigationBarDestination(icon=ft.Icons.RECEIPT_LONG_OUTLINED, selected_icon=ft.Icons.RECEIPT_LONG, label="Transaksi"),
                ft.NavigationBarDestination(icon=ft.Icons.PIE_CHART_OUTLINE, selected_icon=ft.Icons.PIE_CHART, label="Anggaran"),
                ft.NavigationBarDestination(icon=ft.Icons.SAVINGS_OUTLINED, selected_icon=ft.Icons.SAVINGS, label="Tabungan"),
                ft.NavigationBarDestination(icon=ft.Icons.GRID_VIEW_ROUNDED, selected_icon=ft.Icons.GRID_VIEW_ROUNDED, label="Menu")])
        page.add(ft.SafeArea(expand=True, bottom=False, content=body))
        refresh()

    # ============================================================ KUNCI PIN
    def tampil_kunci():
        page.clean()
        page.navigation_bar = None
        page.floating_action_button = None
        page.bgcolor = PRIMER
        buf = {"v": ""}
        titik = ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=12)
        pesan = tx("", 13, True, "#FFD6D6")

        def gambar():
            n = max(4, len(buf["v"]))
            titik.controls = [ft.Container(width=14, height=14, border_radius=7,
                                           bgcolor=PUTIH if i < len(buf["v"]) else buram(PUTIH, 0.3)) for i in range(n)]

        def coba(e=None):
            if kk.cek_pin(buf["v"]):
                s["layar"] = None
                bangun_ui()
            else:
                pesan.value = "PIN salah, coba lagi."
                buf["v"] = ""
                gambar()
                page.update()

        def tekan(d):
            if len(buf["v"]) < 6:
                buf["v"] += d
                pesan.value = ""
                gambar()
                page.update()
                if kk.cek_pin(buf["v"]):
                    coba()

        def hapus(e=None):
            buf["v"] = buf["v"][:-1]
            gambar()
            page.update()

        def tombol_angka(isi_t, aksi, ikon=False):
            return ft.Container(width=74, height=74, border_radius=37, bgcolor=buram(PUTIH, 0.16),
                                alignment=TENGAH, ink=True, on_click=aksi,
                                content=ft.Icon(isi_t, color=PUTIH, size=26) if ikon else tx(isi_t, 26, True, PUTIH))

        def baris_angka(*angka):
            return ft.Row([tombol_angka(a, lambda e, a=a: tekan(a)) for a in angka],
                          alignment=ft.MainAxisAlignment.CENTER, spacing=18)
        gambar()
        page.add(ft.SafeArea(expand=True, content=ft.Container(
            expand=True, gradient=GRADIEN_UTAMA, content=ft.Column([
                tx("🔒", 46), tx("Keuangan Keluarga", 22, True, PUTIH),
                tx("Masukkan PIN untuk membuka", 13, warna=buram(PUTIH, 0.85)),
                ft.Container(height=6), titik, pesan, ft.Container(height=6),
                baris_angka("1", "2", "3"), baris_angka("4", "5", "6"), baris_angka("7", "8", "9"),
                ft.Row([tombol_angka(ft.Icons.BACKSPACE, hapus, True), tombol_angka("0", lambda e: tekan("0")),
                        tombol_angka(ft.Icons.CHECK, coba, True)],
                       alignment=ft.MainAxisAlignment.CENTER, spacing=18)],
                alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=14))))

    if kk.punya_pin():
        tampil_kunci()
    else:
        bangun_ui()


if __name__ == "__main__":
    ft.app(main)
