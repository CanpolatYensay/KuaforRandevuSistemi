
# Kuaför Randevu Sistemi

Python Flask ve Microsoft SQL Server kullanılarak geliştirilen, müşterilerin çevrim içi randevu oluşturabildiği ve yöneticilerin randevuları yönetebildiği web tabanlı bir randevu sistemidir.

## Projenin Amacı

Kuaför işletmelerinin randevu süreçlerini dijital ortama taşımak, randevu çakışmalarını önlemek ve müşteri kayıtlarının merkezi bir veri tabanı üzerinden yönetilmesini sağlamaktır.

## Kullanılan Teknolojiler

| Teknoloji | Kullanım Alanı |
|---|---|
| Python 3.12 | Backend geliştirme |
| Flask | Web uygulaması |
| Microsoft SQL Server | Veri tabanı |
| Docker | Veri tabanı çalışma ortamı |
| PyODBC | Veri tabanı bağlantısı |
| HTML5 | Web arayüzü |
| CSS3 | Arayüz tasarımı |
| JavaScript | Dinamik işlemler |
| Flask-WTF | CSRF koruması |
| Flask-Limiter | İstek sınırlandırma |
| Pytest | Otomatik testler |
| Git ve GitHub | Sürüm kontrolü |

## Proje Özellikleri

### Müşteri Paneli

- Çevrim içi randevu oluşturma
- Hizmet ve fiyat görüntüleme
- Tarih ve saat seçimi
- Dolu saatlerin otomatik kontrolü
- Randevu çakışmalarının önlenmesi
- Telefon numarası doğrulama
- Geçmiş tarih ve saat kontrolü
- İşletmenin çalışma saatlerinin kontrolü

### Yönetici Paneli

- Güvenli yönetici girişi
- Oturum yönetimi
- Randevuların listelenmesi
- Randevu durumlarının güncellenmesi
- Randevu onaylama ve iptal etme
- Tamamlanan randevuların yönetilmesi
- Randevu silme
- Güvenli çıkış işlemi

## Proje Klasör Yapısı

```text
KuaforRandevuSistemi/
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   └── permissions.sql
├── static/
│   ├── css/
│   │   ├── admin.css
│   │   ├── login.css
│   │   └── style.css
│   ├── fotograflar/
│   └── js/
│       ├── admin.js
│       └── script.js
├── templates/
│   ├── admin.html
│   ├── index.html
│   └── login.html
├── tests/
│   ├── conftest.py
│   ├── test_guvenlik.py
│   ├── test_randevular.py
│   └── test_sayfalar.py
├── .env.example
├── .gitignore
├── app.py
├── config.py
├── create_admin.py
├── db.py
├── requirements.txt
└── README.md
```

## Veri Tabanı Tasarımı

Veri tabanı dört temel tablodan oluşmaktadır.

| Tablo | Açıklama |
|---|---|
| Musteriler | Müşteri bilgileri |
| Hizmetler | Hizmetler ve fiyat bilgileri |
| Randevular | Randevu kayıtları |
| Yoneticiler | Yönetici hesapları |

### Tablo İlişkileri

```mermaid
erDiagram
    Musteriler ||--o{ Randevular : olusturur
    Hizmetler ||--o{ Randevular : icerir

    Musteriler {
        int MusteriID PK
        nvarchar AdSoyad
        varchar Telefon UK
        datetime2 KayitTarihi
    }

    Hizmetler {
        int HizmetID PK
        nvarchar HizmetAdi UK
        decimal Fiyat
        bit AktifMi
    }

    Randevular {
        int RandevuID PK
        int MusteriID FK
        int HizmetID FK
        date Tarih
        time Saat
        nvarchar Durum
        datetime2 OlusturmaZamani
    }

    Yoneticiler {
        int YoneticiID PK
        nvarchar KullaniciAdi UK
        nvarchar ParolaHash
        bit AktifMi
    }
```

Veri bütünlüğünü sağlamak için Primary Key, Foreign Key, UNIQUE ve CHECK kısıtlamaları kullanılmıştır.

Aynı tarih ve saate birden fazla aktif randevu oluşturulması filtrelenmiş benzersiz indeks ile engellenmektedir.

## Güvenlik Önlemleri

- Hashlenmiş yönetici parolaları
- CSRF koruması
- Rate limiting
- Parametreli SQL sorguları
- Yetkilendirme kontrolleri
- Oturum tabanlı kimlik doğrulama
- HttpOnly ve SameSite çerez ayarları
- HTTP güvenlik başlıkları
- Sunucu taraflı veri doğrulama
- Sınırlandırılmış veri tabanı kullanıcı yetkileri
- Ortam değişkenleri ile gizli bilgi yönetimi
- Hata kayıtlarının loglanması

## Kurulum

### 1. Projeyi klonlayın

```bash
git clone https://github.com/CanpolatYensay/KuaforRandevuSistemi.git
cd KuaforRandevuSistemi
```

### 2. Sanal ortam oluşturun

```bash
python3 -m venv venv
```

macOS ve Linux:

```bash
source venv/bin/activate
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Python bağımlılıklarını yükleyin

```bash
python -m pip install -r requirements.txt
```

### 4. Veri tabanını hazırlayın

Microsoft SQL Server ve Microsoft ODBC Driver 18 kurulu olmalıdır.

SQL Server üzerinde aşağıdaki işlemleri sırasıyla gerçekleştirin:

1. `database/schema.sql` dosyasını çalıştırın.
2. `database/seed.sql` dosyasını çalıştırın.
3. Güçlü ve benzersiz bir parola ile `kuafor_app` isimli SQL Server giriş hesabı oluşturun.
4. `database/permissions.sql` dosyasını çalıştırın.

### 5. Ortam değişkenlerini yapılandırın

`.env.example` dosyasını örnek alarak `.env` dosyasını oluşturun.

```env
DB_SERVER=localhost
DB_PORT=1434
DB_NAME=KuaforRandevuDB
DB_USER=kuafor_app
DB_PASSWORD=
DB_DRIVER=ODBC Driver 18 for SQL Server
SECRET_KEY=
```

Veri tabanı parolasını ve bağlantı portunu kendi ortamınıza göre düzenleyin.

Güvenli bir SECRET_KEY oluşturmak için:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Oluşturulan anahtarı `.env` dosyasına ekleyin.

### 6. Yönetici hesabı oluşturun

```bash
python create_admin.py
```

İstenen yönetici ve veri tabanı bilgilerini girin.

### 7. Uygulamayı başlatın

```bash
python app.py
```

Müşteri paneli:

http://127.0.0.1:5000

Yönetici giriş ekranı:

http://127.0.0.1:5000/login

## API Endpointleri

| Metot | Endpoint | Açıklama |
|---|---|---|
| GET | / | Ana sayfa |
| GET | /login | Yönetici giriş ekranı |
| POST | /api/login | Yönetici kimlik doğrulama |
| POST | /logout | Oturum kapatma |
| GET | /admin | Yönetici paneli |
| GET | /api/hizmetler | Hizmetleri listeleme |
| GET | /api/dolu-saatler | Dolu saatleri görüntüleme |
| POST | /api/randevular | Randevu oluşturma |
| GET | /api/admin/randevular | Randevuları listeleme |
| PATCH | /api/admin/randevular/{id}/durum | Randevu durumunu güncelleme |
| DELETE | /api/admin/randevular/{id} | Randevu silme |

## Otomatik Testler

Projenin güvenlik, sayfa erişimi ve veri doğrulama işlemleri Pytest kullanılarak test edilmiştir.

Testleri çalıştırmak için:

```bash
python -m pytest -v
```

### Test Sonuçları

| Test Kategorisi | Başarılı | Toplam |
|---|---:|---:|
| Güvenlik testleri | 5 | 5 |
| Randevu doğrulama testleri | 6 | 6 |
| Sayfa testleri | 4 | 4 |
| Toplam | 15 | 15 |

- Başarı oranı: %100
- Başarısız test: 0

Bu sonuçlar mevcut otomatik test senaryolarını kapsamaktadır.

## Geliştirme Ortamı

Proje macOS işletim sistemi üzerinde Visual Studio Code kullanılarak geliştirilmiştir.

Flask geliştirme sunucusu yerel kullanım içindir. Üretim ortamında HTTPS, uygun bir WSGI sunucusu ve üretime uygun güvenlik yapılandırması kullanılmalıdır.

## Gelecekte Eklenebilecek Özellikler

- SMS ve e-posta bildirimleri
- Birden fazla personel desteği
# Kuaför Randevu Sistemi

Python Flask ve Microsoft SQL Server kullanılarak geliştirilen, müşterilerin çevrim içi randevu oluşturabildiği ve yöneticilerin randevuları yönetebildiği web tabanlı bir randevu sistemidir.

## Projenin Amacı

Kuaför işletmelerinin randevu süreçlerini dijital ortama taşımak, randevu çakışmalarını önlemek ve müşteri kayıtlarının merkezi bir veri tabanı üzerinden yönetilmesini sağlamaktır.

## Kullanılan Teknolojiler

| Teknoloji | Kullanım Alanı |
|---|---|
| Python 3.12 | Backend geliştirme |
| Flask | Web uygulaması |
| Microsoft SQL Server | Veri tabanı |
| Docker | Veri tabanı çalışma ortamı |
| PyODBC | Veri tabanı bağlantısı |
| HTML5 | Web arayüzü |
| CSS3 | Arayüz tasarımı |
| JavaScript | Dinamik işlemler |
| Flask-WTF | CSRF koruması |
| Flask-Limiter | İstek sınırlandırma |
| Pytest | Otomatik testler |
| Git ve GitHub | Sürüm kontrolü |

## Proje Özellikleri

### Müşteri Paneli

- Çevrim içi randevu oluşturma
- Hizmet ve fiyat görüntüleme
- Tarih ve saat seçimi
- Dolu saatlerin otomatik kontrolü
- Randevu çakışmalarının önlenmesi
- Telefon numarası doğrulama
- Geçmiş tarih ve saat kontrolü
- İşletmenin çalışma saatlerinin kontrolü

### Yönetici Paneli

- Güvenli yönetici girişi
- Oturum yönetimi
- Randevuların listelenmesi
- Randevu durumlarının güncellenmesi
- Randevu onaylama ve iptal etme
- Tamamlanan randevuların yönetilmesi
- Randevu silme
- Güvenli çıkış işlemi

## Proje Klasör Yapısı

```text
KuaforRandevuSistemi/
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   └── permissions.sql
├── static/
│   ├── css/
│   │   ├── admin.css
│   │   ├── login.css
│   │   └── style.css
│   ├── fotograflar/
│   └── js/
│       ├── admin.js
│       └── script.js
├── templates/
│   ├── admin.html
│   ├── index.html
│   └── login.html
├── tests/
│   ├── conftest.py
│   ├── test_guvenlik.py
│   ├── test_randevular.py
│   └── test_sayfalar.py
├── .env.example
├── .gitignore
├── app.py
├── config.py
├── create_admin.py
├── db.py
├── requirements.txt
└── README.md
```

## Veri Tabanı Tasarımı

Veri tabanı dört temel tablodan oluşmaktadır.

| Tablo | Açıklama |
|---|---|
| Musteriler | Müşteri bilgileri |
| Hizmetler | Hizmetler ve fiyat bilgileri |
| Randevular | Randevu kayıtları |
| Yoneticiler | Yönetici hesapları |

### Tablo İlişkileri

```mermaid
erDiagram
    Musteriler ||--o{ Randevular : olusturur
    Hizmetler ||--o{ Randevular : icerir

    Musteriler {
        int MusteriID PK
        nvarchar AdSoyad
        varchar Telefon UK
        datetime2 KayitTarihi
    }

    Hizmetler {
        int HizmetID PK
        nvarchar HizmetAdi UK
        decimal Fiyat
        bit AktifMi
    }

    Randevular {
        int RandevuID PK
        int MusteriID FK
        int HizmetID FK
        date Tarih
        time Saat
        nvarchar Durum
        datetime2 OlusturmaZamani
    }

    Yoneticiler {
        int YoneticiID PK
        nvarchar KullaniciAdi UK
        nvarchar ParolaHash
        bit AktifMi
    }
```

Veri bütünlüğünü sağlamak için Primary Key, Foreign Key, UNIQUE ve CHECK kısıtlamaları kullanılmıştır.

Aynı tarih ve saate birden fazla aktif randevu oluşturulması filtrelenmiş benzersiz indeks ile engellenmektedir.

## Güvenlik Önlemleri

- Hashlenmiş yönetici parolaları
- CSRF koruması
- Rate limiting
- Parametreli SQL sorguları
- Yetkilendirme kontrolleri
- Oturum tabanlı kimlik doğrulama
- HttpOnly ve SameSite çerez ayarları
- HTTP güvenlik başlıkları
- Sunucu taraflı veri doğrulama
- Sınırlandırılmış veri tabanı kullanıcı yetkileri
- Ortam değişkenleri ile gizli bilgi yönetimi
- Hata kayıtlarının loglanması

## Kurulum

### 1. Projeyi klonlayın

```bash
git clone https://github.com/CanpolatYensay/KuaforRandevuSistemi.git
cd KuaforRandevuSistemi
```

### 2. Sanal ortam oluşturun

```bash
python3 -m venv venv
```

macOS ve Linux:

```bash
source venv/bin/activate
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Python bağımlılıklarını yükleyin

```bash
python -m pip install -r requirements.txt
```

### 4. Veri tabanını hazırlayın

Microsoft SQL Server ve Microsoft ODBC Driver 18 kurulu olmalıdır.

SQL Server üzerinde aşağıdaki işlemleri sırasıyla gerçekleştirin:

1. `database/schema.sql` dosyasını çalıştırın.
2. `database/seed.sql` dosyasını çalıştırın.
3. Güçlü ve benzersiz bir parola ile `kuafor_app` isimli SQL Server giriş hesabı oluşturun.
4. `database/permissions.sql` dosyasını çalıştırın.

### 5. Ortam değişkenlerini yapılandırın

`.env.example` dosyasını örnek alarak `.env` dosyasını oluşturun.

```env
DB_SERVER=localhost
DB_PORT=1434
DB_NAME=KuaforRandevuDB
DB_USER=kuafor_app
DB_PASSWORD=
DB_DRIVER=ODBC Driver 18 for SQL Server
SECRET_KEY=
```

Veri tabanı parolasını ve bağlantı portunu kendi ortamınıza göre düzenleyin.

Güvenli bir SECRET_KEY oluşturmak için:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Oluşturulan anahtarı `.env` dosyasına ekleyin.

### 6. Yönetici hesabı oluşturun

```bash
python create_admin.py
```

İstenen yönetici ve veri tabanı bilgilerini girin.

### 7. Uygulamayı başlatın

```bash
python app.py
```

Müşteri paneli:

http://127.0.0.1:5000

Yönetici giriş ekranı:

http://127.0.0.1:5000/login

## API Endpointleri

| Metot | Endpoint | Açıklama |
|---|---|---|
| GET | / | Ana sayfa |
| GET | /login | Yönetici giriş ekranı |
| POST | /api/login | Yönetici kimlik doğrulama |
| POST | /logout | Oturum kapatma |
| GET | /admin | Yönetici paneli |
| GET | /api/hizmetler | Hizmetleri listeleme |
| GET | /api/dolu-saatler | Dolu saatleri görüntüleme |
| POST | /api/randevular | Randevu oluşturma |
| GET | /api/admin/randevular | Randevuları listeleme |
| PATCH | /api/admin/randevular/{id}/durum | Randevu durumunu güncelleme |
| DELETE | /api/admin/randevular/{id} | Randevu silme |

## Otomatik Testler

Projenin güvenlik, sayfa erişimi ve veri doğrulama işlemleri Pytest kullanılarak test edilmiştir.

Testleri çalıştırmak için:

```bash
python -m pytest -v
```

### Test Sonuçları

| Test Kategorisi | Başarılı | Toplam |
|---|---:|---:|
| Güvenlik testleri | 5 | 5 |
| Randevu doğrulama testleri | 6 | 6 |
| Sayfa testleri | 4 | 4 |
| Toplam | 15 | 15 |

- Başarı oranı: %100
- Başarısız test: 0

Bu sonuçlar mevcut otomatik test senaryolarını kapsamaktadır.

## Geliştirme Ortamı

Proje macOS işletim sistemi üzerinde Visual Studio Code kullanılarak geliştirilmiştir.

Flask geliştirme sunucusu yerel kullanım içindir. Üretim ortamında HTTPS, uygun bir WSGI sunucusu ve üretime uygun güvenlik yapılandırması kullanılmalıdır.

## Gelecekte Eklenebilecek Özellikler

- SMS ve e-posta bildirimleri
- Birden fazla personel desteği
- Gelir ve randevu istatistikleri
- Çalışma saatlerinin yönetici panelinden düzenlenmesi
- Çevrim içi ödeme sistemi

## Geliştirici

**Canpolat Yensay**

Kayseri Üniversitesi - Yazılım Mühendisliği

GitHub: https://github.com/CanpolatYensay

- Gelir ve randevu istatistikleri
- Çalışma saatlerinin yönetici panelinden düzenlenmesi
- Çevrim içi ödeme sistemi

## Geliştirici

**Canpolat Yensay**

Kayseri Üniversitesi - Yazılım Mühendisliği

GitHub: https://github.com/CanpolatYensay
