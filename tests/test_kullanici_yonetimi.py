"""T-ADM · Sistem yöneticisi (ADMIN) ve hesap yönetimi.

Kural: sistem yöneticisi bütün ekranları görür, personel hesabı açar ve kapatır;
ama tartım, sınıflandırma, fiyat, avans ve ödeme onayı yapamaz (görevler ayrılığı).
Diğer roller hesap listesine bile erişemez."""
import pytest


def giris(api, kullanici, parola):
    return api.istek("POST", "/oturum", None, json={"kullaniciAdi": kullanici, "parola": parola})


def admin_tokeni(api):
    r = giris(api, "elif", "admin2026")
    assert r.status == 200 and r.json["kullanici"]["rol"] == "ADMIN"
    return r.json["token"]


def ekle(api, tok, **alan):
    g = {"kullaniciId": "ahmet", "ad": "Ahmet Kara", "rol": "KANTARCI", "parola": "kantar2027"}
    g.update(alan)
    return api.istek("POST", "/yonetim/kullanicilar", tok, json=g)


def test_ADM_admin_hesap_ekler_yeni_kisi_giris_yapar_ve_gunluge_yazilir(api):
    tok = admin_tokeni(api)
    r = ekle(api, tok)
    assert r.status == 201 and r.json == {"kullaniciId": "ahmet", "ad": "Ahmet Kara", "rol": "KANTARCI"}
    yeni = giris(api, "ahmet", "kantar2027")
    assert yeni.status == 200 and yeni.json["kullanici"]["rol"] == "KANTARCI"
    son = api.istek("GET", "/kayitlar", "YONETICI").json
    olaylar = [(k["olay"], k.get("kisi")) for k in son[:3]]
    assert ("Kullanıcı eklendi", "Elif Kaya") in olaylar
    assert "ahmet" in [k["kullaniciId"] for k in api.istek("GET", "/yonetim/kullanicilar", tok).json]


def test_ADM_parola_listede_gorunmez(api):
    tok = admin_tokeni(api)
    ekle(api, tok)
    for k in api.istek("GET", "/yonetim/kullanicilar", tok).json:
        assert set(k) == {"kullaniciId", "ad", "rol", "deneme"}


@pytest.mark.parametrize("rol", ["KANTARCI", "EKSPER", "MUHASEBE", "YONETICI", "URETICI:U-2026-000001"])
def test_ADM_diger_roller_hesap_yonetemez(api, rol):
    assert api.istek("GET", "/yonetim/kullanicilar", rol).hata == "YETKI_YOK"
    assert api.istek("POST", "/yonetim/kullanicilar", rol, json={}).hata == "YETKI_YOK"
    assert api.istek("DELETE", "/yonetim/kullanicilar/hasan", rol).hata == "YETKI_YOK"


@pytest.mark.parametrize("alan,kod", [
    ({"kullaniciId": "ab"}, "GECERSIZ_KULLANICI"),          # sınır: 2 karakter
    ({"kullaniciId": "1ahmet"}, "GECERSIZ_KULLANICI"),      # rakamla başlayamaz
    ({"kullaniciId": "a" * 21}, "GECERSIZ_KULLANICI"),      # sınır: 21 karakter
    ({"ad": "   "}, "GECERSIZ_AD"),
    ({"rol": "URETICI"}, "GECERSIZ_ROL"),                    # üretici hesabı açılmaz, TCKN ile girer
    ({"rol": "BANKA"}, "GECERSIZ_ROL"),
    ({"parola": "1234567"}, "ZAYIF_PAROLA"),                 # sınır: 7 karakter
])
def test_ADM_gecersiz_hesap_reddedilir(api, alan, kod):
    r = ekle(api, admin_tokeni(api), **alan)
    assert (r.status, r.hata) == (422, kod)


def test_ADM_sinir_degerler_kabul_edilir(api):
    tok = admin_tokeni(api)
    assert ekle(api, tok, kullaniciId="abc", parola="12345678").status == 201       # 3 karakter, 8 karakter parola
    assert ekle(api, tok, kullaniciId="a" * 20).status == 201                       # 20 karakter


def test_ADM_ayni_kullanici_adi_iki_kez_eklenemez(api):
    tok = admin_tokeni(api)
    assert ekle(api, tok).status == 201
    r = ekle(api, tok, ad="Başka Biri")
    assert (r.status, r.hata) == (409, "KULLANICI_VAR")
    assert (ekle(api, tok, kullaniciId="hasan").status, ekle(api, tok, kullaniciId="hasan").hata) == (409, "KULLANICI_VAR")


def test_ADM_silinen_hesabin_acik_oturumu_kapanir(api):
    tok = admin_tokeni(api)
    hasan = giris(api, "hasan", "kantar2026").json["token"]
    assert api.istek("GET", "/oturum", hasan).status == 200
    assert api.istek("DELETE", "/yonetim/kullanicilar/hasan", tok).status == 200
    assert api.istek("GET", "/oturum", hasan).hata == "OTURUM_GECERSIZ"
    assert giris(api, "hasan", "kantar2026").hata == "HATALI_GIRIS"
    assert api.istek("GET", "/kayitlar", "YONETICI").json[0]["olay"] == "Kullanıcı silindi"


def test_ADM_kendini_ve_son_admini_silemez(api):
    tok = admin_tokeni(api)
    r = api.istek("DELETE", "/yonetim/kullanicilar/elif", tok)
    assert (r.status, r.hata) == (409, "KENDINI_SILEMEZ")
    # İkinci bir admin açılıp ilki onunla silinebilir; sonra kalan tek admin kendini silemez
    assert ekle(api, tok, kullaniciId="ikinci", rol="ADMIN", parola="yonetici99").status == 201
    tok2 = giris(api, "ikinci", "yonetici99").json["token"]
    assert api.istek("DELETE", "/yonetim/kullanicilar/elif", tok2).status == 200
    assert api.istek("DELETE", "/yonetim/kullanicilar/ikinci", tok2).hata == "KENDINI_SILEMEZ"
    assert api.istek("DELETE", "/yonetim/kullanicilar/yok", tok2).status == 404


def test_ADM_son_admin_korunur(api):
    """Kendini silme kuralı olmasa bile son admin silinemez (iki katmanlı koruma)."""
    from fistik.baglastiricilar.kullanicilar import Kimlik
    k = Kimlik(gizli="x")
    assert k.sil("elif", silen="baskasi")["hata"][1] == "SON_ADMIN"


def test_ADM_admin_her_seyi_gorur_ama_is_islemi_yapamaz(api):
    """Görevler ayrılığı: hesap açan kişi para ya da tartım işlemi yapamaz."""
    uid = api.kur()
    tok = admin_tokeni(api)
    for yol in ["/ureticiler", "/teslimatlar", "/odemeler", "/kayitlar", "/stok", "/raporlar/gunluk-alim", "/arayuz/ozet"]:
        assert api.istek("GET", yol, tok).status == 200, yol
    api.saat("2026-09-15T10:00:00")
    assert api.tart(uid, "100.0", 0, rol=tok).hata == "YETKI_YOK"
    assert api.fiyat("A", "410", rol=tok).hata == "YETKI_YOK"
    assert api.istek("POST", "/avanslar", tok, json={"ureticiId": uid, "tutar": "10"}).hata == "YETKI_YOK"


def test_ADM_test_sifirlama_baslangic_hesaplarini_geri_getirir(api):
    tok = admin_tokeni(api)
    ekle(api, tok)
    api.sifirla()
    assert giris(api, "ahmet", "kantar2027").hata == "HATALI_GIRIS"
    assert giris(api, "elif", "admin2026").status == 200
