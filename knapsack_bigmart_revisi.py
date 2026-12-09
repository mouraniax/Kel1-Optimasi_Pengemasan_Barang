"""
OPTIMASI PENGEMASAN BARANG  (Masalah Knapsack 0/1)  -- Dataset BigMart Sales
------------------------------------------------------------------------------
Tujuan : memilih barang yang dimasukkan ke kendaraan berkapasitas terbatas
         supaya total NILAI (harga MRP) barang paling besar.
Aturan : tiap barang hanya boleh dibawa 1x (dibawa / tidak dibawa).

Tiga algoritma yang dibandingkan:
  1. Brute Force          -> coba SEMUA kemungkinan, pasti benar tapi lambat
  2. Greedy               -> ambil yang paling "untung per kg" dulu, cepat tapi belum tentu terbaik
  3. Dynamic Programming  -> simpan hasil hitungan kecil, pasti benar dan jauh lebih cepat

Program juga membandingkan penggunaan memori aktual (peak memory) dan
kompleksitas ruang teoritis dari ketiga algoritma.

Kolom BigMart yang dipakai:
  Item_Identifier -> kode barang (dipakai sebagai nama barang)
  Item_Type       -> jenis barang (ditempel di nama supaya lebih jelas)
  Item_Weight     -> berat barang dalam KILOGRAM
  Item_MRP        -> harga eceran maksimum (dipakai sebagai NILAI barang)
"""

import csv
import math
import random
import time
import tracemalloc

# ============================================================
# PENGATURAN
# ============================================================
FILE_CSV = "bigmart.csv"          # nama file CSV hasil download dari Kaggle (sesuaikan)

KOLOM_ID     = "Item_Identifier"
KOLOM_TIPE   = "Item_Type"
KOLOM_BERAT  = "Item_Weight"    # satuan kg
KOLOM_NILAI  = "Item_MRP"

KAPASITAS_SAMPEL_KG = 60        # kendaraan kecil, untuk percobaan 20 barang
KAPASITAS_PENUH_KG  = 500       # kendaraan besar, untuk semua barang
JUMLAH_SAMPEL       = 20        # brute force hanya sanggup sampai sekitar 20-22 barang
SEED                = 42        # supaya hasil acak selalu sama

# Berat dibulatkan KE ATAS ke kelipatan 0,1 kg (100 gram) supaya tabel DP tidak
# terlalu besar. Dibulatkan ke atas agar muatan tidak pernah melebihi kapasitas asli.
SATUAN_PER_KG = 10


# ============================================================
# 1. MEMBACA DATASET
# ============================================================
def baca_dataset(path):
    """
    Dataset BigMart mencatat penjualan, jadi satu kode barang muncul berkali-kali
    (karena dijual di beberapa toko). Di sini tiap kode barang dijadikan SATU barang:
      - berat  : diambil dari baris pertama yang beratnya tidak kosong
      - nilai  : rata-rata Item_MRP dari semua barisnya
    Kode barang yang beratnya kosong di SEMUA barisnya dibuang.
    Berat disimpan dalam satuan 100 gram (bilangan bulat).
    """
    berat_kg, tipe, daftar_mrp = {}, {}, {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for baris in csv.DictReader(f):
            kode = baris[KOLOM_ID]
            try:
                mrp = float(baris[KOLOM_NILAI])
            except (ValueError, TypeError):
                continue
            daftar_mrp.setdefault(kode, []).append(mrp)
            tipe.setdefault(kode, baris[KOLOM_TIPE])
            if kode not in berat_kg:
                try:
                    berat_kg[kode] = float(baris[KOLOM_BERAT])
                except (ValueError, TypeError):
                    pass                          # berat kosong, coba baris berikutnya

    barang = []
    for kode, kg in berat_kg.items():
        satuan = math.ceil(kg * SATUAN_PER_KG - 1e-9)
        if satuan <= 0:
            continue
        nilai = sum(daftar_mrp[kode]) / len(daftar_mrp[kode])
        barang.append({"nama": f"{kode} ({tipe[kode]})", "berat": satuan, "nilai": nilai})
    return barang


# ============================================================
# 2. ALGORITMA BRUTE FORCE
#    Waktu: O(n * 2^n), Ruang tambahan: O(1)
# ============================================================
def brute_force(barang, kapasitas):
    """Coba semua kombinasi (tiap barang: ikut / tidak ikut = 2^n kombinasi)."""
    n = len(barang)
    nilai_terbaik = 0
    kombinasi_terbaik = 0                      # disimpan sebagai angka biner (bitmask)

    for kombinasi in range(1 << n):            # 0 sampai 2^n - 1
        total_berat = 0
        total_nilai = 0
        for i in range(n):
            if kombinasi & (1 << i):           # barang ke-i ikut dibawa?
                total_berat += barang[i]["berat"]
                total_nilai += barang[i]["nilai"]
        if total_berat <= kapasitas and total_nilai > nilai_terbaik:
            nilai_terbaik = total_nilai
            kombinasi_terbaik = kombinasi

    return [barang[i] for i in range(n) if kombinasi_terbaik & (1 << i)]


# ============================================================
# 3. ALGORITMA GREEDY
#    Waktu: O(n log n), Ruang tambahan: O(n)
# ============================================================
def greedy(barang, kapasitas):
    """Urutkan dari nilai-per-berat terbesar, masukkan selama masih muat."""
    urut = sorted(barang, key=lambda b: b["nilai"] / b["berat"], reverse=True)
    terpilih, sisa = [], kapasitas
    for b in urut:
        if b["berat"] <= sisa:
            terpilih.append(b)
            sisa -= b["berat"]
    return terpilih


# ============================================================
# 4. DYNAMIC PROGRAMMING
#    Waktu: O(n x W), Ruang tambahan: O(n x W)
#    W adalah kapasitas setelah dikonversi ke satuan 100 gram.
# ============================================================
def dynamic_programming(barang, kapasitas):
    """
    dp[w] = nilai terbesar yang bisa didapat dengan kapasitas w.
    Barang diproses satu per satu. Untuk tiap barang ada 2 pilihan:
        - tidak diambil : nilai tetap dp[w]
        - diambil       : dp[w - berat] + nilai   (kalau muat)
    Kita ambil yang lebih besar. Tabel 'diambil' mencatat pilihan tiap langkah
    supaya di akhir kita tahu barang mana saja yang masuk.
    """
    n = len(barang)
    dp = [0.0] * (kapasitas + 1)
    diambil = [bytearray(kapasitas + 1) for _ in range(n)]

    for i in range(n):
        berat = barang[i]["berat"]
        nilai = barang[i]["nilai"]
        # w dihitung dari besar ke kecil supaya barang yang sama tidak terhitung 2x
        for w in range(kapasitas, berat - 1, -1):
            kalau_diambil = dp[w - berat] + nilai
            if kalau_diambil > dp[w]:
                dp[w] = kalau_diambil
                diambil[i][w] = 1

    # telusuri balik: dari barang terakhir ke pertama
    terpilih, w = [], kapasitas
    for i in range(n - 1, -1, -1):
        if diambil[i][w]:
            terpilih.append(barang[i])
            w -= barang[i]["berat"]
    terpilih.reverse()
    return terpilih


# ============================================================
# 5. ALAT BANTU: ukur waktu & tampilkan hasil
# ============================================================
def jalankan(fungsi, barang, kapasitas):
    mulai = time.perf_counter()
    terpilih = fungsi(barang, kapasitas)
    return terpilih, time.perf_counter() - mulai

def ukur_memori(fungsi, barang, kapasitas):
    tracemalloc.start()
    terpilih = fungsi(barang, kapasitas)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return terpilih, peak / 1024


def total(terpilih):
    return sum(b["berat"] for b in terpilih), sum(b["nilai"] for b in terpilih)


def kg(satuan):
    return satuan / SATUAN_PER_KG


def tampilkan(judul, terpilih, detik, kapasitas, memori, maks_baris=25):
    berat, nilai = total(terpilih)
    print(f"\n[{judul}]")
    for b in terpilih[:maks_baris]:
        print(f"   - {b['nama']:<38} {kg(b['berat']):>6.1f} kg   MRP {b['nilai']:>8.2f}")
    if len(terpilih) > maks_baris:
        print(f"   ... dan {len(terpilih) - maks_baris} barang lainnya")
    print(f"   Jumlah barang : {len(terpilih)}")
    print(f"   Total berat   : {kg(berat):,.1f} kg dari {kg(kapasitas):,.1f} kg")
    print(f"   Total nilai   : {nilai:,.2f}")
    print(f"   Waktu proses  : {detik:.6f} detik")
    print(f"   Ruang dipakai : {memori:.2f} KB")


# ============================================================
# 6. PROGRAM UTAMA
# ============================================================
if __name__ == "__main__":
    semua = baca_dataset(FILE_CSV)
    print(f"Dataset terbaca: {len(semua)} barang unik dari '{FILE_CSV}'")

    # ---- PERCOBAAN 1: tiga algoritma, data kecil (brute force masih sanggup) ----
    random.seed(SEED)
    sampel = random.sample(semua, min(JUMLAH_SAMPEL, len(semua)))
    kap_kecil = KAPASITAS_SAMPEL_KG * SATUAN_PER_KG

    print("\n" + "=" * 72)
    print(f"PERCOBAAN 1: {len(sampel)} barang, kapasitas {KAPASITAS_SAMPEL_KG} kg (tiga algoritma)")
    print("=" * 72)
    hasil = {}
    for nama, fungsi in [("BRUTE FORCE", brute_force),
                         ("GREEDY", greedy),
                         ("DYNAMIC PROGRAMMING", dynamic_programming)]:
        terpilih, detik = jalankan(fungsi, sampel, kap_kecil)
        # Ukur memori secara terpisah agar proses pengukuran waktu tidak tercampur.
        _, memori_kb = ukur_memori(fungsi, sampel, kap_kecil)
        hasil[nama] = (terpilih, detik, memori_kb)
        tampilkan(nama, terpilih, detik, kap_kecil, memori_kb)

    nilai_optimal = total(hasil["BRUTE FORCE"][0])[1]
    print("\n" + "-" * 90)
    print(f"{'Algoritma':<22}{'Total Nilai':>14}{'Selisih optimal':>18}{'Waktu (detik)':>16}{'Memori (KB)':>16}")
    for nama, (terpilih, detik, memori_kb) in hasil.items():
        nilai = total(terpilih)[1]
        print(f"{nama:<22}{nilai:>14,.2f}{nilai - nilai_optimal:>18,.2f}{detik:>16.6f}{memori_kb:>16.2f}")

    # ---- PERCOBAAN 2: waktu brute force naik cepat saat barang bertambah ----
    print("\n" + "=" * 72)
    print("PERCOBAAN 2: waktu dan memori Brute Force, Greedy, dan DP saat jumlah barang bertambah")
    print("=" * 72)
    print(f"{'Jumlah barang':<14}{'BF waktu (s)':>14}{'BF memori (KB)':>17}"
          f"{'Greedy waktu (s)':>18}{'Greedy memori (KB)':>20}"
          f"{'DP waktu (s)':>14}{'DP memori (KB)':>17}")
    for n in (10, 14, 18, 20):
        if n > len(sampel):
            break
        data = sampel[:n]
        _, t_bf = jalankan(brute_force, data, kap_kecil)
        _, mem_bf = ukur_memori(brute_force, data, kap_kecil)
        _, t_greedy = jalankan(greedy, data, kap_kecil)
        _, mem_greedy = ukur_memori(greedy, data, kap_kecil)
        _, t_dp = jalankan(dynamic_programming, data, kap_kecil)
        _, mem_dp = ukur_memori(dynamic_programming, data, kap_kecil)
        print(f"{n:<14}{t_bf:>14.4f}{mem_bf:>17.2f}"
              f"{t_greedy:>18.6f}{mem_greedy:>20.2f}"
              f"{t_dp:>14.6f}{mem_dp:>17.2f}")

    # ---- PERCOBAAN 3: SEMUA barang, Brute Force tidak mungkin dijalankan ----
    kap_besar = KAPASITAS_PENUH_KG * SATUAN_PER_KG
    _, memori_kb_Greedy = ukur_memori(greedy, semua, kap_besar)
    _, memori_kb_DP = ukur_memori(dynamic_programming, semua, kap_besar)
    print("\n" + "=" * 72)
    print(f"PERCOBAAN 3: SEMUA {len(semua)} barang, kapasitas {KAPASITAS_PENUH_KG} kg (Greedy vs DP)")
    print("=" * 72)
    print(f"Brute Force tidak dijalankan: butuh 2^{len(semua)} kombinasi (mustahil).")
    t_g, d_g = jalankan(greedy, semua, kap_besar)
    t_d, d_d = jalankan(dynamic_programming, semua, kap_besar)
    tampilkan("GREEDY", t_g, d_g, kap_besar, memori_kb_Greedy, maks_baris=5)
    tampilkan("DYNAMIC PROGRAMMING", t_d, d_d, kap_besar, memori_kb_DP, maks_baris=5)
    selisih = total(t_d)[1] - total(t_g)[1]
    print(f"\n   Nilai DP lebih besar dari Greedy sebesar {selisih:,.2f}")

    # ---- PERCOBAAN 4: contoh kecil di mana Greedy salah ----
    print("\n" + "=" * 72)
    print("PERCOBAAN 4: contoh sederhana di mana Greedy tidak menemukan yang terbaik")
    print("=" * 72)
    contoh = [
        {"nama": "Barang A", "berat": 10, "nilai": 60},
        {"nama": "Barang B", "berat": 20, "nilai": 100},
        {"nama": "Barang C", "berat": 30, "nilai": 120},
    ]
    for nama, fungsi in [("BRUTE FORCE", brute_force),
                         ("GREEDY", greedy),
                         ("DYNAMIC PROGRAMMING", dynamic_programming)]:
        terpilih, detik = jalankan(fungsi, contoh, 50)
        _, memori_kb = ukur_memori(fungsi, contoh, 50)
        berat, nilai = total(terpilih)
        daftar = ", ".join(b["nama"] for b in terpilih)
        print(f"{nama:<22} -> {daftar:<20} berat {berat}, nilai {nilai:.0f}, "
              f"waktu {detik:.6f} detik, memori {memori_kb:.2f} KB")
        
