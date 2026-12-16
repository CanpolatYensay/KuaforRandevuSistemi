// CSRF güvenlik tokeni
const csrfToken = document
    .querySelector('meta[name="csrf-token"]')
    .getAttribute("content");

document.addEventListener("DOMContentLoaded", function () {

    const tarihInput = document.getElementById("tarih");
    const saatSelect = document.getElementById("saat");
    const hizmetSelect = document.getElementById("hizmet");
    const fiyatListesi = document.getElementById("fiyatListesi");
    const randevuForm = document.getElementById("randevuForm");
    const uyari = document.getElementById("uyari");

    const randevuButon = randevuForm.querySelector(
        'button[type="submit"]'
    );

    let hizmetlerHazir = false;
    let saatSorgusu = 0;
    let gonderiliyor = false;


    // Türkiye saat dilimine göre tarih ve saat bilgisi
    function zamanBilgisi() {

        const parcalar = new Intl.DateTimeFormat("en-GB", {
            timeZone: "Europe/Istanbul",
            year: "numeric",
            month: "2-digit",
            day: "2-digit",
            hour: "2-digit",
            minute: "2-digit",
            hourCycle: "h23"
        }).formatToParts(new Date());

        const zaman = Object.fromEntries(
            parcalar.map(p => [p.type, p.value])
        );

        return {
            tarih: `${zaman.year}-${zaman.month}-${zaman.day}`,
            saat: `${zaman.hour}:${zaman.minute}`
        };

    }


    // Başlangıç ayarları
    tarihInput.min = zamanBilgisi().tarih;

    randevuButon.disabled = true;
    saatSelect.disabled = true;


    // Randevu butonunun durumunu güncelle
    function butonDurumunuGuncelle() {

        randevuButon.disabled =
            !hizmetlerHazir ||
            saatSelect.disabled ||
            gonderiliyor;

    }


    // Mesaj gösterme fonksiyonu
    function mesajGoster(mesaj, basarili = false) {

        uyari.textContent = mesaj;

        uyari.style.color = basarili
            ? "#198754"
            : "#c0392b";

    }


    // Dolu saatleri veri tabanından getir
    async function doluSaatleriGetir(tarih) {

        const sorguId = ++saatSorgusu;

        saatSelect.disabled = true;
        saatSelect.value = "";

        butonDurumunuGuncelle();


        // Saat seçeneklerini sıfırla
        Array.from(saatSelect.options).forEach(function (option) {

            if (option.value) {

                option.disabled = false;
                option.textContent = option.value;

            }

        });


        if (!tarih) {
            return;
        }


        try {

            const response = await fetch(
                `/api/dolu-saatler?tarih=${encodeURIComponent(tarih)}`,
                { cache: "no-store" }
            );

            if (!response.ok) {
                throw new Error("Saatler getirilemedi.");
            }

            const veri = await response.json();


            // Eski sorguların sonuçlarını engelle
            if (
                sorguId !== saatSorgusu ||
                tarihInput.value !== tarih
            ) {
                return;
            }


            const doluSaatler = veri.doluSaatler;

            if (!Array.isArray(doluSaatler)) {
                throw new Error("Geçersiz saat bilgisi.");
            }


            const simdi = zamanBilgisi();

            let musaitSaatSayisi = 0;


            // Saat seçeneklerini kontrol et
            Array.from(saatSelect.options).forEach(function (option) {

                if (!option.value) {
                    return;
                }


                // Dolu saat kontrolü
                if (doluSaatler.includes(option.value)) {

                    option.disabled = true;

                    option.textContent =
                        option.value + " - Dolu";

                }


                // Geçmiş saat kontrolü
                else if (
                    tarih < simdi.tarih ||
                    (
                        tarih === simdi.tarih &&
                        option.value <= simdi.saat
                    )
                ) {

                    option.disabled = true;

                    option.textContent =
                        option.value + " - Geçti";

                }


                // Müsait saatler
                else {

                    musaitSaatSayisi++;

                }

            });


            saatSelect.disabled = musaitSaatSayisi === 0;


            if (musaitSaatSayisi === 0) {

                mesajGoster(
                    "Seçilen tarihte müsait randevu saati bulunmuyor."
                );

            }

            butonDurumunuGuncelle();


        } catch (error) {

            if (sorguId !== saatSorgusu) {
                return;
            }

            console.error("Saat sorgulama hatası:", error);

            saatSelect.disabled = true;

            mesajGoster(
                "Randevu saatleri yüklenemedi."
            );

            butonDurumunuGuncelle();

        }

    }


    // Randevu tarihi kontrolü
    tarihInput.addEventListener("change", async function () {

        mesajGoster("");

        saatSorgusu++;

        saatSelect.value = "";
        saatSelect.disabled = true;

        butonDurumunuGuncelle();

        tarihInput.min = zamanBilgisi().tarih;


        if (!tarihInput.value) {
            return;
        }


        const secilenTarih = new Date(
            tarihInput.value + "T00:00:00"
        );


        // Çarşamba günü kontrolü
        if (secilenTarih.getDay() === 3) {

            mesajGoster("Çarşamba günleri kapalıyız.");

            tarihInput.value = "";

            return;

        }


        // Geçmiş tarih kontrolü
        if (tarihInput.value < zamanBilgisi().tarih) {

            mesajGoster(
                "Geçmiş bir tarihe randevu alamazsınız."
            );

            tarihInput.value = "";

            return;

        }


        // Seçilen tarihin dolu saatlerini getir
        await doluSaatleriGetir(tarihInput.value);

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


            // Veri formatı kontrolü
            if (!Array.isArray(hizmetler)) {
                throw new Error("Geçersiz veri formatı.");
            }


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

                const id = hizmet.id;
                const ad = hizmet.hizmet;
                const fiyat = Number(hizmet.fiyat);

                const formatliFiyat =
                    fiyat.toLocaleString("tr-TR") + "₺";


                // Hizmet seçim alanı
                const option = document.createElement("option");

                option.value = id;

                option.textContent =
                    `${ad} - ${formatliFiyat}`;

                hizmetSelect.appendChild(option);


                // Hizmet kartı
                const kart = document.createElement("div");

                kart.className = "kart";


                // Açıklama alanı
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


            hizmetlerHazir = hizmetler.length > 0;

            butonDurumunuGuncelle();


            if (!hizmetlerHazir) {

                mesajGoster(
                    "Şu anda aktif hizmet bulunmuyor."
                );

            }


        } catch (error) {

            console.error("Hizmet hatası:", error);

            mesajGoster(
                "Hizmetler yüklenirken bir hata oluştu."
            );

            hizmetlerHazir = false;

            butonDurumunuGuncelle();

        }

    }


    // Randevu oluşturma işlemi
    randevuForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        mesajGoster("");


        if (
            !hizmetlerHazir ||
            gonderiliyor ||
            saatSelect.disabled
        ) {
            return;
        }


        // Form bilgilerini al
        const adSoyad = document
            .getElementById("adSoyad")
            .value.trim();

        const telefon = document
            .getElementById("telefon")
            .value.trim();

        const hizmetId = Number(hizmetSelect.value);

        const tarih = tarihInput.value;
        const saat = saatSelect.value;


        // Boş alan kontrolü
        if (
            !adSoyad ||
            !telefon ||
            !hizmetId ||
            !tarih ||
            !saat
        ) {

            mesajGoster(
                "Lütfen bütün alanları doldurunuz."
            );

            return;

        }


        // Seçilen saatin geçerliliğini kontrol et
        const secilenSaat =
            saatSelect.options[saatSelect.selectedIndex];

        if (!secilenSaat || secilenSaat.disabled) {

            mesajGoster(
                "Lütfen müsait bir randevu saati seçiniz."
            );

            return;

        }


        // API'ye gönderilecek randevu bilgileri
        const randevu = {

            adSoyad: adSoyad,
            telefon: telefon,
            hizmetId: hizmetId,
            tarih: tarih,
            saat: saat

        };


        // Tekrarlanan gönderimleri engelle
        gonderiliyor = true;

        butonDurumunuGuncelle();

        randevuButon.textContent =
            "Randevu oluşturuluyor...";


        try {

            const response = await fetch("/api/randevular", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },

                body: JSON.stringify(randevu)

            });


            const sonuc = await response.json();


            // Sunucudan gelen hata mesajı
            if (!response.ok) {

                mesajGoster(
                    sonuc.hata || "Randevu oluşturulamadı."
                );


                // Başka müşteri aynı saati aldıysa
                // dolu saatleri yeniden getir
                if (response.status === 409) {

                    await doluSaatleriGetir(tarihInput.value);

                }

                return;

            }


            // Başarılı randevu kaydı
            mesajGoster(
                sonuc.mesaj || "Randevunuz başarıyla oluşturuldu.",
                true
            );


            // Formu temizle
            randevuForm.reset();

            saatSorgusu++;

            saatSelect.disabled = true;

            tarihInput.min = zamanBilgisi().tarih;


        } catch (error) {

            console.error("Randevu hatası:", error);

            mesajGoster(
                "Sunucu ile iletişim kurulamadı. Lütfen tekrar deneyiniz."
            );


        } finally {

            gonderiliyor = false;

            randevuButon.textContent = "Randevu Al";

            butonDurumunuGuncelle();

        }

    });


    // Sayfa açıldığında hizmetleri getir
    hizmetleriGetir();

});
