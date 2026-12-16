import pytest
from datetime import date, timedelta


@pytest.fixture
def randevu_client(client, monkeypatch):
    monkeypatch.setitem(
        client.application.config,
        "WTF_CSRF_ENABLED",
        False
    )
    return client


@pytest.fixture
def randevu_verisi():

    tarih = date.today() + timedelta(days=7)

    if tarih.weekday() == 3:
        tarih += timedelta(days=1)

    return {
        "adSoyad": "Test Musteri",
        "telefon": "05551234567",
        "hizmetId": 1,
        "tarih": tarih.isoformat(),
        "saat": "11:00"
    }


# Boş randevu bilgileri
def test_bos_randevu(randevu_client):

    response = randevu_client.post(
        "/api/randevular",
        json={}
    )

    assert response.status_code == 400


# Geçersiz ad soyad
def test_gecersiz_ad(randevu_client, randevu_verisi):

    randevu_verisi["adSoyad"] = "123456"

    response = randevu_client.post(
        "/api/randevular",
        json=randevu_verisi
    )

    assert response.status_code == 400


# Geçersiz telefon
def test_gecersiz_telefon(randevu_client, randevu_verisi):

    randevu_verisi["telefon"] = "12345"

    response = randevu_client.post(
        "/api/randevular",
        json=randevu_verisi
    )

    assert response.status_code == 400


# Geçmiş tarih
def test_gecmis_tarih(randevu_client, randevu_verisi):

    randevu_verisi["tarih"] = "2020-01-01"

    response = randevu_client.post(
        "/api/randevular",
        json=randevu_verisi
    )

    assert response.status_code == 400


# Geçersiz çalışma saati
def test_gecersiz_saat(randevu_client, randevu_verisi):

    randevu_verisi["saat"] = "03:00"

    response = randevu_client.post(
        "/api/randevular",
        json=randevu_verisi
    )

    assert response.status_code == 400


# Geçersiz hizmet ID
def test_gecersiz_hizmet(randevu_client, randevu_verisi):

    randevu_verisi["hizmetId"] = -1

    response = randevu_client.post(
        "/api/randevular",
        json=randevu_verisi
    )

    assert response.status_code == 400