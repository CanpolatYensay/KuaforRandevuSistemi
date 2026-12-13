USE KuaforRandevuDB;
GO

SET NOCOUNT ON;
GO

-- Başlangıç hizmetleri ve fiyatları
INSERT INTO dbo.Hizmetler (HizmetAdi, Fiyat, AktifMi)
SELECT v.HizmetAdi, v.Fiyat, 1
FROM (VALUES
    (N'Saç Kesimi', 500.00),
    (N'Sakal Tıraşı', 200.00),
    (N'Saç + Sakal', 600.00),
    (N'Saç + Sakal + Yıkama', 700.00),
    (N'Çocuk Tıraşı', 300.00),
    (N'Saç Boyama', 1500.00),
    (N'Damat Tıraşı', 2000.00),
    (N'Kişisel Bakım', 300.00)
) AS v(HizmetAdi, Fiyat)
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.Hizmetler h
    WHERE h.HizmetAdi = v.HizmetAdi
);
GO

PRINT N'Hizmetler başarıyla eklendi.';
GO

SELECT * FROM dbo.Hizmetler;
GO