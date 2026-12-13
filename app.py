from flask import Flask, jsonify, render_template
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


if __name__ == "__main__":
    app.run(debug=True, port=5000)