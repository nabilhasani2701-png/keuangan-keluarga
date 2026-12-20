"""Warna, gradien, ikon kategori, dan tips untuk tampilan aplikasi."""
import flet as ft

PRIMER = "#00897B"
PRIMER_TERANG = "#26C6B0"
PRIMER_GELAP = "#004D40"
HIJAU = "#16A765"
MERAH = "#E5484D"
BIRU = "#3B82F6"
ORANYE = "#F59E0B"
UNGU = "#8B5CF6"
PUTIH = "#FFFFFF"

GRADIEN_UTAMA = ft.LinearGradient(
    begin=ft.alignment.top_left, end=ft.alignment.bottom_right,
    colors=[PRIMER_TERANG, PRIMER, PRIMER_GELAP])

# pasangan warna gradien untuk kartu dompet / target (berputar)
PASANGAN_GRADIEN = [("#00B09B", "#00695C"), ("#4776E6", "#1E3A8A"), ("#F7971E", "#C2410C"),
                    ("#8E2DE2", "#4A00E0"), ("#EC4899", "#9D174D"), ("#11998E", "#0F5132")]


def gradien(i):
    a, b = PASANGAN_GRADIEN[i % len(PASANGAN_GRADIEN)]
    return ft.LinearGradient(begin=ft.alignment.top_left, end=ft.alignment.bottom_right, colors=[a, b])


_I = ft.Icons
GAYA_KATEGORI = {
    "Makanan & Belanja": (_I.SHOPPING_BASKET, "#F59E0B"),
    "Transportasi": (_I.DIRECTIONS_CAR, "#3B82F6"),
    "Listrik, Air & Internet": (_I.BOLT, "#EAB308"),
    "Pulsa & Data": (_I.PHONE_ANDROID, "#06B6D4"),
    "Cicilan & Hutang": (_I.CREDIT_CARD, "#EF4444"),
    "Pendidikan": (_I.SCHOOL, "#8B5CF6"),
    "Kesehatan": (_I.FAVORITE, "#EC4899"),
    "Pakaian": (_I.CHECKROOM, "#F472B6"),
    "Hiburan": (_I.SPORTS_ESPORTS, "#A855F7"),
    "Rumah Tangga": (_I.HOME, "#10B981"),
    "Zakat & Sedekah": (_I.VOLUNTEER_ACTIVISM, "#14B8A6"),
    "Tabungan": (_I.SAVINGS, "#22C55E"),
    "Asuransi": (_I.SHIELD, "#6366F1"),
    "Lain-lain": (_I.MORE_HORIZ, "#94A3B8"),
    "Gaji": (_I.PAYMENTS, "#16A34A"),
    "Usaha": (_I.STOREFRONT, "#0EA5E9"),
    "Bonus": (_I.CARD_GIFTCARD, "#F59E0B"),
    "Hadiah": (_I.REDEEM, "#EC4899"),
    "Pelunasan Piutang": (_I.HANDSHAKE, "#14B8A6"),
    "Transfer": (_I.SWAP_HORIZ, BIRU),
}
_CADANGAN = ["#0EA5E9", "#F97316", "#84CC16", "#D946EF", "#14B8A6", "#F43F5E", "#6366F1", "#EAB308"]


def gaya_kategori(nama):
    """(ikon, warna) untuk sebuah kategori; kategori buatan sendiri dapat warna otomatis."""
    if nama in GAYA_KATEGORI:
        return GAYA_KATEGORI[nama]
    return _I.LABEL, _CADANGAN[sum(map(ord, nama)) % len(_CADANGAN)]


WARNA_JENIS = {"masuk": HIJAU, "keluar": MERAH, "transfer": BIRU}
IKON_JENIS = {"masuk": _I.ADD_CIRCLE, "keluar": _I.REMOVE_CIRCLE, "transfer": _I.SWAP_HORIZ}
LABEL_JENIS = {"masuk": "Pemasukan", "keluar": "Pengeluaran", "transfer": "Transfer"}

TIPS = [
    "Catat pengeluaran segera setelah belanja, jangan menunggu malam hari.",
    "Pakai aturan 50/30/20: 50% kebutuhan, 30% keinginan, 20% tabungan.",
    "Bayar diri sendiri dulu: sisihkan tabungan di awal bulan, bukan sisa akhir bulan.",
    "Dana darurat ideal: 6 kali pengeluaran bulanan (keluarga dengan 1 penghasilan: 9–12 kali).",
    "Bandingkan harga dan buat daftar belanja agar tidak membeli barang yang tidak perlu.",
    "Lunasi hutang dengan bunga paling tinggi lebih dulu.",
    "Tunda pembelian keinginan 24 jam. Banyak yang ternyata tidak jadi dibeli.",
    "Libatkan seluruh anggota keluarga dalam menyusun anggaran bulanan.",
    "Sisihkan dana khusus untuk zakat, sedekah, dan kebutuhan tahunan (pajak, sekolah).",
    "Tinjau laporan bulanan bersama pasangan, cukup 15 menit setiap awal bulan.",
    "Cicilan sebaiknya tidak lebih dari 30% penghasilan.",
    "Pisahkan rekening tabungan dari rekening belanja agar tidak tergoda memakainya.",
    "Tagihan rutin (listrik, internet) lebih hemat jika dibayar sebelum jatuh tempo.",
    "Hal kecil yang rutin (jajan, pulsa, langganan) sering menjadi kebocoran terbesar.",
]
