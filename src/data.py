"""Logika data & perhitungan untuk aplikasi Keuangan Keluarga.

Modul ini TIDAK bergantung pada tampilan (Flet), jadi mudah diuji
dan aman dipakai ulang. Semua data disimpan di satu file JSON.
"""
import csv
import hashlib
import io
import json
import os
import re
import uuid
from datetime import date, datetime

KATEGORI_KELUAR = [
    "Makanan & Belanja", "Transportasi", "Listrik, Air & Internet",
    "Pulsa & Data", "Cicilan & Hutang", "Pendidikan", "Kesehatan",
    "Pakaian", "Hiburan", "Rumah Tangga", "Zakat & Sedekah",
    "Tabungan", "Asuransi", "Lain-lain",
]
KATEGORI_MASUK = [
    "Gaji", "Usaha", "Bonus", "Hadiah", "Pelunasan Piutang", "Lain-lain",
]
NAMA_BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
    "Agustus", "September", "Oktober", "November", "Desember",
]
JENIS_LABEL = {"masuk": "Pemasukan", "keluar": "Pengeluaran", "transfer": "Transfer"}


# ---------------------------------------------------------------- util
def rp(angka):
    """Format angka menjadi 'Rp 1.500.000' (negatif: '-Rp 1.500.000')."""
    angka = int(round(angka))
    teks = f"{abs(angka):,}".replace(",", ".")
    return f"-Rp {teks}" if angka < 0 else f"Rp {teks}"


def parse_uang(teks, boleh_nol=False):
    """Ubah teks seperti '1.500.000' atau 'Rp 25000' menjadi int."""
    digit = re.sub(r"\D", "", str(teks or ""))
    if not digit:
        raise ValueError("Jumlah uang wajib diisi (angka).")
    nilai = int(digit)
    if nilai == 0 and not boleh_nol:
        raise ValueError("Jumlah harus lebih dari 0.")
    return nilai


def parse_tanggal(teks):
    """Terima 'HH-BB-TTTT', 'HH/BB/TTTT' atau 'TTTT-BB-HH'. Hasil: 'TTTT-BB-HH'."""
    teks = str(teks or "").strip()
    for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(teks, fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError("Tanggal tidak valid. Contoh: 25-12-2026")


def tampil_tanggal(iso):
    try:
        d = datetime.strptime(iso, "%Y-%m-%d")
        return d.strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return str(iso)


NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def tanggal_panjang(iso):
    """'2026-12-21' -> 'Senin, 21 Desember 2026' (Hari ini / Kemarin bila cocok)."""
    try:
        d = datetime.strptime(iso, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return str(iso)
    selisih = (date.today() - d).days
    awal = {0: "Hari ini • ", 1: "Kemarin • "}.get(selisih, "")
    return f"{awal}{NAMA_HARI[d.weekday()]}, {d.day} {NAMA_BULAN[d.month - 1]} {d.year}"


def rp_singkat(angka):
    """1.500.000 -> '1,5 jt', 250.000 -> '250 rb' (untuk grafik)."""
    a = abs(angka)
    if a >= 1_000_000_000:
        t = f"{a / 1_000_000_000:.1f} M"
    elif a >= 1_000_000:
        t = f"{a / 1_000_000:.1f} jt"
    elif a >= 1_000:
        t = f"{a / 1_000:.0f} rb"
    else:
        t = str(int(a))
    t = t.replace(".0", "").replace(".", ",")
    return f"-{t}" if angka < 0 else t


def hari_ini_teks():
    return date.today().strftime("%d-%m-%Y")


def lokasi_data():
    base = os.getenv("FLET_APP_STORAGE_DATA") or os.path.join(
        os.path.expanduser("~"), ".keuangan_keluarga"
    )
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "data_keuangan.json")


def _id():
    return uuid.uuid4().hex[:10]


def _hash_pin(pin):
    return hashlib.sha256(("kk-" + pin).encode()).hexdigest()


def data_awal():
    dompet_id = _id()
    return {
        "versi": 1,
        "dompet": [{"id": dompet_id, "nama": "Tunai", "saldo_awal": 0}],
        "anggota": ["Ayah", "Ibu"],
        "kategori_keluar": list(KATEGORI_KELUAR),
        "kategori_masuk": list(KATEGORI_MASUK),
        "transaksi": [],
        "anggaran": {},
        "tabungan": [],
        "utang": [],
        "pengaturan": {"gelap": False, "pin": ""},
    }


# ---------------------------------------------------------------- inti
class Keuangan:
    def __init__(self, path=None):
        self.path = path or lokasi_data()
        self.d = data_awal()
        self.muat()

    # ---- simpan / muat
    def muat(self):
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                self.d = self._lengkapi(json.load(f))
        except (OSError, json.JSONDecodeError):
            # file rusak: simpan salinan lalu mulai baru
            try:
                os.replace(self.path, self.path + ".rusak")
            except OSError:
                pass
            self.d = data_awal()

    @staticmethod
    def _lengkapi(data):
        dasar = data_awal()
        for k, v in dasar.items():
            data.setdefault(k, v)
        for k, v in dasar["pengaturan"].items():
            data["pengaturan"].setdefault(k, v)
        return data

    def simpan(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.d, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)

    # ---- dompet
    def dompet(self, dompet_id):
        for w in self.d["dompet"]:
            if w["id"] == dompet_id:
                return w
        return None

    def nama_dompet(self, dompet_id):
        w = self.dompet(dompet_id)
        return w["nama"] if w else "(dihapus)"

    def tambah_dompet(self, nama, saldo_awal=0):
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama dompet wajib diisi.")
        if any(w["nama"].lower() == nama.lower() for w in self.d["dompet"]):
            raise ValueError("Nama dompet sudah ada.")
        self.d["dompet"].append({"id": _id(), "nama": nama, "saldo_awal": int(saldo_awal)})
        self.simpan()

    def ubah_dompet(self, dompet_id, nama, saldo_awal):
        w = self.dompet(dompet_id)
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama dompet wajib diisi.")
        if any(x["nama"].lower() == nama.lower() and x["id"] != dompet_id for x in self.d["dompet"]):
            raise ValueError("Nama dompet sudah ada.")
        w["nama"], w["saldo_awal"] = nama, int(saldo_awal)
        self.simpan()

    def hapus_dompet(self, dompet_id):
        if len(self.d["dompet"]) <= 1:
            raise ValueError("Minimal harus ada 1 dompet.")
        if any(t["dompet"] == dompet_id or t.get("tujuan") == dompet_id for t in self.d["transaksi"]):
            raise ValueError("Dompet ini sudah dipakai transaksi, tidak bisa dihapus.")
        self.d["dompet"] = [w for w in self.d["dompet"] if w["id"] != dompet_id]
        self.simpan()

    def saldo_dompet(self, dompet_id):
        w = self.dompet(dompet_id)
        saldo = w["saldo_awal"] if w else 0
        for t in self.d["transaksi"]:
            if t["jenis"] == "masuk" and t["dompet"] == dompet_id:
                saldo += t["jumlah"]
            elif t["jenis"] == "keluar" and t["dompet"] == dompet_id:
                saldo -= t["jumlah"]
            elif t["jenis"] == "transfer":
                if t["dompet"] == dompet_id:
                    saldo -= t["jumlah"]
                if t.get("tujuan") == dompet_id:
                    saldo += t["jumlah"]
        return saldo

    def total_saldo(self):
        return sum(self.saldo_dompet(w["id"]) for w in self.d["dompet"])

    # ---- anggota & kategori
    def tambah_anggota(self, nama):
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama anggota wajib diisi.")
        if nama.lower() in [a.lower() for a in self.d["anggota"]]:
            raise ValueError("Anggota sudah ada.")
        self.d["anggota"].append(nama)
        self.simpan()

    def hapus_anggota(self, nama):
        self.d["anggota"] = [a for a in self.d["anggota"] if a != nama]
        self.simpan()

    def daftar_kategori(self, jenis):
        return self.d["kategori_masuk" if jenis == "masuk" else "kategori_keluar"]

    def tambah_kategori(self, jenis, nama):
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama kategori wajib diisi.")
        daftar = self.daftar_kategori(jenis)
        if nama.lower() in [k.lower() for k in daftar]:
            raise ValueError("Kategori sudah ada.")
        daftar.append(nama)
        self.simpan()

    def hapus_kategori(self, jenis, nama):
        if any(t["jenis"] == jenis and t["kategori"] == nama for t in self.d["transaksi"]):
            raise ValueError("Kategori sudah dipakai transaksi, tidak bisa dihapus.")
        daftar = self.daftar_kategori(jenis)
        if len(daftar) <= 1:
            raise ValueError("Minimal harus ada 1 kategori.")
        daftar.remove(nama)
        if jenis == "keluar":
            self.d["anggaran"].pop(nama, None)
        self.simpan()

    # ---- transaksi
    def _validasi_transaksi(self, jenis, jumlah, dompet_id, tujuan, kategori):
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        if not self.dompet(dompet_id):
            raise ValueError("Pilih dompet.")
        if jenis == "transfer":
            if not self.dompet(tujuan):
                raise ValueError("Pilih dompet tujuan.")
            if tujuan == dompet_id:
                raise ValueError("Dompet asal dan tujuan tidak boleh sama.")
        elif not kategori:
            raise ValueError("Pilih kategori.")

    def tambah_transaksi(self, jenis, tanggal, jumlah, dompet_id, kategori="",
                         anggota="", catatan="", tujuan=None):
        self._validasi_transaksi(jenis, jumlah, dompet_id, tujuan, kategori)
        t = {
            "id": _id(), "dibuat": datetime.now().isoformat(),
            "jenis": jenis, "tanggal": tanggal, "jumlah": int(jumlah),
            "dompet": dompet_id, "tujuan": tujuan if jenis == "transfer" else None,
            "kategori": "Transfer" if jenis == "transfer" else kategori,
            "anggota": anggota, "catatan": catatan.strip(),
        }
        self.d["transaksi"].append(t)
        self.simpan()
        return t

    def ubah_transaksi(self, trx_id, jenis, tanggal, jumlah, dompet_id, kategori="",
                       anggota="", catatan="", tujuan=None):
        self._validasi_transaksi(jenis, jumlah, dompet_id, tujuan, kategori)
        for t in self.d["transaksi"]:
            if t["id"] == trx_id:
                t.update(jenis=jenis, tanggal=tanggal, jumlah=int(jumlah), dompet=dompet_id,
                         tujuan=tujuan if jenis == "transfer" else None,
                         kategori="Transfer" if jenis == "transfer" else kategori,
                         anggota=anggota, catatan=catatan.strip())
                break
        self.simpan()

    def hapus_transaksi(self, trx_id):
        self.d["transaksi"] = [t for t in self.d["transaksi"] if t["id"] != trx_id]
        self.simpan()

    def transaksi_bulan(self, tahun, bulan, jenis=None):
        awalan = f"{tahun:04d}-{bulan:02d}"
        hasil = [t for t in self.d["transaksi"]
                 if t["tanggal"].startswith(awalan) and (jenis is None or t["jenis"] == jenis)]
        hasil.sort(key=lambda t: (t["tanggal"], t.get("dibuat", "")), reverse=True)
        return hasil

    # ---- ringkasan
    def ringkasan(self, tahun, bulan):
        masuk = keluar = 0
        per_kat, per_anggota, per_kat_masuk = {}, {}, {}
        for t in self.transaksi_bulan(tahun, bulan):
            if t["jenis"] == "masuk":
                masuk += t["jumlah"]
                per_kat_masuk[t["kategori"]] = per_kat_masuk.get(t["kategori"], 0) + t["jumlah"]
            elif t["jenis"] == "keluar":
                keluar += t["jumlah"]
                per_kat[t["kategori"]] = per_kat.get(t["kategori"], 0) + t["jumlah"]
                a = t.get("anggota") or "(tanpa nama)"
                per_anggota[a] = per_anggota.get(a, 0) + t["jumlah"]
        return {
            "masuk": masuk, "keluar": keluar, "selisih": masuk - keluar,
            "per_kategori": dict(sorted(per_kat.items(), key=lambda x: -x[1])),
            "per_kategori_masuk": dict(sorted(per_kat_masuk.items(), key=lambda x: -x[1])),
            "per_anggota": dict(sorted(per_anggota.items(), key=lambda x: -x[1])),
        }

    def ringkasan_tahun(self, tahun):
        return [(b, self.ringkasan(tahun, b)["masuk"], self.ringkasan(tahun, b)["keluar"])
                for b in range(1, 13)]

    def rata_pengeluaran(self, tahun, bulan, n=3):
        """Rata-rata pengeluaran bulanan dari n bulan terakhir (yang ada datanya)."""
        nilai, y, m = [], tahun, bulan
        for _ in range(n):
            k = self.ringkasan(y, m)["keluar"]
            if k > 0:
                nilai.append(k)
            m -= 1
            if m == 0:
                m, y = 12, y - 1
        return int(sum(nilai) / len(nilai)) if nilai else 0

    def tren_bulan(self, tahun, bulan, n=6):
        """Daftar (label, masuk, keluar) untuk n bulan terakhir sampai bulan ini."""
        hasil, y, m = [], tahun, bulan
        for _ in range(n):
            r = self.ringkasan(y, m)
            hasil.append((NAMA_BULAN[m - 1][:3], r["masuk"], r["keluar"]))
            m -= 1
            if m == 0:
                m, y = 12, y - 1
        return hasil[::-1]

    def skor_kesehatan(self, tahun, bulan):
        """Skor 0-100: rasio tabungan (40) + disiplin anggaran (30) + dana darurat (30)."""
        r = self.ringkasan(tahun, bulan)
        if r["masuk"] == 0 and r["keluar"] == 0:
            return None
        if r["masuk"] > 0:
            rasio = r["selisih"] / r["masuk"]
            p1 = max(0.0, min(rasio / 0.2, 1.0)) * 40
        else:
            rasio, p1 = None, 0.0
        status = self.status_anggaran(tahun, bulan)
        if status:
            lewat = sum(1 for x in status if x["persen"] > 1) / len(status)
            p2 = (1 - lewat) * 30
        else:
            p2 = 15.0
        rata = self.rata_pengeluaran(tahun, bulan)
        if rata > 0:
            bulan_dana = max(self.total_saldo(), 0) / rata
            p3 = min(bulan_dana / 6, 1.0) * 30
        else:
            bulan_dana, p3 = None, 15.0
        skor = int(round(p1 + p2 + p3))
        label = ("Sangat sehat" if skor >= 80 else "Sehat" if skor >= 60
                 else "Cukup" if skor >= 40 else "Perlu perhatian")
        return {"skor": skor, "label": label, "rasio": rasio, "bulan_dana": bulan_dana,
                "p1": p1, "p2": p2, "p3": p3}

    # ---- anggaran
    def set_anggaran(self, kategori, batas):
        if batas <= 0:
            self.d["anggaran"].pop(kategori, None)
        else:
            self.d["anggaran"][kategori] = int(batas)
        self.simpan()

    def status_anggaran(self, tahun, bulan):
        terpakai = self.ringkasan(tahun, bulan)["per_kategori"]
        hasil = []
        for kat, batas in self.d["anggaran"].items():
            pakai = terpakai.get(kat, 0)
            hasil.append({"kategori": kat, "batas": batas, "terpakai": pakai,
                          "sisa": batas - pakai, "persen": pakai / batas if batas else 0})
        hasil.sort(key=lambda x: -x["persen"])
        return hasil

    # ---- tabungan
    def tambah_tabungan(self, nama, target, tenggat="", terkumpul=0):
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama target wajib diisi.")
        self.d["tabungan"].append({"id": _id(), "nama": nama, "target": int(target),
                                   "terkumpul": int(terkumpul), "tenggat": tenggat})
        self.simpan()

    def ubah_tabungan(self, tid, nama, target, tenggat=""):
        for s in self.d["tabungan"]:
            if s["id"] == tid:
                if not nama.strip():
                    raise ValueError("Nama target wajib diisi.")
                s.update(nama=nama.strip(), target=int(target), tenggat=tenggat)
        self.simpan()

    def hapus_tabungan(self, tid):
        self.d["tabungan"] = [s for s in self.d["tabungan"] if s["id"] != tid]
        self.simpan()

    def setor_tabungan(self, tid, jumlah, tanggal, dompet_id=""):
        """Tambah setoran; jika dompet_id diisi, saldo dompet ikut berkurang."""
        for s in self.d["tabungan"]:
            if s["id"] == tid:
                s["terkumpul"] += int(jumlah)
                if dompet_id:
                    self.tambah_transaksi("keluar", tanggal, jumlah, dompet_id, "Tabungan",
                                          catatan=f"Setoran: {s['nama']}")
                else:
                    self.simpan()
                return

    # ---- hutang & piutang
    def tambah_utang(self, jenis, nama, total, jatuh_tempo="", catatan=""):
        if not nama.strip():
            raise ValueError("Nama pihak wajib diisi.")
        self.d["utang"].append({"id": _id(), "jenis": jenis, "nama": nama.strip(),
                                "total": int(total), "dibayar": 0,
                                "jatuh_tempo": jatuh_tempo, "catatan": catatan.strip()})
        self.simpan()

    def hapus_utang(self, uid):
        self.d["utang"] = [u for u in self.d["utang"] if u["id"] != uid]
        self.simpan()

    def bayar_utang(self, uid, jumlah, tanggal, dompet_id=""):
        for u in self.d["utang"]:
            if u["id"] == uid:
                sisa = u["total"] - u["dibayar"]
                if jumlah > sisa:
                    raise ValueError(f"Melebihi sisa ({rp(sisa)}).")
                u["dibayar"] += int(jumlah)
                if dompet_id:
                    if u["jenis"] == "hutang":
                        self.tambah_transaksi("keluar", tanggal, jumlah, dompet_id,
                                              "Cicilan & Hutang", catatan=f"Bayar hutang: {u['nama']}")
                    else:
                        self.tambah_transaksi("masuk", tanggal, jumlah, dompet_id,
                                              "Pelunasan Piutang", catatan=f"Terima dari: {u['nama']}")
                else:
                    self.simpan()
                return

    def total_utang(self):
        hutang = sum(u["total"] - u["dibayar"] for u in self.d["utang"] if u["jenis"] == "hutang")
        piutang = sum(u["total"] - u["dibayar"] for u in self.d["utang"] if u["jenis"] == "piutang")
        return hutang, piutang

    # ---- laporan & ekspor
    def laporan_teks(self, tahun, bulan):
        r = self.ringkasan(tahun, bulan)
        baris = [f"LAPORAN KEUANGAN KELUARGA - {NAMA_BULAN[bulan-1]} {tahun}", "=" * 40,
                 f"Pemasukan   : {rp(r['masuk'])}", f"Pengeluaran : {rp(r['keluar'])}",
                 f"Selisih     : {rp(r['selisih'])}"]
        if r["masuk"] > 0:
            baris.append(f"Rasio tabung: {r['selisih'] / r['masuk'] * 100:.0f}% dari pemasukan")
        if r["per_kategori_masuk"]:
            baris += ["", "PEMASUKAN PER KATEGORI"]
            baris += [f"- {k}: {rp(v)}" for k, v in r["per_kategori_masuk"].items()]
        if r["per_kategori"]:
            baris += ["", "PENGELUARAN PER KATEGORI"]
            for k, v in r["per_kategori"].items():
                baris.append(f"- {k}: {rp(v)} ({v / r['keluar'] * 100:.0f}%)")
        if r["per_anggota"]:
            baris += ["", "PENGELUARAN PER ANGGOTA"]
            baris += [f"- {k}: {rp(v)}" for k, v in r["per_anggota"].items()]
        status = self.status_anggaran(tahun, bulan)
        if status:
            baris += ["", "ANGGARAN"]
            for s in status:
                tanda = "LEWAT" if s["sisa"] < 0 else "aman"
                baris.append(f"- {s['kategori']}: {rp(s['terpakai'])} / {rp(s['batas'])} [{tanda}]")
        baris += ["", "SALDO DOMPET"]
        baris += [f"- {w['nama']}: {rp(self.saldo_dompet(w['id']))}" for w in self.d["dompet"]]
        baris.append(f"Total saldo: {rp(self.total_saldo())}")
        hutang, piutang = self.total_utang()
        if hutang or piutang:
            baris += ["", f"Sisa hutang   : {rp(hutang)}", f"Sisa piutang  : {rp(piutang)}"]
        return "\n".join(baris)

    def csv_teks(self, tahun=None, bulan=None):
        """Semua transaksi (atau satu bulan) dalam format CSV (bisa dibuka di Excel)."""
        out = io.StringIO()
        w = csv.writer(out, delimiter=";")
        w.writerow(["Tanggal", "Jenis", "Kategori", "Jumlah", "Dompet", "Dompet Tujuan",
                    "Anggota", "Catatan"])
        data = (self.transaksi_bulan(tahun, bulan) if tahun and bulan
                else sorted(self.d["transaksi"], key=lambda t: t["tanggal"]))
        for t in data:
            w.writerow([t["tanggal"], JENIS_LABEL[t["jenis"]], t["kategori"], t["jumlah"],
                        self.nama_dompet(t["dompet"]),
                        self.nama_dompet(t["tujuan"]) if t.get("tujuan") else "",
                        t.get("anggota", ""), t.get("catatan", "")])
        return out.getvalue()

    def ekspor_csv_file(self, tahun=None, bulan=None):
        folder = os.path.dirname(self.path)
        nama = "transaksi_%s.csv" % (f"{tahun}-{bulan:02d}" if tahun and bulan else "semua")
        path = os.path.join(folder, nama)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            f.write(self.csv_teks(tahun, bulan))
        return path

    def ekspor_json(self):
        return json.dumps(self.d, ensure_ascii=False)

    def impor_json(self, teks):
        try:
            data = json.loads(teks)
        except json.JSONDecodeError:
            raise ValueError("Teks cadangan tidak valid (bukan JSON).")
        if not isinstance(data, dict) or "transaksi" not in data or "dompet" not in data:
            raise ValueError("Data cadangan tidak dikenali.")
        self.d = self._lengkapi(data)
        self.simpan()

    def reset(self):
        pin = self.d["pengaturan"]
        self.d = data_awal()
        self.d["pengaturan"] = pin
        self.simpan()

    # ---- pengaturan / PIN
    def set_gelap(self, nilai):
        self.d["pengaturan"]["gelap"] = bool(nilai)
        self.simpan()

    def set_pin(self, pin):
        if pin and not re.fullmatch(r"\d{4,6}", pin):
            raise ValueError("PIN harus 4-6 angka.")
        self.d["pengaturan"]["pin"] = _hash_pin(pin) if pin else ""
        self.simpan()

    def punya_pin(self):
        return bool(self.d["pengaturan"].get("pin"))

    def cek_pin(self, pin):
        return _hash_pin(pin) == self.d["pengaturan"].get("pin")
