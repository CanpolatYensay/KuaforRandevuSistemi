
import re
import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, jsonify, render_template, request, session, redirect, url_for
from werkzeug.security import check_password_hash
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from functools import wraps
from datetime import datetime, date
from zoneinfo import ZoneInfo
from flask_wtf.csrf import CSRFProtect, CSRFError
import re
import pyodbc

from config import Config
from db import get_db_connection


app = Flask(__name__)
app.config.from_object(Config)
app.json.ensure_ascii = False

# Loglama sistemi
os.makedirs("logs", exist_ok=True)

log_dosyasi = RotatingFileHandler(
    "logs/uygulama.log",
    maxBytes=5 * 1024 * 1024,
    backupCount=3,
    encoding="utf-8"
)

log_formati = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

log_dosyasi.setFormatter(log_formati)

log_dosyasi.setLevel(logging.WARNING)

app.logger.addHandler(log_dosyasi)

app.logger.setLevel(logging.INFO)


# CSRF güvenlik altyapısı
csrf = CSRFProtect()
csrf.init_app(app)

# Giriş denemelerini sınırlandırma
limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://"
)

# CSRF güvenlik hatalarının yönetilmesi
@app.errorhandler(CSRFError)
def csrf_hatasi(error):

    return jsonify({
        "hata": "Güvenlik doğrulaması başarısız. "
                "Lütfen sayfayı yenileyip tekrar deneyiniz."
    }), 400


# Giriş denemesi sınırı aşıldığında
@app.errorhandler(429)
def istek_siniri_hatasi(error):

    return jsonify({
        "hata": "Çok fazla giriş denemesi yaptınız. "
                "Lütfen bir süre bekleyip tekrar deneyiniz."
    }), 429


# HTTP güvenlik başlıkları
@app.after_request
def guvenlik_basliklari(response):

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    # Yönetici sayfalarının önbelleğe alınmasını engelle
    if (
        request.path in ("/admin", "/login", "/logout")
        or request.path.startswith("/api/admin/")
        or request.path == "/api/login"
    ):
        response.headers["Cache-Control"] = "no-store"

    return response

# Sayfa bulunamadı hatası
@app.errorhandler(404)
def sayfa_bulunamadi(error):

    return jsonify({
        "hata": "İstenen sayfa bulunamadı."
    }), 404


# İzin verilmeyen HTTP metodu
@app.errorhandler(405)
def metod_hatasi(error):

    response = jsonify({
        "hata": "Bu işlem desteklenmiyor."
    })

    response.status_code = 405

    if error.valid_methods:
        response.headers["Allow"] = ", ".join(
            error.valid_methods
        )

    return response


# Genel sunucu hatası
@app.errorhandler(500)
def sunucu_hatasi(error):

    return jsonify({
        "hata": "Beklenmeyen bir sunucu hatası oluştu."
    }), 500


# Ana sayfa
@app.route("/")
def index():
    return render_template("index.html")


# Hizmetleri veri tabanından getir
@app.route("/api/hizmetler", methods=["GET"])
def hizmetler():

    connection = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT HizmetID, HizmetAdi, Fiyat
            FROM dbo.Hizmetler
            WHERE AktifMi = 1
            ORDER BY HizmetID
        """)

        hizmet_listesi = []

        for row in cursor.fetchall():

            hizmet_listesi.append({
                "id": row.HizmetID,
                "hizmet": row.HizmetAdi,
                "fiyat": float(row.Fiyat)
            })

        cursor.close()

        return jsonify(hizmet_listesi)

    except Exception:

        app.logger.exception("Veri tabanı hatası")

        return jsonify({
            "hata": "Veri tabanı işlemi başarısız."
        }), 500

    finally:

        if connection is not None:
            connection.close()


# Yeni randevu oluştur
@app.route("/api/randevular", methods=["POST"])
def randevu_olustur():

    connection = None

    try:

        # JavaScript üzerinden gelen JSON verileri
        veri = request.get_json(silent=True)

        if not isinstance(veri, dict):
            return jsonify({
                "hata": "Randevu bilgileri gönderilmedi."
            }), 400


        # Gelen bilgileri al
        ad_soyad = veri.get("adSoyad")
        telefon = veri.get("telefon")
        hizmet_id = veri.get("hizmetId")
        tarih = veri.get("tarih")
        saat = veri.get("saat")


        # Metin alanlarını kontrol et
        if not all(
            isinstance(deger, str)
            for deger in [ad_soyad, telefon, tarih, saat]
        ):
            return jsonify({
                "hata": "Geçersiz randevu bilgileri."
            }), 400


        ad_soyad = ad_soyad.strip()
        telefon = telefon.strip()
        tarih = tarih.strip()
        saat = saat.strip()


        # Boş alan kontrolü
        if not all([
            ad_soyad,
            telefon,
            hizmet_id,
            tarih,
            saat
        ]):
            return jsonify({
                "hata": "Lütfen bütün alanları doldurunuz."
            }), 400


        # Ad soyad kontrolü
        
        ad_soyad = " ".join(ad_soyad.split())
        if not 3 <= len(ad_soyad) <= 100:

            return jsonify({
                "hata": "Geçerli bir ad soyad giriniz."
            }), 400
        if not all(
            karakter.isalpha() or karakter in " -'’"
            for karakter in ad_soyad
        )or not any(karakter.isalpha() for karakter in ad_soyad):
            
            return jsonify({
                "hata": "Ad soyad geçersiz karakter içeriyor."
            }), 400
        
        # Telefon numarasını düzenle
        telefon = re.sub(r"[\s()-]", "", telefon)

        if telefon.startswith("+90"):
            telefon = "0" + telefon[3:]

        elif telefon.startswith("90") and len(telefon) == 12:
            telefon = "0" + telefon[2:]

        elif len(telefon) == 10 and telefon.startswith("5"):
            telefon = "0" + telefon


        # Telefon numarası kontrolü
        if not re.fullmatch(r"05[0-9]{9}", telefon):

            return jsonify({
                "hata": "Geçerli bir telefon numarası giriniz."
            }), 400


        # Hizmet ID kontrolü
        try:

            if isinstance(hizmet_id, bool):
                raise ValueError

            if not str(hizmet_id).isdigit():
                raise ValueError

            hizmet_id = int(hizmet_id)

            if not 1 <= hizmet_id <= 2147483647:
                raise ValueError

        except (ValueError, TypeError):

            return jsonify({
                "hata": "Geçerli bir hizmet seçiniz."
            }), 400


        # Tarih kontrolü
        try:

            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", tarih):
                raise ValueError
            
            randevu_tarihi = date.fromisoformat(tarih)

        except ValueError:

            return jsonify({
                "hata": "Geçersiz tarih."
            }), 400


        # Türkiye saat dilimi
        simdi = datetime.now(ZoneInfo("Europe/Istanbul"))


        # Geçmiş tarih kontrolü
        if randevu_tarihi < simdi.date():

            return jsonify({
                "hata": "Geçmiş tarihe randevu alınamaz."
            }), 400


        # Çarşamba günü kontrolü
        if randevu_tarihi.weekday() == 2:

            return jsonify({
                "hata": "Çarşamba günleri kapalıyız."
            }), 400


        # Geçerli çalışma saatleri
        calisma_saatleri = [
            "09:00",
            "10:00",
            "11:00",
            "13:00",
            "14:00",
            "15:00",
            "16:00",
            "17:00",
            "18:00",
            "19:00",
            "20:00"
        ]


        # Saat kontrolü
        if saat not in calisma_saatleri:

            return jsonify({
                "hata": "Geçersiz randevu saati."
            }), 400


        randevu_zamani = datetime.combine(
            randevu_tarihi,
            datetime.strptime(saat, "%H:%M").time(),
            tzinfo=ZoneInfo("Europe/Istanbul")
        )


        # Geçmiş saat kontrolü
        if randevu_zamani <= simdi:

            return jsonify({
                "hata": "Geçmiş saate randevu alınamaz."
            }), 400


        # Veri tabanı bağlantısı
        connection = get_db_connection()

        connection.autocommit = False

        cursor = connection.cursor()


        # Seçilen hizmet mevcut mu?
        cursor.execute("""
            SELECT HizmetID
            FROM dbo.Hizmetler
            WHERE HizmetID = ?
            AND AktifMi = 1
        """, (hizmet_id,))

        hizmet = cursor.fetchone()

        if hizmet is None:

            connection.rollback()

            return jsonify({
                "hata": "Seçilen hizmet bulunamadı."
            }), 404


        # Seçilen tarih ve saat dolu mu?
        cursor.execute("""
            SELECT RandevuID
            FROM dbo.Randevular
            WHERE Tarih = ?
            AND Saat = ?
            AND Durum <> N'İptal'
        """, (randevu_tarihi, saat))

        mevcut_randevu = cursor.fetchone()

        if mevcut_randevu is not None:

            connection.rollback()

            return jsonify({
                "hata": "Seçilen randevu saati doludur."
            }), 409


        # Müşteri telefon numarasından sorgulanır
        cursor.execute("""
            SELECT MusteriID
            FROM dbo.Musteriler WITH (UPDLOCK, HOLDLOCK)
            WHERE Telefon = ?
        """, (telefon,))

        musteri = cursor.fetchone()


        # Müşteri daha önce kayıtlıysa
        if musteri is not None:

            musteri_id = musteri.MusteriID


        # Müşteri kayıtlı değilse
        else:

            cursor.execute("""
                INSERT INTO dbo.Musteriler
                    (AdSoyad, Telefon)
                OUTPUT INSERTED.MusteriID
                VALUES (?, ?)
            """, (ad_soyad, telefon))

            musteri_id = cursor.fetchone()[0]


        # Yeni randevuyu oluştur
        cursor.execute("""
            INSERT INTO dbo.Randevular
                (MusteriID, HizmetID, Tarih, Saat, Durum)

            OUTPUT INSERTED.RandevuID

            VALUES (?, ?, ?, ?, N'Bekliyor')
        """, (
            musteri_id,
            hizmet_id,
            randevu_tarihi,
            saat
        ))


        randevu_id = cursor.fetchone()[0]


        # Değişiklikleri kaydet
        connection.commit()

        cursor.close()


        return jsonify({
            "mesaj": "Randevunuz başarıyla oluşturuldu.",
            "randevuId": randevu_id,
            "durum": "Bekliyor"
        }), 201


    except pyodbc.IntegrityError:

        if connection is not None:
            connection.rollback()

        app.logger.exception("Veri bütünlüğü hatası")

        return jsonify({
            "hata": "Kayıt çakışması oluştu. Lütfen tekrar deneyiniz."
        }), 409


    except Exception:

        if connection is not None:
            connection.rollback()

        app.logger.exception("Randevu kayıt hatası")

        return jsonify({
            "hata": "Randevu oluşturulurken bir hata meydana geldi."
        }), 500


    finally:

        if connection is not None:
            connection.close()


# Seçilen tarihteki dolu randevu saatlerini getir
@app.route("/api/dolu-saatler", methods=["GET"])
def dolu_saatler():

    connection = None

    try:

        tarih = request.args.get("tarih", "")

        # Tarih formatını kontrol et
        try:
            randevu_tarihi = date.fromisoformat(tarih)

        except ValueError:
            return jsonify({
                "hata": "Geçersiz tarih."
            }), 400


        # Veri tabanı bağlantısı
        connection = get_db_connection()
        cursor = connection.cursor()


        # İptal edilmeyen randevuların saatlerini getir
        cursor.execute("""
            SELECT Saat
            FROM dbo.Randevular
            WHERE Tarih = ?
            AND Durum <> N'İptal'
            ORDER BY Saat
        """, (randevu_tarihi,))


        dolu_saat_listesi = []

        for row in cursor.fetchall():

            dolu_saat_listesi.append(
                row.Saat.strftime("%H:%M")
            )

        cursor.close()


        return jsonify({
            "tarih": tarih,
            "doluSaatler": dolu_saat_listesi
        })


    except Exception:

        app.logger.exception("Dolu saat sorgulama hatası")

        return jsonify({
            "hata": "Randevu saatleri getirilemedi."
        }), 500


    finally:

        if connection is not None:
            connection.close()

# Yönetici giriş sayfası
@app.route("/login")
def login():

    if session.get("yonetici_id"):
        return redirect(url_for("admin"))

    return render_template("login.html")



# Yönetici giriş API'si
@app.route("/api/login", methods=["POST"])
@limiter.limit("5 per minute")
def yonetici_giris():

    connection = None

    try:

        veri = request.get_json(silent=True)

        if not isinstance(veri, dict):
            return jsonify({
                "hata": "Geçersiz istek."
            }), 400

        kullanici_adi = veri.get("kullaniciAdi", "")
        parola = veri.get("parola", "")

        if not isinstance(kullanici_adi, str) or not isinstance(parola, str):
            return jsonify({
                "hata": "Geçersiz giriş bilgileri."
            }), 400

        kullanici_adi = kullanici_adi.strip()

        if not kullanici_adi or not parola:
            return jsonify({
                "hata": "Kullanıcı adı ve parola zorunludur."
            }), 400

        if len(kullanici_adi) > 50 or len(parola) > 256:
            return jsonify({
                "hata": "Geçersiz giriş bilgileri."
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT YoneticiID, KullaniciAdi, ParolaHash
            FROM dbo.Yoneticiler
            WHERE KullaniciAdi = ?
            AND AktifMi = 1
        """, (kullanici_adi,))

        yonetici = cursor.fetchone()

        cursor.close()

        # Kullanıcı adı ve parola kontrolü
        if yonetici is None or not check_password_hash(
            yonetici.ParolaHash, parola
        ):
            return jsonify({
                "hata": "Kullanıcı adı veya parola hatalı."
            }), 401

        # Önceki oturum bilgilerini temizle
        session.clear()

        # Yeni yönetici oturumu oluştur
        session["yonetici_id"] = yonetici.YoneticiID
        session["kullanici_adi"] = yonetici.KullaniciAdi
        session.permanent = True

        return jsonify({
            "mesaj": "Giriş başarılı.",
            "redirect": url_for("admin")
        }), 200

    except Exception:

        app.logger.exception("Yönetici giriş hatası")

        return jsonify({
            "hata": "Giriş sırasında bir hata oluştu."
        }), 500

    finally:

        if connection is not None:
            connection.close()

# Yönetici oturum kontrolü
def yonetici_gerekli(fonksiyon):

    @wraps(fonksiyon)
    def kontrol(*args, **kwargs):

        if not session.get("yonetici_id"):
            return redirect(url_for("login"))

        return fonksiyon(*args, **kwargs)

    return kontrol


# Yönetici paneli
@app.route("/admin")
@yonetici_gerekli
def admin():

    return render_template("admin.html")





# Yönetici paneli için randevuları listele
@app.route("/api/admin/randevular", methods=["GET"])
def admin_randevular():

    # Yönetici oturum kontrolü
    if not session.get("yonetici_id"):

        return jsonify({
            "hata": "Bu işlem için yönetici girişi gereklidir."
        }), 401

    connection = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        # Randevu, müşteri ve hizmet tablolarını birleştir
        cursor.execute("""
            SELECT
                R.RandevuID,
                M.AdSoyad,
                M.Telefon,
                H.HizmetAdi,
                H.Fiyat,
                R.Tarih,
                R.Saat,
                R.Durum
            FROM dbo.Randevular AS R
            INNER JOIN dbo.Musteriler AS M
                ON R.MusteriID = M.MusteriID
            INNER JOIN dbo.Hizmetler AS H
                ON R.HizmetID = H.HizmetID
            ORDER BY R.Tarih DESC, R.Saat DESC
        """)

        randevu_listesi = []

        # Veri tabanından gelen kayıtları düzenle
        for row in cursor.fetchall():

            randevu_listesi.append({
                "id": row.RandevuID,
                "adSoyad": row.AdSoyad,
                "telefon": row.Telefon,
                "hizmet": row.HizmetAdi,
                "fiyat": float(row.Fiyat),
                "tarih": row.Tarih.strftime("%Y-%m-%d"),
                "saat": row.Saat.strftime("%H:%M"),
                "durum": row.Durum
            })

        cursor.close()

        return jsonify(randevu_listesi)

    except Exception:

        app.logger.exception("Randevu listeleme hatası")

        return jsonify({
            "hata": "Randevular listelenirken bir hata oluştu."
        }), 500

    finally:

        if connection is not None:
            connection.close()



# Randevu durumunu güncelle
@app.route("/api/admin/randevular/<int:randevu_id>/durum",
           methods=["PATCH"])
def randevu_durum_guncelle(randevu_id):

    # Yönetici oturum kontrolü
    if not session.get("yonetici_id"):

        return jsonify({
            "hata": "Yönetici girişi gereklidir."
        }), 401

    connection = None

    try:

        veri = request.get_json(silent=True)

        if not isinstance(veri, dict):

            return jsonify({
                "hata": "Geçersiz istek."
            }), 400

        yeni_durum = veri.get("durum")

        # Geçerli durumlar
        gecerli_durumlar = [
            "Onaylandı",
            "Tamamlandı",
            "İptal"
        ]

        if yeni_durum not in gecerli_durumlar:

            return jsonify({
                "hata": "Geçersiz randevu durumu."
            }), 400

        connection = get_db_connection()
        connection.autocommit = False

        cursor = connection.cursor()

        # Randevunun mevcut durumunu getir
        cursor.execute("""
            SELECT Durum
            FROM dbo.Randevular WITH (UPDLOCK, HOLDLOCK)
            WHERE RandevuID = ?
        """, (randevu_id,))

        randevu = cursor.fetchone()

        if randevu is None:

            connection.rollback()

            return jsonify({
                "hata": "Randevu bulunamadı."
            }), 404

        mevcut_durum = randevu.Durum

        # İzin verilen durum geçişleri
        izinli_gecisler = {
            "Bekliyor": ["Onaylandı", "İptal"],
            "Onaylandı": ["Tamamlandı", "İptal"],
            "Tamamlandı": [],
            "İptal": []
        }

        if yeni_durum not in izinli_gecisler.get(
            mevcut_durum, []
        ):

            connection.rollback()

            return jsonify({
                "hata": "Bu durum değişikliğine izin verilmiyor."
            }), 409

        # Randevu durumunu güncelle
        cursor.execute("""
            UPDATE dbo.Randevular
            SET Durum = ?
            WHERE RandevuID = ?
        """, (yeni_durum, randevu_id))

        connection.commit()

        cursor.close()

        return jsonify({
            "mesaj": "Randevu durumu güncellendi.",
            "randevuId": randevu_id,
            "durum": yeni_durum
        }), 200

    except Exception:

        if connection is not None:
            connection.rollback()

        app.logger.exception("Randevu güncelleme hatası")

        return jsonify({
            "hata": "Randevu güncellenirken hata oluştu."
        }), 500

    finally:

        if connection is not None:
            connection.close()


# Randevu silme işlemi
@app.route("/api/admin/randevular/<int:randevu_id>",
           methods=["DELETE"])
def randevu_sil(randevu_id):

    # Yönetici oturum kontrolü
    if not session.get("yonetici_id"):

        return jsonify({
            "hata": "Yönetici girişi gereklidir."
        }), 401

    connection = None

    try:

        connection = get_db_connection()
        connection.autocommit = False

        cursor = connection.cursor()

        # Randevunun mevcut durumunu kontrol et
        cursor.execute("""
            SELECT Durum
            FROM dbo.Randevular WITH (UPDLOCK, HOLDLOCK)
            WHERE RandevuID = ?
        """, (randevu_id,))

        randevu = cursor.fetchone()

        # Randevu bulunamadığında
        if randevu is None:

            connection.rollback()

            return jsonify({
                "hata": "Randevu bulunamadı."
            }), 404

        # Aktif randevuların silinmesini engelle
        if randevu.Durum not in ["Tamamlandı", "İptal"]:

            connection.rollback()

            return jsonify({
                "hata": "Sadece tamamlanmış veya iptal edilmiş "
                        "randevular silinebilir."
            }), 409

        # Randevuyu sil
        cursor.execute("""
            DELETE FROM dbo.Randevular
            WHERE RandevuID = ?
        """, (randevu_id,))

        connection.commit()

        cursor.close()

        return jsonify({
            "mesaj": "Randevu başarıyla silindi.",
            "randevuId": randevu_id
        }), 200

    except Exception:

        if connection is not None:
            connection.rollback()

        app.logger.exception("Randevu silme hatası")

        return jsonify({
            "hata": "Randevu silinirken bir hata oluştu."
        }), 500

    finally:

        if connection is not None:
            connection.close()





# Yönetici çıkış işlemi
@app.route("/logout", methods=["POST"])
@yonetici_gerekli
def logout():

    session.clear()

    return redirect(url_for("login"))

# Uygulamayı çalıştır
if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=app.config["DEBUG"]
    )
