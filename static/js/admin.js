
// Randevu tablosu
const liste = document.getElementById("liste");

// Filtreleme elemanları
const filtreTarih = document.getElementById("filtreTarih");
const filtreDurum = document.getElementById("filtreDurum");
const filtreleButon = document.getElementById("filtreleButon");
const filtreTemizle = document.getElementById("filtreTemizle");

// CSRF güvenlik tokeni
const csrfToken = document
    .querySelector('meta[name="csrf-token"]')
    .getAttribute("content");


// Randevuları veri tabanından getir
async function randevulariGetir() {

    try {

        const response = await fetch("/api/admin/randevular", {
            credentials: "same-origin",
            cache: "no-store"
        });

        if (response.status === 401) {

            window.location.replace("/login");
            return;

        }

        if (!response.ok) {

            throw new Error("Randevular getirilemedi.");

        }

        const tumRandevular = await response.json();

        istatistikleriGuncelle(tumRandevular);

        // Tarih ve durum filtreleme
        const randevular = tumRandevular.filter(randevu => {

            const tarihUygun =
                !filtreTarih.value ||
                randevu.tarih === filtreTarih.value;

            const durumUygun =
                !filtreDurum.value ||
                randevu.durum === filtreDurum.value;

            return tarihUygun && durumUygun;

        });

        liste.replaceChildren();

        if (randevular.length === 0) {

            tabloMesaji("Henüz kayıtlı randevu bulunmamaktadır.");
            return;

        }

        randevular.forEach(randevu => {

            const satir = document.createElement("tr");

            satir.dataset.id = randevu.id;

            const bilgiler = [

                randevu.adSoyad,
                randevu.telefon,
                randevu.hizmet,
                tarihDuzenle(randevu.tarih),
                randevu.saat,
                randevu.durum

            ];

            bilgiler.forEach(bilgi => {

                const hucre = document.createElement("td");

                hucre.textContent = bilgi;

                satir.appendChild(hucre);

            });


            // İşlem butonlarının bulunduğu hücre
            const islemHucre = document.createElement("td");

            if (randevu.durum === "Bekliyor") {

                islemHucre.appendChild(
                    butonOlustur(
                        "Onayla",
                        "onayla-buton",
                        randevu.id,
                        "Onaylandı"
                    )
                );

                islemHucre.appendChild(
                    butonOlustur(
                        "İptal Et",
                        "iptal-buton",
                        randevu.id,
                        "İptal"
                    )
                );

            } else if (randevu.durum === "Onaylandı") {

                islemHucre.appendChild(
                    butonOlustur(
                        "Tamamla",
                        "tamamla-buton",
                        randevu.id,
                        "Tamamlandı"
                    )
                );

                islemHucre.appendChild(
                    butonOlustur(
                        "İptal Et",
                        "iptal-buton",
                        randevu.id,
                        "İptal"
                    )
                );

            } else {

                islemHucre.textContent = "—";

            }

            satir.appendChild(islemHucre);


            // Silme sütunu
            const silHucre = document.createElement("td");

            if (
                randevu.durum === "Tamamlandı" ||
                randevu.durum === "İptal"
            ) {

                const silButon = document.createElement("button");

                silButon.type = "button";

                silButon.textContent = "Sil";

                silButon.className = "sil-buton";

                silButon.addEventListener("click", async function () {

                    silButon.disabled = true;

                    try {

                        await randevuSil(randevu.id);

                    } finally {

                        silButon.disabled = false;

                    }

                });

                silHucre.appendChild(silButon);

            } else {

                silHucre.textContent = "—";

            }

            satir.appendChild(silHucre);

            liste.appendChild(satir);

        });

    } catch (error) {

        console.error("Randevu listeleme hatası:", error);

        tabloMesaji("Randevular yüklenirken bir hata oluştu.");

    }

}


// İşlem butonu oluştur
function butonOlustur(metin, sinif, id, durum) {

    const buton = document.createElement("button");

    buton.type = "button";

    buton.textContent = metin;

    buton.className = sinif;

    buton.addEventListener("click", async function () {

        if (buton.disabled) {
            return;
        }

        buton.disabled = true;

        try {

            await durumGuncelle(id, durum);

        } finally {

            buton.disabled = false;

        }

    });

    return buton;

}


// Randevu durumunu güncelle
async function durumGuncelle(id, durum) {

    const onay = confirm(
        `Randevu durumunu "${durum}" olarak değiştirmek istiyor musunuz?`
    );

    if (!onay) {

        return;

    }

    try {

        const response = await fetch(
            `/api/admin/randevular/${id}/durum`,
            {

                method: "PATCH",

                credentials: "same-origin",

                headers: {

                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken

                },

                body: JSON.stringify({

                    durum: durum

                })

            }
        );

        if (response.status === 401) {

            window.location.replace("/login");
            return;

        }

        const sonuc = await response.json();

        if (!response.ok) {

            alert(sonuc.hata || "İşlem başarısız.");

            await randevulariGetir();

            return;

        }

        await randevulariGetir();

    } catch (error) {

        console.error("Durum güncelleme hatası:", error);

        alert("Sunucu ile iletişim kurulamadı.");

    }

}


// Randevuyu veri tabanından sil
async function randevuSil(id) {

    const onay = confirm(
        "Bu randevuyu kalıcı olarak silmek istediğinizden emin misiniz?"
    );

    if (!onay) {

        return;

    }

    try {

        const response = await fetch(
            `/api/admin/randevular/${id}`,
            {

                method: "DELETE",

                credentials: "same-origin",

                headers: {

                    "X-CSRFToken": csrfToken

                }

            }
        );

        // Oturum kontrolü
        if (response.status === 401) {

            window.location.replace("/login");

            return;

        }

        const sonuc = await response.json();

        // Başarısız silme işlemi
        if (!response.ok) {

            alert(sonuc.hata || "Randevu silinemedi.");

            await randevulariGetir();

            return;

        }

        // Başarılı silme işlemi
        alert("Randevu başarıyla silindi.");

        // Randevu tablosunu yenile
        await randevulariGetir();

    } catch (error) {

        console.error("Randevu silme hatası:", error);

        alert("Sunucu ile iletişim kurulamadı.");

    }

}

// Randevu istatistiklerini güncelle
function istatistikleriGuncelle(randevular) {

    const toplam = randevular.length;

    const bekleyen = randevular.filter(
        r => r.durum === "Bekliyor"
    ).length;

    const onaylanan = randevular.filter(
        r => r.durum === "Onaylandı"
    ).length;

    const tamamlanan = randevular.filter(
        r => r.durum === "Tamamlandı"
    ).length;

    const iptal = randevular.filter(
        r => r.durum === "İptal"
    ).length;

    document.getElementById("toplamSayisi")
        .textContent = toplam;

    document.getElementById("bekleyenSayisi")
        .textContent = bekleyen;

    document.getElementById("onaylananSayisi")
        .textContent = onaylanan;

    document.getElementById("tamamlananSayisi")
        .textContent = tamamlanan;

    document.getElementById("iptalSayisi")
        .textContent = iptal;

}




// Tarihi Türkçe formata dönüştür
function tarihDuzenle(tarih) {

    const parcalar = tarih.split("-");

    return `${parcalar[2]}.${parcalar[1]}.${parcalar[0]}`;

}


// Tablo içerisinde mesaj göster
function tabloMesaji(mesaj) {

    liste.replaceChildren();

    const satir = document.createElement("tr");

    const hucre = document.createElement("td");

    hucre.colSpan = 8;

    hucre.textContent = mesaj;

    hucre.style.textAlign = "center";

    satir.appendChild(hucre);

    liste.appendChild(satir);

}

// Filtreleme işlemi
filtreleButon.addEventListener("click", function () {

    randevulariGetir();

});


// Filtreleri temizle
filtreTemizle.addEventListener("click", function () {

    filtreTarih.value = "";
    filtreDurum.value = "";

    randevulariGetir();

});


// Sayfa açıldığında randevuları getir
randevulariGetir();
