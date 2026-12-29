import re
from pathlib import Path

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

FOLDER_MODEL = Path(__file__).parent / 'model'
KELAS = ['Positif', 'Netral', 'Negatif']
PANJANG_MAKS = 128


def bersihkan(teks):
    # sama dengan notebook 2
    teks = re.sub(r'\[\s*(HASHTAG|URL|USERNAME|HASHTAGURL)\s*\]|&?\bamp\b;?', ' ', teks)
    teks = re.sub(r'[^a-z ]', ' ', teks.lower())
    return ' '.join(teks.split())


class ModelSentimen:
    def __init__(self, folder=FOLDER_MODEL):
        self.tokenizer = AutoTokenizer.from_pretrained(folder)
        self.model = AutoModelForSequenceClassification.from_pretrained(folder, dtype=torch.float32).eval()

    def prediksi(self, daftar_teks):
        hasil = [{'teks_bersih': bersihkan(teks), 'label': None} for teks in daftar_teks]
        berisi = [h for h in hasil if h['teks_bersih']]
        if berisi:
            masukan = self.tokenizer([h['teks_bersih'] for h in berisi], truncation=True, max_length=PANJANG_MAKS,
                                     padding=True, return_token_type_ids=False, return_tensors='pt')
            with torch.inference_mode():
                tebakan = self.model(**masukan).logits.argmax(1).tolist()
            for h, t in zip(berisi, tebakan):
                h['label'] = KELAS[t]
        return hasil
