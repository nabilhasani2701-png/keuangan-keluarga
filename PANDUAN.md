# 📘 PANDUAN LENGKAP — Aplikasi Keuangan Keluarga (versi 1.1)

Panduan ini ditulis untuk **pemula**. Ikuti urutan nomornya dan jangan melompati langkah.
Jika bingung, lihat **Bagian 9 (Masalah Umum)** atau **Bagian 10 (Tanya Jawab)**.

## Daftar Isi
1. Gambaran singkat: apa yang akan Anda dapatkan
2. Peta jalan: pilih jalur Anda
3. Menyiapkan komputer (Python + VS Code)
4. Membuka proyek & menjalankannya di VS Code
5. Membuat aplikasi HP (APK) — Cara A (di komputer) dan Cara B (otomatis di GitHub)
6. Membagikan dan memasang di HP
7. Cara menggunakan aplikasi (panduan tiap layar)
8. Alur kerja sehari-hari yang disarankan
9. Masalah umum dan solusinya
10. Tanya jawab (FAQ)
11. Istilah, struktur proyek, dan cara mengubah aplikasi

---

## 1. Gambaran singkat

**Keuangan Keluarga** adalah aplikasi pencatat keuangan berbahasa Indonesia. Fitur utama:

| Fitur | Fungsi |
|---|---|
| 🏠 Beranda | Total saldo, pemasukan/pengeluaran bulan ini, **skor kesehatan keuangan**, grafik donat pengeluaran, tren 6 bulan, kartu dompet, tips harian |
| 🧾 Transaksi | Catat pemasukan, pengeluaran, transfer antar dompet; dikelompokkan per tanggal; cari & filter |
| 🎯 Anggaran | Batas belanja per kategori tiap bulan, dengan bar warna hijau → oranye → merah |
| 🐷 Tabungan | Target tabungan, setoran, saran tabungan per bulan, kalkulator dana darurat |
| 🤝 Hutang & Piutang | Catat cicilan/pinjaman, bayar sebagian, pantau sisa |
| 📊 Laporan | Ringkasan bulanan & tahunan, salin ke WhatsApp, ekspor CSV (Excel) |
| 👛 Dompet, 👨‍👩‍👧 Anggota, 🏷️ Kategori | Semua bisa Anda atur sendiri |
| 🔒 Keamanan | Kunci PIN dengan keypad, mode gelap, sembunyikan saldo |
| 💾 Cadangan | Salin/pulihkan seluruh data sebagai teks |

Data tersimpan **offline** di perangkat Anda. Tidak ada akun, tidak ada internet yang dibutuhkan untuk memakai aplikasi.

---

## 2. Peta jalan — pilih jalur Anda

```
Mau cuma COBA dulu di komputer?        → Bagian 3 → 4          (±20 menit)
Mau aplikasi di HP Android?            → Bagian 3 → 4 → 5 → 6  (±1–2 jam, sebagian besar menunggu)
Tidak mau memasang Android SDK?        → pilih Bagian 5 CARA B (GitHub)
Pakai iPhone?                          → lihat Bagian 6.4
```

Yang Anda butuhkan: komputer (Windows 10/11, Mac, atau Linux), internet saat memasang, dan HP Android (untuk jalur HP).

---

## 3. Menyiapkan komputer (sekali saja)

### 3.1 Memasang Python
1. Buka https://www.python.org/downloads/ → klik tombol kuning **Download Python 3.x** (pilih versi **3.10 sampai 3.13**).
2. Jalankan file yang diunduh.
3. ⚠️ **PENTING (Windows):** pada layar pertama, **centang kotak "Add python.exe to PATH"** di bagian bawah, baru klik **Install Now**.
4. Tunggu sampai muncul "Setup was successful" → **Close**.
5. Cek: buka **Command Prompt** (tekan tombol Windows, ketik `cmd`, Enter), ketik:
   ```
   python --version
   ```
   Harus muncul tulisan seperti `Python 3.12.x`. Di Mac/Linux gunakan `python3 --version`.
   Jika muncul "not recognized", pasang ulang Python dan pastikan langkah 3 dilakukan.

### 3.2 Memasang VS Code
1. Buka https://code.visualstudio.com/ → **Download** → jalankan → **Next** terus → **Install**.
2. Buka VS Code. Klik ikon **Extensions** (empat kotak) di bar kiri, atau tekan `Ctrl+Shift+X`.
3. Ketik **Python**, pilih yang dari **Microsoft** → **Install**.
4. (Opsional) pasang juga **Indonesian Language Pack** bila ingin menu VS Code berbahasa Indonesia.

---

## 4. Membuka proyek & menjalankannya di VS Code

### 4.1 Ekstrak dan buka
1. Letakkan `keuangan_keluarga.zip` di tempat mudah, mis. Documents. Klik kanan → **Extract All…** → Extract.
   (Jangan jalankan dari dalam ZIP; harus diekstrak dulu.)
2. Di VS Code: **File → Open Folder…** → pilih folder **keuangan_keluarga** (yang berisi `src` dan `pyproject.toml`) → **Select Folder**.
3. Jika muncul "Do you trust the authors?", pilih **Yes, I trust the authors**.

### 4.2 Membuka terminal di VS Code
Menu **Terminal → New Terminal** (atau tekan ``Ctrl+` ``). Panel terminal muncul di bawah.

### 4.3 Menjalankan — Windows
Ketik perintah satu per satu, tekan Enter setelah tiap baris:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
flet run src/main.py
```
Penjelasan tiap baris:
- `python -m venv .venv` → membuat "ruang kerja" Python khusus proyek ini (sekali saja).
- `.venv\Scripts\activate` → mengaktifkannya. Berhasil jika di awal baris muncul `(.venv)`.
- `pip install -r requirements.txt` → memasang Flet (butuh internet, ±1–3 menit).
- `flet run src/main.py` → membuka jendela aplikasi.

Jika `activate` ditolak dengan tulisan merah "running scripts is disabled":
```
Set-ExecutionPolicy -Scope Process Bypass
.venv\Scripts\activate
```

### 4.4 Menjalankan — Mac / Linux
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flet run src/main.py
```

### 4.5 Jalan pintas
- Windows: klik dua kali **jalankan_windows.bat**.
- Mac/Linux: `./jalankan_mac_linux.sh` (jika ditolak: `chmod +x jalankan_mac_linux.sh`).

### 4.6 Hasilnya
Jendela aplikasi (berbentuk HP) muncul. Setiap kali Anda **menyimpan** perubahan kode (`Ctrl+S`), aplikasi menyegarkan diri otomatis. Tutup jendela atau tekan `Ctrl+C` di terminal untuk berhenti.

### 4.7 (Opsional) Tes otomatis perhitungan
```
python tes_logika.py
```
Hasil yang benar: `OK semua tes lulus` dan `tes tampilan OK`.

---

## 5. Membuat aplikasi HP (file APK)

APK adalah file pemasangan aplikasi Android. Ada dua cara; pilih salah satu.

### CARA A — Dibangun di komputer Anda
**Syarat:** Java JDK 17, ±10 GB ruang kosong, internet stabil.

1. **Pasang Java JDK 17:** https://adoptium.net/ → pilih **Temurin 17 (LTS)** → unduh & pasang (centang opsi *Set JAVA_HOME* dan *Add to PATH* bila ada). Cek: `java -version` → harus berisi `17`.
2. **Windows saja:** aktifkan **Developer Mode** → Settings → System → For developers → **Developer Mode: On**.
3. Di terminal VS Code (dengan `(.venv)` aktif), jalankan:
   ```
   flet build apk
   ```
4. Jika ditanya soal memasang Flutter/Android SDK, jawab **Y** (ya). Proses pertama **15–40 menit** dan mengunduh beberapa GB. Biarkan sampai selesai; jangan menutup terminal.
5. Selesai bila muncul tulisan seperti *"Successfully built"*. File ada di folder:
   ```
   build/apk/app-release.apk   (nama bisa sedikit berbeda)
   ```
6. Untuk file lebih kecil per jenis HP, gunakan: `flet build apk --split-per-abi` (akan menghasilkan beberapa APK; HP modern umumnya memakai yang `arm64-v8a`).

### CARA B — Dibangun otomatis di GitHub (paling mudah, tanpa Android SDK)
1. Buat akun gratis di https://github.com → klik **+** (kanan atas) → **New repository** → beri nama `keuangan-keluarga` → pilih **Private** → **Create repository**.
2. Di halaman repository klik **uploading an existing file**. Tarik (drag) **seluruh isi** folder proyek ke kotak unggah.
   ⚠️ Folder tersembunyi `.github` harus ikut. Di Windows File Explorer: tab **View → Show → Hidden items** agar folder `.github` terlihat. Jika sulit mengunggah folder lewat browser, pakai **GitHub Desktop** (https://desktop.github.com/) → *Add local repository* → *Publish*.
3. Klik **Commit changes**.
4. Buka tab **Actions** → di kiri pilih **Build APK** → tombol **Run workflow** → **Run workflow** (hijau).
   (Jika diminta, klik "I understand my workflows, go ahead and enable them".)
5. Tunggu ±10–20 menit sampai ada tanda centang hijau ✅. Jika silang merah ❌, klik run tersebut → baca pesan galat (lihat Bagian 9).
6. Klik run yang hijau → gulir ke bawah ke **Artifacts** → unduh **keuangan-keluarga-apk** (berbentuk ZIP) → ekstrak → di dalamnya ada file `.apk`.

> Catatan jujur: konfigurasi build ini mengikuti dokumentasi Flet 0.28.3, tetapi **belum diuji langsung sampai menjadi APK** oleh pembuatnya. Bila gagal, salin pesan galatnya dan cari solusinya, atau minta bantuan di percakapan ini.

### Mengganti nama, ikon, dan versi (opsional)
- Nama aplikasi/versi: ubah `pyproject.toml` (`product`, `version`).
- Ikon: ganti `src/assets/icon.png` (gambar PNG persegi 512×512).
Lalu bangun ulang.

---

## 6. Membagikan dan memasang di HP

### 6.1 Membagikan APK
- **Google Drive (disarankan):** unggah APK → klik kanan → **Bagikan** → *Siapa saja yang memiliki link* → **Salin link** → kirim lewat WhatsApp.
- **WhatsApp langsung:** jika file `.apk` ditolak, kompres jadi `.zip` dulu (klik kanan → Send to → Compressed folder). Penerima mengekstrak ZIP di HP (aplikasi *Files by Google* / *My Files*).
- **Kabel USB / Bluetooth / Nearby Share** juga bisa.

### 6.2 Memasang di HP Android (untuk Anda dan penerima)
1. Unduh/terima file APK di HP.
2. Buka **File Manager → Download** → ketuk file APK.
3. Muncul pesan *"Untuk keamanan, ponsel tidak diizinkan memasang aplikasi dari sumber ini"* → ketuk **Setelan** → aktifkan **Izinkan dari sumber ini** untuk aplikasi yang Anda pakai (Chrome / Files / WhatsApp) → tekan Kembali.
4. Ketuk **Pasang / Install**.
5. Jika Google Play Protect memperingatkan, ketuk **Detail** → **Tetap pasang / Install anyway**. Peringatan ini normal untuk aplikasi buatan sendiri yang tidak dari Play Store.
6. Ketuk **Buka**. Ikon "Rp" hijau muncul di layar aplikasi.

### 6.3 Memperbarui versi
Pasang APK versi baru **di atas** yang lama (tanpa mencopot) — data tetap aman selama aplikasi tidak dicopot dan tanda tangan sama. **Tetap buat cadangan dulu.**

### 6.4 iPhone
File APK tidak bisa dipasang di iPhone. Pilihan: (1) pakai aplikasi di komputer; (2) bangun versi web dengan `flet publish src/main.py` lalu unggah ke hosting; (3) aplikasi iOS memerlukan Mac + akun Apple Developer berbayar.

### 6.5 Mencoba cepat tanpa APK (opsional)
Pasang aplikasi **Flet** dari Play Store, lalu di komputer jalankan `flet run --android src/main.py` dan pindai kode QR (HP dan komputer harus satu Wi‑Fi).

---

## 7. Cara menggunakan aplikasi (tiap layar)

**Format yang dipakai di seluruh aplikasi**
- **Uang:** ketik angka saja, mis. `1500000` atau `1.500.000`.
- **Tanggal:** `HH-BB-TTTT`, mis. `25-12-2026`. Tombol cepat **Hari ini** dan **Kemarin** tersedia.
- **Menu bawah:** Beranda · Transaksi · Anggaran · Tabungan · Menu.
- **Tombol bulat hijau (Catat / Anggaran / Target)** di kanan bawah = tambah data di layar tersebut.
- **Panah ‹ ›** di header = pindah bulan. Ketuk nama bulan untuk kembali ke bulan ini.

### 7.1 Pengaturan awal (lakukan sekali, ±5 menit)
Di **Beranda** ada kartu *"Mulai dalam 4 langkah"* — ketuk tiap barisnya:
1. **Atur saldo awal dompet** → ketuk dompet **Tunai** → isi uang tunai yang Anda pegang sekarang → Simpan. Tambah dompet lain (BCA, BRI, DANA, GoPay…) dengan tombol **Dompet**; isi saldo awal sesuai saldo di rekening/e-wallet hari ini.
2. **Tambahkan anggota keluarga** → tombol **Anggota** → ketik nama (mis. Ayah, Ibu, Kakak).
3. **Catat transaksi pertama.**
4. **Buat anggaran bulanan.**

### 7.2 Beranda
- **Header hijau:** sapaan, bulan aktif, **Total saldo** semua dompet. Ikon mata 👁 menyembunyikan angka saldo (berguna saat HP dilihat orang lain). Ikon bulan/matahari = ganti tema.
- **4 tombol cepat:** Pemasukan, Pengeluaran, Transfer, Laporan.
- **Skor kesehatan keuangan (0–100):** gabungan tiga hal — rasio menabung (maks 40 poin; target ≥20% dari pemasukan), disiplin anggaran (30), dan dana darurat (30; target 6 bulan pengeluaran).
  Label: ≥80 *Sangat sehat*, ≥60 *Sehat*, ≥40 *Cukup*, di bawahnya *Perlu perhatian*.
- **Dompet:** kartu berwarna yang bisa digeser ke samping.
- **Perhatian anggaran:** muncul bila ada kategori yang sudah ≥80% terpakai.
- **Donat pengeluaran:** porsi tiap kategori. **Tren 6 bulan:** batang hijau = masuk, merah = keluar.
- **Tips hari ini** dan **Transaksi terakhir.**

### 7.3 Mencatat transaksi
1. Tekan tombol hijau **Catat** (atau tombol cepat di Beranda).
2. Pilih jenis: **Pengeluaran** (merah) / **Pemasukan** (hijau) / **Transfer** (biru).
3. Isi **Jumlah** — atau ketuk chip **+10 rb, +20 rb, +50 rb, +100 rb, +500 rb** (menambah jumlah; ketuk berulang untuk menjumlahkan).
4. Pilih **kategori** (kotak berwarna dengan ikon).
5. Atur tanggal (default hari ini), pilih **Dompet** sumber uang, **Anggota** (opsional), dan **Catatan** (opsional, mis. "beras 5 kg").
6. Tekan **Simpan**. Muncul notifikasi "Transaksi disimpan ✔".

**Transfer antar dompet** (mis. tarik tunai dari BCA): pilih jenis Transfer → **Dari dompet** BCA → **Ke dompet** Tunai → jumlah. Transfer **tidak** dihitung sebagai pemasukan/pengeluaran, hanya memindahkan saldo.

**Mengubah / menghapus:** ketuk baris transaksi → ubah → Simpan, atau tombol **Hapus** (merah) di kiri bawah dialog.

### 7.4 Layar Transaksi
Header menampilkan total **Masuk** dan **Keluar** bulan itu. Di bawahnya: tombol filter **Semua / Masuk / Keluar**, kolom **Cari** (kategori, catatan, atau nama anggota), lalu daftar yang dikelompokkan per tanggal, lengkap dengan total harian.

### 7.5 Anggaran
1. Tekan **Anggaran** → pilih kategori → isi batas per bulan → Simpan.
2. Bar berubah **hijau** (aman) → **oranye** (≥80%) → **merah** (lewat batas).
3. Ketuk kartu untuk mengubah. Isi **0** untuk menghapus anggaran.
4. Anggaran berlaku **setiap bulan** (tidak perlu dibuat ulang).
Contoh anggaran keluarga: Makanan & Belanja 2.000.000, Transportasi 500.000, Listrik/Air/Internet 600.000, Hiburan 300.000.

### 7.6 Tabungan & dana darurat
1. **Target** → isi nama (mis. Umroh), jumlah, dan tanggal tujuan (opsional).
2. Tombol **Setor** → isi jumlah. Pilih dompet di kolom *"Ambil dari dompet"* bila uang benar-benar keluar dari dompet tersebut (saldo dompet berkurang dan tercatat sebagai pengeluaran kategori *Tabungan*). Pilih *"jangan kurangi saldo"* bila tabungan ada di luar dompet yang dicatat.
3. Aplikasi menghitung **berapa yang perlu ditabung per bulan** agar target tercapai tepat waktu.
4. Kartu **Kalkulator dana darurat** muncul otomatis setelah ada data pengeluaran: ideal = 6 × rata-rata pengeluaran bulanan.

### 7.7 Hutang & Piutang (Menu → Hutang & Piutang)
- **Hutang** = Anda berutang (KPR, kartu kredit, pinjaman). **Piutang** = orang lain berutang kepada Anda.
- Tekan **Bayar / Terima** untuk mencatat cicilan. Pilih dompet agar saldo dan transaksi ikut tercatat otomatis (kategori *Cicilan & Hutang* atau *Pelunasan Piutang*).
- Bar menunjukkan kemajuan pelunasan; label *Lunas* muncul saat selesai.

### 7.8 Laporan (Menu → Laporan)
- Ringkasan bulan terpilih: pemasukan, pengeluaran, selisih, rasio tabungan, per kategori (dengan %), per anggota, status anggaran, saldo dompet, sisa hutang/piutang.
- **Salin laporan** → buka WhatsApp → tempel (paste) → kirim ke pasangan/keluarga.
- **Ekspor CSV** → file tersimpan di folder data aplikasi (lokasi tertera di Menu → Cadangan & Data) dan dapat dibuka di Excel.
- Di bawahnya ada **tabel ringkasan setahun**.

### 7.9 Dompet, Anggota, Kategori
- **Dompet:** ubah nama/saldo awal; hapus hanya bila belum dipakai transaksi.
- **Anggota:** hapus kapan saja (riwayat transaksi tetap menyimpan nama).
- **Kategori:** tambah kategori sendiri (pilih Pengeluaran/Pemasukan). Ketuk kategori untuk menghapus (hanya bila belum dipakai).

### 7.10 Pengaturan & keamanan
- **Mode gelap:** hemat baterai & nyaman di malam hari.
- **Kunci PIN:** Menu → Pengaturan → Aktifkan → ketik 4–6 angka. Saat membuka aplikasi muncul keypad; aplikasi terbuka otomatis begitu PIN benar (atau tekan ✔). Di Menu ada kartu **Kunci sekarang**.
  ⚠️ **PIN tidak bisa dipulihkan.** Jika lupa, data tidak bisa diakses kecuali Anda punya teks cadangan.

### 7.11 Cadangan & pemulihan (SANGAT DISARANKAN)
**Membuat cadangan:** Menu → Cadangan & Data → **Salin data cadangan** → buka WhatsApp/Email/Catatan → tempel dan kirim ke diri sendiri. Lakukan **seminggu sekali** atau setelah banyak mencatat.
**Memulihkan** (ganti HP / pasang ulang): pasang aplikasi → Menu → Cadangan & Data → tempel teks cadangan di kolom → **Pulihkan dari cadangan** → konfirmasi.
⚠️ Menghapus (uninstall) aplikasi dari HP **menghapus seluruh datanya**.

---

## 8. Alur kerja sehari-hari yang disarankan

| Kapan | Lakukan |
|---|---|
| Setiap habis belanja/bayar | Catat transaksi (10 detik) — jangan menumpuk |
| Setiap malam (opsional) | Lihat Beranda, cek *Perhatian anggaran* |
| Awal bulan | Cek **Laporan** bulan lalu bersama pasangan, sesuaikan **Anggaran**, setor **Tabungan** lebih dulu |
| Setiap minggu | **Salin data cadangan** dan kirim ke WhatsApp sendiri |
| Gajian | Catat Pemasukan → langsung setor tabungan & bayar cicilan → sisanya baru dibelanjakan |

Aturan populer **50/30/20**: 50% kebutuhan, 30% keinginan, 20% tabungan/pelunasan hutang.

---

## 9. Masalah umum dan solusinya

| Gejala | Penyebab | Solusi |
|---|---|---|
| `'python' is not recognized` | Python belum masuk PATH | Pasang ulang Python, centang **Add python.exe to PATH**; tutup & buka lagi VS Code |
| `'pip' is not recognized` | Idem | Gunakan `python -m pip install -r requirements.txt` |
| `'flet' is not recognized` | `.venv` belum aktif / Flet belum terpasang | Jalankan `.venv\Scripts\activate` lalu `pip install -r requirements.txt`; atau pakai `python -m flet run src/main.py` |
| `running scripts is disabled` (PowerShell) | Kebijakan eksekusi | `Set-ExecutionPolicy -Scope Process Bypass` lalu aktifkan lagi |
| `pip install` sangat lambat/gagal | Internet putus | Ulangi; coba jaringan lain |
| Jendela aplikasi tidak muncul | Proses lama masih jalan | Tekan `Ctrl+C`, jalankan lagi |
| `ModuleNotFoundError: data` | Dijalankan dari folder salah | Pastikan terminal berada di folder `keuangan_keluarga`; perintah `flet run src/main.py` |
| `flet build apk` meminta Flutter/SDK | Normal pada build pertama | Jawab **Y** dan tunggu |
| `flet build` error JAVA / `JAVA_HOME` | JDK 17 belum terpasang | Pasang Temurin 17, buka terminal baru, cek `java -version` |
| Error symlink/“Developer Mode” (Windows) | Developer Mode mati | Aktifkan Developer Mode lalu ulangi |
| Build GitHub ❌ | Berbagai | Buka run → klik langkah merah → baca 20 baris terakhir; pastikan folder `.github/workflows/build-apk.yml` & `pyproject.toml` ikut terunggah |
| APK “Aplikasi tidak terpasang” | Konflik versi/tanda tangan | Copot versi lama (setelah cadangan!) lalu pasang ulang |
| Tidak bisa memasang APK | Izin sumber tak dikenal | Lihat 6.2 langkah 3 |
| Saldo tidak sesuai | Saldo awal salah / lupa transfer | Cek Menu → Dompet (saldo awal) dan transaksi Transfer |
| Layar putih/berhenti di HP | Data rusak | Pulihkan dari teks cadangan; aplikasi otomatis menyimpan file rusak sebagai `.rusak` |
| Lupa PIN | — | Tidak bisa dipulihkan; hapus data aplikasi (Setelan HP → Aplikasi → Keuangan Keluarga → Hapus data) lalu Pulihkan dari cadangan (PIN lama tidak ikut bila Anda mematikannya sebelum cadangan) |

---

## 10. Tanya jawab (FAQ)

**Apakah data saya dikirim ke internet?** Tidak. Semua tersimpan di file lokal di perangkat.
**Bisa dipakai bersama pasangan di dua HP?** Tiap HP punya datanya sendiri. Cara praktis: satu HP sebagai "pencatat utama", atau saling berbagi **teks cadangan** secara berkala (Pulihkan menggantikan seluruh data).
**Bisa untuk mata uang lain?** Tampilannya Rupiah (Rp). Perlu mengubah fungsi `rp()` di `src/data.py`.
**Apakah gratis?** Ya, semua alat yang dipakai gratis.
**Bisa diunggah ke Play Store?** Bisa, tetapi butuh akun Google Play Developer (berbayar sekali) dan format AAB (`flet build aab`) serta penandatanganan rilis. Untuk keluarga, bagi APK saja sudah cukup.
**Bagaimana jika ganti HP?** Buat cadangan di HP lama → pasang APK di HP baru → Pulihkan.
**Berapa banyak transaksi yang kuat?** Ribuan transaksi masih lancar untuk pemakaian keluarga.

---

## 11. Istilah, struktur proyek, dan mengubah aplikasi

**Istilah**
- **Dompet:** tempat uang (tunai, rekening, e-wallet).
- **Selisih:** pemasukan − pengeluaran bulan itu.
- **Rasio menabung:** selisih ÷ pemasukan.
- **Dana darurat:** cadangan uang tunai untuk keadaan tak terduga.
- **APK:** file pemasangan aplikasi Android. **venv:** lingkungan Python khusus proyek.

**Struktur proyek**
```
keuangan_keluarga/
├─ src/
│  ├─ main.py          ← tampilan & alur aplikasi
│  ├─ tema.py          ← warna, gradien, ikon kategori, tips
│  ├─ data.py          ← penyimpanan & semua perhitungan
│  └─ assets/icon.png  ← ikon aplikasi
├─ pyproject.toml      ← nama/versi/pengaturan build APK
├─ requirements.txt    ← kebutuhan Python (flet==0.28.3)
├─ tes_logika.py       ← tes otomatis perhitungan
├─ jalankan_windows.bat / jalankan_mac_linux.sh
├─ .github/workflows/build-apk.yml   ← build APK otomatis di GitHub
└─ PANDUAN.md          ← file ini
```

**Mengubah aplikasi (contoh)**
- **Warna utama:** buka `src/tema.py`, ubah `PRIMER`, `PRIMER_TERANG`, `PRIMER_GELAP`.
- **Kategori bawaan:** `src/data.py` → daftar `KATEGORI_KELUAR` / `KATEGORI_MASUK` (hanya berlaku untuk data baru; untuk data lama pakai menu Kategori).
- **Tips harian:** `src/tema.py` → daftar `TIPS`.
- Setelah mengubah kode, simpan (`Ctrl+S`) — jendela `flet run` menyegarkan otomatis. Untuk HP, bangun ulang APK (Bagian 5) dan naikkan `version` di `pyproject.toml`.

Selamat mencoba, semoga keuangan keluarga makin tertata! 🌿
