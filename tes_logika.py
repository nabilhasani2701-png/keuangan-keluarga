import os, tempfile, sys
sys.path.insert(0, "src")
from data import *

p = os.path.join(tempfile.mkdtemp(), "t.json")
k = Keuangan(p)
tunai = k.d["dompet"][0]["id"]
k.tambah_dompet("BCA", 1_000_000)
bca = [w for w in k.d["dompet"] if w["nama"] == "BCA"][0]["id"]
assert parse_uang("Rp 1.500.000") == 1500000
assert parse_tanggal("25/12/2026") == "2026-12-25"
k.tambah_transaksi("masuk", "2026-12-01", 5_000_000, bca, "Gaji", "Ayah")
k.tambah_transaksi("keluar", "2026-12-02", 300_000, tunai, "Makanan & Belanja", "Ibu", "pasar")
k.tambah_transaksi("transfer", "2026-12-03", 500_000, bca, tujuan=tunai)
assert k.saldo_dompet(bca) == 5_500_000
assert k.saldo_dompet(tunai) == 200_000
assert k.total_saldo() == 5_700_000
r = k.ringkasan(2026, 12)
assert r["masuk"] == 5_000_000 and r["keluar"] == 300_000 and r["selisih"] == 4_700_000
k.set_anggaran("Makanan & Belanja", 250_000)
s = k.status_anggaran(2026, 12)[0]
assert s["sisa"] == -50_000 and s["persen"] > 1
k.tambah_tabungan("Haji", 50_000_000)
k.setor_tabungan(k.d["tabungan"][0]["id"], 1_000_000, "2026-12-05", bca)
assert k.d["tabungan"][0]["terkumpul"] == 1_000_000 and k.saldo_dompet(bca) == 4_500_000
k.tambah_utang("hutang", "Bank", 2_000_000)
k.bayar_utang(k.d["utang"][0]["id"], 500_000, "2026-12-06", tunai)
assert k.total_utang() == (1_500_000, 0)
try: k.bayar_utang(k.d["utang"][0]["id"], 9_000_000, "2026-12-06"); assert False
except ValueError: pass
try: k.hapus_dompet(bca); assert False
except ValueError: pass
assert "LAPORAN" in k.laporan_teks(2026, 12)
assert k.csv_teks(2026, 12).count("\n") >= 4
k2 = Keuangan(p); assert len(k2.d["transaksi"]) == len(k.d["transaksi"])
k2.impor_json(k.ekspor_json())
k.set_pin("1234"); assert k.cek_pin("1234") and not k.cek_pin("0000")
print(rp(-1500000), k.rata_pengeluaran(2026, 12), "OK semua tes lulus")

# --- tes tambahan: tampilan
assert tanggal_panjang("2026-12-21").startswith("Senin, 21 Desember 2026")
assert rp_singkat(1_500_000) == "1,5 jt" and rp_singkat(250_000) == "250 rb" and rp_singkat(900) == "900"
t = k.tren_bulan(2026, 12)
assert len(t) == 6 and t[-1][0] == "Des" and t[-1][1] == 5_000_000
sk = k.skor_kesehatan(2026, 12)
assert 0 <= sk["skor"] <= 100 and sk["label"]
assert Keuangan(os.path.join(tempfile.mkdtemp(), "kosong.json")).skor_kesehatan(2026, 12) is None
print("tes tampilan OK, skor:", sk["skor"], sk["label"])
