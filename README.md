# Optimasi Pengemasan Barang (0/1 Knapsack) dengan Dataset BigMart

Program Python untuk membandingkan tiga algoritma dalam menyelesaikan masalah 0/1 Knapsack pada studi kasus pengemasan barang ke kendaraan berkapasitas terbatas. Tujuannya memilih barang yang total nilainya (harga MRP) paling besar tanpa melebihi kapasitas berat kendaraan. Setiap barang hanya boleh dibawa satu kali, yaitu dibawa seluruhnya atau tidak sama sekali.

Proyek ini dibuat untuk tugas proyek akhir Praktikum Algoritma dan Pemrograman, Program Studi D-3 Teknik Informatika, Fakultas Vokasi, Universitas Sumatera Utara (Kelompok 1, KOM A2'25).

## Algoritma yang Dibandingkan

| Algoritma | Cara kerja | Optimal? | Waktu | Ruang tambahan |
|---|---|---|---|---|
| Brute Force | Mencoba seluruh 2ⁿ kombinasi barang dengan bitmask | Ya | O(n · 2ⁿ) | O(1) |
| Greedy | Mengurutkan barang berdasarkan rasio nilai/berat, lalu mengambil selama masih muat | Tidak selalu | O(n log n) | O(n) |
| Dynamic Programming | Menyimpan nilai terbaik tiap kapasitas pada larik `dp`, dengan tabel `diambil` untuk menelusuri barang terpilih | Ya | O(n · W) | O(n · W) |

`W` adalah kapasitas kendaraan setelah dikonversi ke satuan 100 gram.

## Dataset

Dataset yang digunakan adalah **BigMart Sales Data** dari Kaggle:
https://www.kaggle.com/datasets/brijbhushannanda1979/bigmart-sales-data

Kolom yang dipakai:

| Kolom | Dipakai sebagai |
|---|---|
| `Item_Identifier` | Nama barang |
| `Item_Type` | Jenis barang (ditempel pada nama) |
| `Item_Weight` | Berat barang (kg) |
| `Item_MRP` | Nilai barang |

Pengolahan data:

- Satu `Item_Identifier` dijadikan satu barang unik.
- Berat diambil dari baris pertama yang beratnya tidak kosong. Kode barang yang beratnya kosong di semua barisnya dibuang.
- Nilai barang adalah rata-rata `Item_MRP` dari semua baris kode tersebut.
- Berat dikonversi dari kg ke satuan 100 gram dengan pembulatan ke atas, agar menjadi bilangan bulat untuk indeks tabel DP dan muatan tidak melebihi kapasitas asli.

## Persyaratan

- Python 3.6 atau lebih baru
- Tidak ada library tambahan (hanya modul bawaan: `csv`, `math`, `random`, `time`, `tracemalloc`)
- Berkas `bigmart.csv`

## Cara Menjalankan

1. Unduh dataset dari Kaggle, lalu simpan sebagai `bigmart.csv` di folder yang sama dengan berkas program. Jika nama berkasnya berbeda, ubah nilai `FILE_CSV` di bagian pengaturan program.
2. Jalankan program dari terminal:

```bash
python nama_program.py
```

Ganti `nama_program.py` dengan nama berkas program kamu. Perhatian: Brute Force pada 20 barang dapat memakan waktu beberapa detik, jadi tunggu sampai seluruh percobaan selesai.

## Pengaturan

Parameter berikut ada di bagian `PENGATURAN` pada program:

| Parameter | Nilai | Keterangan |
|---|---|---|
| `FILE_CSV` | `"bigmart.csv"` | Nama berkas dataset |
| `KAPASITAS_SAMPEL_KG` | 60 | Kapasitas kendaraan untuk percobaan data kecil |
| `KAPASITAS_PENUH_KG` | 500 | Kapasitas kendaraan untuk percobaan seluruh barang |
| `JUMLAH_SAMPEL` | 20 | Jumlah barang acak untuk percobaan yang melibatkan Brute Force |
| `SEED` | 42 | Seed acak agar sampel selalu sama |
| `SATUAN_PER_KG` | 10 | Konversi 1 kg menjadi 10 satuan (100 gram) |

## Percobaan yang Dijalankan

| Percobaan | Data | Kapasitas | Algoritma | Tujuan |
|---|---|---|---|---|
| 1 | 20 barang acak | 60 kg | Brute Force, Greedy, DP | Membandingkan total nilai, selisih dari optimal, waktu, dan memori |
| 2 | 10, 14, 18, 20 barang | 60 kg | Brute Force, Greedy, DP | Mengamati pertumbuhan waktu dan memori saat jumlah barang bertambah |
| 3 | Seluruh barang unik | 500 kg | Greedy, DP | Membandingkan kinerja pada data besar (Brute Force tidak dijalankan karena 2ⁿ kombinasi) |
| 4 | 3 barang contoh | 50 satuan | Brute Force, Greedy, DP | Menunjukkan kasus ketika Greedy tidak optimal |

Contoh pada Percobaan 4 (kapasitas 50): Barang A (berat 10, nilai 60), B (20, 100), dan C (30, 120). Brute Force dan DP memilih B dan C dengan nilai 220, sedangkan Greedy memilih A dan B dengan nilai 160.

## Keluaran Program

Untuk setiap algoritma, program menampilkan:

- daftar barang terpilih (maksimal 25 baris, sisanya diringkas),
- jumlah barang, total berat, dan total nilai,
- waktu proses dalam detik (`time.perf_counter()`),
- puncak penggunaan memori dalam KB (`tracemalloc`).

Waktu diukur terpisah dari memori agar proses pengukuran memori tidak memengaruhi waktu. Hasil waktu dan memori dapat bervariasi tergantung spesifikasi komputer dan beban sistem.

## Struktur Program

| Bagian | Fungsi |
|---|---|
| Pengaturan | Konstanta berkas, kolom, kapasitas, jumlah sampel, seed |
| `baca_dataset()` | Membaca dan mengolah dataset BigMart |
| `brute_force()` | Algoritma Brute Force dengan bitmask |
| `greedy()` | Algoritma Greedy berdasarkan rasio nilai/berat |
| `dynamic_programming()` | Algoritma DP satu dimensi dengan tabel `diambil` |
| `jalankan()`, `ukur_memori()` | Mengukur waktu dan memori |
| `total()`, `kg()`, `tampilkan()` | Alat bantu menghitung dan mencetak hasil |
| Program utama | Menjalankan Percobaan 1 sampai 4 |

## Keterbatasan

- Dataset BigMart adalah data penjualan, bukan data operasional pengangkutan. Berat dan MRP dipakai sebagai pendekatan untuk bobot dan nilai barang.
- Model hanya mempertimbangkan kapasitas berat satu kendaraan (tanpa volume, jumlah kendaraan, atau biaya).
- Brute Force hanya diuji sampai 20 barang karena pertumbuhan waktunya eksponensial.
- Pengukuran waktu dilakukan satu kali per pengujian sehingga dapat dipengaruhi proses lain pada sistem.

## Anggota Kelompok 1 (KOM A2'25)

| Nama | NIM |
|---|---|
| Armando Christopher Pulungan | 251712024 |
| Hosea Natama Siahaan | 251712028 |
| Muhammad Melwin | 251712031 |
| Tesalonika Br Pandia | 251712036 |
| Margareth Damayanti Hasibuan | 251712043 |
| Aqila Farah Hayunda | 251712046 |
