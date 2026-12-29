import os
import socket
import threading
import time

import altair as alt
import pandas as pd
import requests
import streamlit as st

from berkas import BerkasTidakValid, baca_csv, kolom_teks

KELAS = ['Positif', 'Netral', 'Negatif']
WARNA = ['#2a78d6', '#8c8c8c', '#dc3c3d']
UKURAN_KIRIM = 32
MAKS_BARIS = 5000


@st.cache_resource(show_spinner='Menyiapkan model...')
def alamat_api():
    if os.getenv('API_URL'):
        return os.environ['API_URL'].rstrip('/')

    # jalankan API di komputer yang sama
    import uvicorn
    from api import app
    soket = socket.create_server(('127.0.0.1', 0))
    server = uvicorn.Server(uvicorn.Config(app, log_level='warning'))
    utas = threading.Thread(target=server.run, kwargs={'sockets': [soket]}, daemon=True)
    utas.start()
    while not server.started:
        if not utas.is_alive():
            raise RuntimeError('API gagal dijalankan. Periksa folder model.')
        time.sleep(0.1)
    return f'http://127.0.0.1:{soket.getsockname()[1]}'


def prediksi(daftar_teks):
    respons = requests.post(f'{alamat_api()}/prediksi', json={'teks': [t[:5000] for t in daftar_teks]}, timeout=120)
    respons.raise_for_status()
    return respons.json()


def catatan():
    st.caption('Hasil ini adalah tebakan model dan bisa salah. Hasil ini bukan saran investasi. '
               'Tweet yang dimasukkan tidak disimpan.')


def halaman_teks():
    st.title('Sentimen tweet saham')
    teks = st.text_area('Tulis tweet', placeholder='Contoh: Saham BBCA naik terus, mantap', max_chars=5000)
    if st.button('Analisis', type='primary'):
        if not teks.strip():
            st.warning('Tulis tweet terlebih dahulu.')
        else:
            hasil = prediksi([teks])[0]
            if hasil['label'] is None:
                st.warning('Tidak ada kata yang bisa dianalisis. Tulis tweet yang berisi kata.')
            else:
                st.metric('Sentimen', hasil['label'])
                st.write('Teks yang sudah dibersihkan:')
                st.text(hasil['teks_bersih'])
    catatan()


def analisis_csv(tweet):
    label, kemajuan = [], st.progress(0.0, 'Menganalisis tweet...')
    for i in range(0, len(tweet), UKURAN_KIRIM):
        label += [h['label'] for h in prediksi(tweet[i:i + UKURAN_KIRIM])]
        kemajuan.progress(len(label) / len(tweet), f'Menganalisis tweet... {len(label)} dari {len(tweet)}')
    kemajuan.empty()
    return pd.DataFrame({'Tweet': tweet, 'Sentimen': label})


def diagram(jumlah, total):
    data = pd.DataFrame({'Sentimen': KELAS, 'Jumlah': jumlah,
                         'Keterangan': [f'{n} ({n / total:.0%})' for n in jumlah]})
    dasar = alt.Chart(data).encode(
        x=alt.X('Jumlah', axis=None, scale=alt.Scale(domain=[0, max(jumlah) * 1.2])),
        y=alt.Y('Sentimen', sort=KELAS, title=None, axis=alt.Axis(domain=False, ticks=False, labelFontSize=14)),
        tooltip=['Sentimen', 'Keterangan'])
    batang = dasar.mark_bar(size=24, cornerRadiusEnd=4).encode(
        color=alt.Color('Sentimen', scale=alt.Scale(domain=KELAS, range=WARNA), legend=None))
    angka = dasar.mark_text(align='left', dx=6, fontSize=14).encode(text='Keterangan')
    st.altair_chart((batang + angka).properties(height=150).configure_view(stroke=None), use_container_width=True)


def tampilkan_hasil(hasil):
    dilewati = int(hasil['Sentimen'].isna().sum())
    hasil = hasil.dropna(subset='Sentimen')
    if dilewati:
        st.info(f'{dilewati} baris dilewati karena tidak berisi kata yang bisa dianalisis.')
    if hasil.empty:
        return

    st.subheader(f'Hasil dari {len(hasil)} tweet')
    diagram([int((hasil['Sentimen'] == k).sum()) for k in KELAS], len(hasil))

    pilihan = st.segmented_control('Tampilkan', ['Semua', *KELAS], default='Semua') or 'Semua'
    tampil = hasil if pilihan == 'Semua' else hasil[hasil['Sentimen'] == pilihan]
    st.dataframe(tampil, hide_index=True, use_container_width=True,
                 column_config={'Tweet': st.column_config.TextColumn(width='large')})
    st.download_button(f'Unduh CSV ({len(tampil)} tweet)', tampil.to_csv(index=False).encode('utf-8-sig'),
                       f'sentimen_{pilihan.lower()}.csv', 'text/csv', disabled=tampil.empty)


def halaman_csv():
    st.title('Sentimen dari berkas CSV')
    berkas = st.file_uploader('Unggah berkas CSV', type='csv')
    if berkas:
        try:
            data = baca_csv(berkas.getvalue())
            pilihan = kolom_teks(data)
        except BerkasTidakValid as salah:
            st.error(str(salah))
        else:
            kolom = st.selectbox('Kolom yang berisi tweet', pilihan)
            if len(data) > MAKS_BARIS:
                st.warning(f'Berkas berisi {len(data)} baris. Hanya {MAKS_BARIS} baris pertama yang dianalisis.')
            kunci = (berkas.file_id, kolom)
            if st.button('Analisis', type='primary'):
                st.session_state['hasil'] = (kunci, analisis_csv(data[kolom].head(MAKS_BARIS).tolist()))
            if st.session_state.get('hasil', (None,))[0] == kunci:
                tampilkan_hasil(st.session_state['hasil'][1])
    catatan()


st.set_page_config('Sentimen Tweet Saham', '📈')
st.navigation([st.Page(halaman_teks, title='Teks', default=True),
               st.Page(halaman_csv, title='Berkas CSV')], position='top').run()
