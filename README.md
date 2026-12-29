# Sentimen Tweet Saham

Aplikasi demo skripsi untuk menebak sentimen tweet saham berbahasa Indonesia: **Positif**, **Netral**, atau **Negatif**.

- **Teks:** tulis satu tweet, lalu lihat label dan teks yang sudah dibersihkan.
- **Berkas CSV:** unggah berkas, pilih kolom tweet, lalu lihat jumlah dan persentase tiap sentimen, saring tabelnya, dan unduh hasilnya. Paling banyak 5.000 baris dan 10 MB. Berkas contoh: `contoh_tweet.csv`.

![Halaman CSV](dokumentasi/halaman_csv_negatif.png)

Hasilnya adalah tebakan model dan bukan saran investasi. Aplikasi tidak menyimpan tweet.

## Susunan

```
app.py (frontend, Streamlit)  →  JSON lewat HTTP  →  api.py (backend, FastAPI)  →  sentimen.py (IndoBERT)
```

| Berkas | Isi |
|---|---|
| `app.py` | Tampilan |
| `berkas.py` | Membaca CSV dan mencari kolom teks |
| `api.py` | API `POST /prediksi` |
| `sentimen.py` | Pembersihan teks dan prediksi |
| `latih_model_colab.ipynb` | Pelatihan model akhir di Google Colab |
| `model/` | IndoBERT yang sudah dilatih, dipecah menjadi beberapa berkas |
| `data/` | Data latih dan sumbernya |
| `tes/` | Pengujian otomatis |
| `dokumentasi/` | Tangkapan layar dan hasil uji fungsi |

Jika variabel `API_URL` tidak diatur, `app.py` menjalankan `api.py` di komputer yang sama. Karena itu aplikasi cukup dijalankan dengan satu perintah.

## Menjalankan di komputer

Gunakan Python 3.13.

```
pip install -r requirements.txt
streamlit run app.py
```

Untuk menjalankan frontend dan API secara terpisah, buka dua terminal PowerShell:

```
uvicorn api:app --port 8000
```

```
$env:API_URL = "http://127.0.0.1:8000"; streamlit run app.py
```

Dokumentasi API ada di http://127.0.0.1:8000/docs.

## Menjalankan online di Streamlit Community Cloud

1. Masuk ke https://share.streamlit.io dengan akun GitHub.
2. Pilih **Create app**, lalu pilih repository ini, branch `main`, dan berkas `app.py`.
3. Buka **Advanced settings** dan pilih Python **3.13**.
4. Tekan **Deploy**. Pemasangan pertama membutuhkan beberapa menit.

Aplikasi yang tidak dikunjungi selama 12 jam akan tidur. Buka alamatnya dan bangunkan sebelum demo.

## Model

IndoBERT (`indobenchmark/indobert-base-p1`) dengan random oversampling (ROS) setelah pembagian data. Kondisi ini memiliki rata-rata macro-F1 tertinggi pada lima pembagian data, yaitu **0,803**. Tanpa ROS skornya 0,802, jadi selisihnya sangat kecil.

Model di aplikasi dilatih ulang dengan seluruh 3.187 tweet memakai pengaturan yang sama: 3 epoch, batch 16, learning rate 2e-5, panjang maksimum 128 token, dan seed 0. Skor 0,803 berasal dari pengujian lima pembagian data, bukan dari model akhir ini, karena tidak ada lagi data uji yang tersisa.

Untuk melatih ulang, buka `latih_model_colab.ipynb` di Google Colab dengan T4 GPU, unggah `data/data_bersih.csv`, lalu ekstrak `model.zip` yang terunduh ke folder `model`.

## Pengujian

```
pip install pytest httpx
python -m pytest tes
```

## Data

ID-SMSA (Hartanto dkk., 2025), DOI [10.17632/tn4vzs8tdw.3](https://doi.org/10.17632/tn4vzs8tdw.3), lisensi CC BY 4.0. Rinciannya ada di `data/SUMBER.txt`.
