import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

AKAR = Path(__file__).parents[1]
sys.path.insert(0, str(AKAR))
import api
from berkas import BerkasTidakValid, baca_csv, kolom_teks
from sentimen import bersihkan


# pengganti IndoBERT supaya tes cepat
class ModelTiruan:
    def prediksi(self, daftar_teks):
        hasil = []
        for teks in daftar_teks:
            bersih = bersihkan(teks)
            label = 'Positif' if 'naik' in bersih else 'Negatif' if 'turun' in bersih else 'Netral'
            hasil.append({'teks_bersih': bersih, 'label': label if bersih else None})
        return hasil


@pytest.fixture(autouse=True)
def model_tiruan(monkeypatch):
    monkeypatch.setattr(api, 'ModelSentimen', ModelTiruan)


@pytest.fixture
def aplikasi():
    return AppTest.from_file(str(AKAR / 'app.py'), default_timeout=30).run()


def test_bersihkan():
    assert bersihkan('[USERNAME] BBCA naik 5%! 🙂 [URL] &amp; dll') == 'bbca naik dll'


@pytest.mark.parametrize('isi', ['no,tweet\n1,"bbca naik, mantap"\n', 'no;tweet\n1;bbca naik, mantap\n',
                                 '\ufeffno,tweet\r\n1,"bbca naik, mantap"\r\n'])
def test_pemisah_csv(isi):
    data = baca_csv(isi.encode())
    assert kolom_teks(data) == ['tweet']
    assert data['tweet'][0] == 'bbca naik, mantap'


def test_kolom_tweet_diutamakan():
    assert kolom_teks(baca_csv(b'nama,tweet\nani,saham bbca naik terus hari ini\n'))[0] == 'tweet'


@pytest.mark.parametrize('isi', [b'', b'tweet\n', b'a,b\n1,2\n3,4\n', b'a,b\n1,2\n1,2,3,"x\n'])
def test_csv_tidak_valid(isi):
    with pytest.raises(BerkasTidakValid):
        kolom_teks(baca_csv(isi))


def test_api():
    with TestClient(api.app) as klien:
        jawaban = klien.post('/prediksi', json={'teks': ['bbca naik', '123 🙂']})
        assert jawaban.json() == [{'teks_bersih': 'bbca naik', 'label': 'Positif'}, {'teks_bersih': '', 'label': None}]
        assert klien.post('/prediksi', json={'teks': []}).status_code == 422


@pytest.mark.parametrize('teks, pesan', [('', 'Tulis tweet terlebih dahulu.'), ('   ', 'Tulis tweet terlebih dahulu.'),
                                         ('123 🙂', 'Tidak ada kata')])
def test_halaman_teks_kosong(aplikasi, teks, pesan):
    aplikasi.text_area[0].input(teks)
    aplikasi.button[0].click().run()
    assert pesan in aplikasi.warning[0].value


def test_halaman_teks(aplikasi):
    aplikasi.text_area[0].input('BBCA naik 5%')
    aplikasi.button[0].click().run()
    assert not aplikasi.exception
    assert aplikasi.metric[0].value == 'Positif'
    assert aplikasi.text[0].value == 'bbca naik'
