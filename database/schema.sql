-- SQL Server oturum ayarları
SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET ARITHABORT ON;
SET NUMERIC_ROUNDABORT OFF;
GO

-- Veri tabanının oluşturulması
IF DB_ID(N'KuaforRandevuDB') IS NULL
BEGIN
    CREATE DATABASE KuaforRandevuDB;
END;
GO

USE KuaforRandevuDB;
GO

-- 1. Müşteriler tablosu
IF OBJECT_ID(N'dbo.Musteriler', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Musteriler (
        MusteriID INT IDENTITY(1,1) PRIMARY KEY,
        AdSoyad NVARCHAR(100) NOT NULL,
        Telefon VARCHAR(15) NOT NULL UNIQUE,
        KayitTarihi DATETIME2 NOT NULL DEFAULT SYSDATETIME()
    );
END;
GO

-- 2. Hizmetler tablosu
IF OBJECT_ID(N'dbo.Hizmetler', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Hizmetler (
        HizmetID INT IDENTITY(1,1) PRIMARY KEY,
        HizmetAdi NVARCHAR(100) NOT NULL UNIQUE,
        Fiyat DECIMAL(10,2) NOT NULL CHECK (Fiyat >= 0),
        AktifMi BIT NOT NULL DEFAULT 1
    );
END;
GO

-- 3. Randevular tablosu
IF OBJECT_ID(N'dbo.Randevular', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Randevular (
        RandevuID INT IDENTITY(1,1) PRIMARY KEY,
        MusteriID INT NOT NULL,
        HizmetID INT NOT NULL,
        Tarih DATE NOT NULL,
        Saat TIME(0) NOT NULL,
        Durum NVARCHAR(20) NOT NULL DEFAULT N'Bekliyor',
        OlusturmaZamani DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

        CONSTRAINT FK_Randevu_Musteri
            FOREIGN KEY (MusteriID)
            REFERENCES dbo.Musteriler(MusteriID),

        CONSTRAINT FK_Randevu_Hizmet
            FOREIGN KEY (HizmetID)
            REFERENCES dbo.Hizmetler(HizmetID),

        CONSTRAINT CK_Randevu_Durum
            CHECK (Durum IN (
                N'Bekliyor',
                N'Onaylandı',
                N'Tamamlandı',
                N'İptal'
            ))
    );
END;
GO

-- Randevu çakışmasını engelleyen indeks
IF NOT EXISTS (
    SELECT 1
    FROM sys.indexes
    WHERE name = N'UX_Randevu_Tarih_Saat'
    AND object_id = OBJECT_ID(N'dbo.Randevular')
)
BEGIN
    CREATE UNIQUE INDEX UX_Randevu_Tarih_Saat
    ON dbo.Randevular(Tarih, Saat)
    WHERE Durum <> N'İptal';
END;
GO

-- 4. Yöneticiler tablosu
IF OBJECT_ID(N'dbo.Yoneticiler', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Yoneticiler (
        YoneticiID INT IDENTITY(1,1) PRIMARY KEY,
        KullaniciAdi NVARCHAR(50) NOT NULL UNIQUE,
        ParolaHash NVARCHAR(255) NOT NULL,
        AktifMi BIT NOT NULL DEFAULT 1
    );
END;
GO

PRINT N'Veri tabanı kurulumu başarıyla tamamlandı.';
GO