
from flask import Flask, jsonify, render_template, request
from datetime import datetime, date
from zoneinfo import ZoneInfo
import re
import pyodbc

from config import Config
from db import get_db_connection


app = Flask(__name__)
app.config.from_object(Config)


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
        if len(ad_soyad) < 3 or len(ad_soyad) > 100:

            return jsonify({
                "hata": "Geçerli bir ad soyad giriniz."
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

            if hizmet_id <= 0:
                raise ValueError

        except (ValueError, TypeError):

            return jsonify({
                "hata": "Geçerli bir hizmet seçiniz."
            }), 400


        # Tarih kontrolü
        try:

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


        # Perşembe günü kontrolü
        if randevu_tarihi.weekday() == 3:

            return jsonify({
                "hata": "Perşembe günleri kapalıyız."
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


# Uygulamayı çalıştır
if __name__ == "__main__":
    app.run(debug=True, port=5000)
