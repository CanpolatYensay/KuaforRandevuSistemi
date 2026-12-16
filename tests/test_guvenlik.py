# Yetkisiz yönetici paneli erişimi
def test_yetkisiz_admin(client):

    response = client.get("/admin")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


# Yetkisiz API erişimi
def test_yetkisiz_api(client):

    response = client.get("/api/admin/randevular")

    assert response.status_code == 401


# CSRF koruması
def test_csrf_korumasi(client):

    response = client.post(
        "/api/login",
        json={}
    )

    assert response.status_code == 400


# HTTP güvenlik başlıkları
def test_guvenlik_basliklari(client):

    response = client.get("/login")

    assert response.headers["X-Frame-Options"] == "DENY"

    assert (
        response.headers["X-Content-Type-Options"]
        == "nosniff"
    )

    assert "Referrer-Policy" in response.headers

    assert "Permissions-Policy" in response.headers


# Önbellek güvenliği
def test_cache_kontrolu(client):

    response = client.get("/login")

    assert response.headers["Cache-Control"] == "no-store"