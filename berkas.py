import io

import pandas as pd


class BerkasTidakValid(Exception):
    pass


def baca_csv(isi):
    try:
        teks = isi.decode('utf-8-sig')
    except UnicodeDecodeError:
        teks = isi.decode('cp1252', errors='replace')
    judul = teks.split('\n', 1)[0]
    pemisah = max(',;\t', key=judul.count)   # CSV dari Excel kadang pakai titik koma
    try:
        data = pd.read_csv(io.StringIO(teks), sep=pemisah, dtype=str, keep_default_na=False, index_col=False)
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        raise BerkasTidakValid('Berkas tidak bisa dibaca. Pastikan isinya berformat CSV.')
    if data.empty:
        raise BerkasTidakValid('Berkas tidak berisi baris data.')
    return data


def kolom_teks(data):
    # kolom dengan teks terpanjang ditaruh paling atas
    panjang = {k: data[k].str.len().mean() for k in data if data[k].str.contains('[A-Za-z]').any()}
    if not panjang:
        raise BerkasTidakValid('Berkas tidak memiliki kolom teks. Unggah berkas yang berisi tweet.')
    return sorted(panjang, key=panjang.get, reverse=True)
