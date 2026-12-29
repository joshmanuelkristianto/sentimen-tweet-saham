from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, Field

from sentimen import ModelSentimen

MAKS_TEKS = 32


class Permintaan(BaseModel):
    teks: Annotated[list[Annotated[str, Field(max_length=5000)]], Field(min_length=1, max_length=MAKS_TEKS)]


class Hasil(BaseModel):
    teks_bersih: str
    label: str | None


@asynccontextmanager
async def siapkan_model(app):
    app.state.model = ModelSentimen()
    yield


app = FastAPI(title='API Sentimen Tweet Saham', lifespan=siapkan_model)


@app.post('/prediksi')
def prediksi(permintaan: Permintaan) -> list[Hasil]:
    return app.state.model.prediksi(permintaan.teks)
