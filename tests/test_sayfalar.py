# Ana sayfa testi
def test_ana_sayfa(client):
    response = client.get("/")
    assert response.status_code == 200


# Yönetici giriş sayfası testi
def test_login_sayfasi(client):
    response = client.get("/login")
    assert response.status_code == 200


# Geçersiz sayfa testi
def test_sayfa_bulunamadi(client):
    response = client.get("/olmayan-sayfa")
    assert response.status_code == 404


# Geçersiz HTTP metodu testi
def test_gecersiz_metot(client):
    response = client.get("/api/randevular")
    assert response.status_code == 405