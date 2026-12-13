
document.addEventListener("DOMContentLoaded", function () {

    const tarihInput = document.getElementById("tarih");
    const saatSelect = document.getElementById("saat");
    const hizmetSelect = document.getElementById("hizmet");
    const fiyatListesi = document.getElementById("fiyatListesi");
    const randevuForm = document.getElementById("randevuForm");
    const uyari = document.getElementById("uyari");

    // Bugünün tarihini belirle
    const bugun = new Date();

    const yil = bugun.getFullYear();
    const ay = String(bugun.getMonth() + 1).padStart(2, "0");
    const gun = String(bugun.getDate()).padStart(2, "0");

    const bugunTarihi = `${yil}-${ay}-${gun}`;

    tarihInput.min = bugunTarihi;


    // Randevu tarihi kontrolü
    tarihInput.addEventListener("change", function () {

        uyari.textContent = "";
        saatSelect.disabled = false;
        saatSelect.value = "";

        if (!tarihInput.value) {
            return;
        }

        const secilenTarih = new Date(
            tarihInput.value + "T00:00:00"
        );

        // Perşembe günleri kapalı
        if (secilenTarih.getDay() === 4) {

            uyari.textContent =
                "Perşembe günleri kapalıyız.";

            tarihInput.value = "";
            saatSelect.disabled = true;

            return;
        }

        // Geçmiş tarih kontrolü
        if (tarihInput.value < bugunTarihi) {

            uyari.textContent =
                "Geçmiş bir tarihe randevu alamazsınız.";

            tarihInput.value = "";
            saatSelect.disabled = true;

        }

    });


    // Hizmet açıklamaları
    const aciklamalar = {

        "Saç Kesimi":
            "Profesyonel saç kesimi yapılır.",

        "Sakal Tıraşı":
            "Profesyonel sakal tıraşı yapılır.",

        "Saç + Sakal":
            "Saç kesimi ve sakal tıraşı birlikte uygulanır.",

        "Saç + Sakal + Yıkama":
            "Saç kesimi, sakal tıraşı ve yıkama işlemi uygulanır.",

        "Çocuk Tıraşı":
            "Çocuklara uygun profesyonel saç kesimi yapılır.",

        "Saç Boyama":
            "Profesyonel boya ürünleri ile saç boyama işlemi yapılır.",

        "Damat Tıraşı":
            "Profesyonel damat tıraşı yapılır.",

        "Kişisel Bakım":
            "Profesyonel bakım ürünleri ile cilt bakım işlemi yapılır."

    };


    // Veri tabanından hizmetleri getir
    async function hizmetleriGetir() {

        try {

            const response = await fetch("/api/hizmetler");

            if (!response.ok) {
                throw new Error("Hizmetler getirilemedi.");
            }

            const hizmetler = await response.json();

            if (!Array.isArray(hizmetler)) {
                throw new Error("Geçersiz veri formatı.");
            }

            // API verilerini kontrol et
            for (const hizmet of hizmetler) {

                if (
                    !Number.isInteger(hizmet.id) ||
                    typeof hizmet.hizmet !== "string" ||
                    hizmet.hizmet.trim() === "" ||
                    hizmet.fiyat == null ||
                    !Number.isFinite(Number(hizmet.fiyat))
                ) {
                    throw new Error("Geçersiz hizmet bilgisi.");
                }

            }

            // Hizmet seçim alanını temizle
            hizmetSelect.innerHTML =
                '<option value="">Hizmet Seçiniz</option>';

            // Fiyat listesini temizle
            fiyatListesi.innerHTML = "";


            hizmetler.forEach(function (hizmet) {

                // Flask API ile birebir uyumlu alanlar
                const id = hizmet.id;
                const ad = hizmet.hizmet;
                const fiyat = Number(hizmet.fiyat);

                const formatliFiyat =
                    fiyat.toLocaleString("tr-TR") + "₺";


                // Hizmet seçim alanı
                const option = document.createElement("option");

                option.value = id;
                option.textContent = `${ad} - ${formatliFiyat}`;

                hizmetSelect.appendChild(option);


                // Hizmet kartı
                const kart = document.createElement("div");

                kart.className = "kart";


                // Hizmet açıklama alanı
                const aciklama = document.createElement("div");

                aciklama.className = "aciklama";


                // Hizmet başlığı
                const baslik = document.createElement("h3");

                baslik.textContent = ad;


                // Hizmet açıklaması
                const paragraf = document.createElement("p");

                paragraf.textContent =
                    aciklamalar[ad] || "";


                // Fiyat kutusu
                const fiyatKutusu = document.createElement("div");

                fiyatKutusu.className = "fiyat";
                fiyatKutusu.textContent = formatliFiyat;


                // Elemanları birleştir
                aciklama.appendChild(baslik);
                aciklama.appendChild(paragraf);

                kart.appendChild(aciklama);
                kart.appendChild(fiyatKutusu);

                fiyatListesi.appendChild(kart);

            });

            console.log(
                "Hizmetler başarıyla getirildi:",
                hizmetler
            );

        } catch (error) {

            console.error("Hata:", error);

            uyari.textContent =
                "Hizmetler yüklenirken bir hata oluştu.";

        }

    }


    // Randevu API tamamlanana kadar gönderimi engelle
    randevuForm.addEventListener("submit", function (event) {

        event.preventDefault();

    });


    // Sayfa açıldığında hizmetleri getir
    hizmetleriGetir();

});
