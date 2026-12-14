import pyodbc
from getpass import getpass
from werkzeug.security import generate_password_hash


def yonetici_olustur():

    connection = None

    kullanici_adi = input("Yönetici kullanıcı adı: ").strip()

    if not kullanici_adi or len(kullanici_adi) > 50:
        print("Geçersiz kullanıcı adı.")
        return

    parola = getpass("Yönetici parolası: ")
    parola_tekrar = getpass("Parolayı tekrar giriniz: ")

    if parola != parola_tekrar:
        print("Parolalar eşleşmiyor.")
        return

    if len(parola) < 8:
        print("Parola en az 8 karakter olmalıdır.")
        return

    parola_hash = generate_password_hash(parola)

    sql_parola = getpass("MSSQL sa parolası: ")

    try:

        connection = pyodbc.connect(
            "DRIVER={ODBC Driver 18 for SQL Server};"
            "SERVER=localhost,1434;"
            "DATABASE=KuaforRandevuDB;"
            "UID=sa;"
            "PWD={" + sql_parola.replace("}", "}}") + "};"
            "Encrypt=yes;"
            "TrustServerCertificate=yes;",
            autocommit=False
        )

        cursor = connection.cursor()

        # Kullanıcı adı kontrolü
        cursor.execute("""
            SELECT YoneticiID
            FROM dbo.Yoneticiler
            WHERE KullaniciAdi = ?
        """, (kullanici_adi,))

        if cursor.fetchone() is not None:
            print("Bu kullanıcı adı zaten kayıtlı.")
            return

        # Yönetici hesabını oluştur
        cursor.execute("""
            INSERT INTO dbo.Yoneticiler
                (KullaniciAdi, ParolaHash, AktifMi)
            VALUES (?, ?, 1)
        """, (kullanici_adi, parola_hash))

        connection.commit()

        print("Yönetici hesabı başarıyla oluşturuldu.")

        cursor.close()

    except pyodbc.Error as hata:

        if connection is not None:
            connection.rollback()

        print("Veri tabanı hatası:", hata)

    finally:

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    yonetici_olustur()