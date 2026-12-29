# Hasil uji fungsi

Diuji pada 30 Desember 2026 di laptop dengan model asli (IndoBERT + ROS). Berkas CSV yang dipakai adalah `contoh_tweet.csv` (10 baris).

| No | Fungsi | Masukan | Hasil | Status |
|---|---|---|---|---|
| 1 | Satu tweet | "Saham BBCA naik terus, mantap cuan hari ini 🚀" | Positif, teks bersih "saham bbca naik terus mantap cuan hari ini" | Sesuai |
| 2 | Teks kosong | Kotak dibiarkan kosong | Muncul pesan "Tulis tweet terlebih dahulu." | Sesuai |
| 3 | CSV normal | `contoh_tweet.csv` | 9 tweet mendapat label, 1 baris tanpa kata dilewati | Sesuai |
| 4 | CSV tanpa kolom teks | CSV yang hanya berisi angka | Muncul pesan "Berkas tidak memiliki kolom teks. Unggah berkas yang berisi tweet." | Sesuai |
| 5 | Jumlah dan persentase | Hasil uji 3 | Positif 5 (56%), Netral 1 (11%), Negatif 3 (33%), sama dengan hitungan ulang dari berkas unduhan | Sesuai |
| 6 | Tombol Negatif | Hasil uji 3 | Hanya 3 tweet negatif yang tampil | Sesuai |
| 7 | Unduh CSV | Pilihan Semua dan Negatif | Berkas berisi 9 dan 3 tweet, kolom Tweet dan Sentimen | Sesuai |

Uji ini memeriksa fungsi aplikasi, bukan ketepatan model. Pada CSV contoh, dua kalimat yang cenderung berisi informasi ("Bank Mandiri akan membagikan dividen..." dan "Harga saham ANTM ditutup di level 1.500") diberi label Positif.

- Laptop: Intel Core i7-7700HQ, RAM 16 GB, tanpa GPU untuk prediksi
- Memori yang dipakai aplikasi: paling banyak sekitar 1 GB
- Python 3.13
