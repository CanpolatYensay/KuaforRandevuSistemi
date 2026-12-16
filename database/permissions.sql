-- Kuaför Randevu Sistemi
-- Uygulama kullanıcısı ve veri tabanı yetkileri
USE KuaforRandevuDB;


GO
-- SQL Server giriş hesabının kontrolü
IF SUSER_ID(N'kuafor_app') IS NULL
    BEGIN
        ;THROW 50001, N'Öncelikle kuafor_app giriş hesabını oluşturunuz.', 1;
    END


GO
-- Veri tabanı kullanıcısının oluşturulması
IF USER_ID(N'kuafor_app') IS NULL
    BEGIN
        CREATE USER kuafor_app FOR LOGIN kuafor_app;
    END


GO
-- Veri tabanına bağlantı yetkisi
GRANT CONNECT TO kuafor_app;


GO
-- Müşteri işlemleri
GRANT SELECT, INSERT, UPDATE
    ON dbo.Musteriler TO kuafor_app;


GO
-- Hizmet görüntüleme işlemleri
GRANT SELECT
    ON dbo.Hizmetler TO kuafor_app;


GO
-- Randevu yönetimi işlemleri
GRANT SELECT, INSERT, UPDATE, DELETE
    ON dbo.Randevular TO kuafor_app;


GO
-- Yönetici kimlik doğrulama işlemleri
GRANT SELECT
    ON dbo.Yoneticiler TO kuafor_app;


GO
PRINT N'Uygulama kullanıcısı yetkilendirmesi tamamlandı.';