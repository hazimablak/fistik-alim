/* Fıstık Alım Sistemi — iş kuralları çekirdeği.
   Spesifikasyon Paketi (Aşama 2) ile birebir: K-01…K-20, KT-1…KT-3, D-1…D-8, AC-01…AC-52.
   Birimler: ağırlık = 0,1 kg (tam sayı), oran = 0,01 % (çıtlak) / 0,1 % (nem),
   fiyat = kuruş/kg, para = kuruş, kesinti oranı = baz puan (1/10.000). */
(function (root) {
  'use strict';

  const ROLLER = ['KANTARCI', 'EKSPER', 'MUHASEBE', 'YONETICI', 'ADMIN', 'URETICI'];
  const YETKI = {
    uretici_kaydet: ['KANTARCI'],
    tartim: ['KANTARCI'],
    itiraz: ['KANTARCI'],
    siniflandir: ['EKSPER'],
    fiyat_gir: ['YONETICI'],
    param_guncelle: ['YONETICI'],
    avans_ver: ['YONETICI'],
    duzelt: ['YONETICI'],
    teslimat_iptal: ['YONETICI'],
    odeme_hazirla: ['MUHASEBE'],
    odeme_onay: ['YONETICI'],
    odeme_iptal: ['YONETICI'],
    stok_cikis: ['YONETICI'],
    rapor: ['YONETICI', 'MUHASEBE', 'ADMIN'],
    dokum: ['YONETICI', 'MUHASEBE', 'ADMIN', 'URETICI'],
    sezon_kapat: ['YONETICI'],
    kullanici_yonet: ['ADMIN']   // sistem yöneticisi: hesap açar/kapatır, para ve tartım işlemi yapmaz
  };

  const VARSAYILAN_PARAM = {
    DARA: 5,            // 0,5 kg / çuval
    KAPASITE: 300000,   // 30.000,0 kg
    A_ESIK: 8500,       // %85,00
    B_ESIK: 7500,       // %75,00
    NEM_ESIK: 70,       // %7,0
    NEM_RED: 150,       // %15,0
    AVANS_BP: 5000,     // %50
    STOPAJ_BP: 200,     // %2
    BORSA_BP: 20,       // %0,2
    BAGKUR_BP: 100      // %1
  };

  class Hata extends Error {
    constructor(status, kod, mesaj, ayrinti) {
      super(mesaj);
      this.status = status; this.kod = kod; this.ayrinti = ayrinti || null;
    }
  }
  const hata = (s, k, m, a) => { throw new Hata(s, k, m, a); };

  // a / b, yarım yukarı (a ≥ 0, b > 0)
  const yuvarla = (a, b) => Math.floor((2 * a + b) / (2 * b));

  // "1000,5" | "1000.5" → tam sayı (ölçek = 10^ondalik); geçersizse null
  function sayi(metin, ondalik) {
    if (metin === null || metin === undefined) return null;
    let t = String(metin).trim().replace(/\s/g, '');
    if (t.includes(',')) t = t.replace(/\./g, '').replace(',', '.');
    if (!/^-?\d+(\.\d+)?$/.test(t)) return null;
    const [tam, kes = ''] = t.replace('-', '').split('.');
    if (kes.length > ondalik) return null;
    const v = Number(tam) * 10 ** ondalik + Number((kes + '0'.repeat(ondalik)).slice(0, ondalik) || 0);
    return t.startsWith('-') ? -v : v;
  }

  const fmtSayi = (v, ondalik) => {
    const neg = v < 0; v = Math.abs(v);
    const b = 10 ** ondalik, tam = Math.floor(v / b), kes = v % b;
    const tamS = String(tam).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    return (neg ? '−' : '') + tamS + (ondalik ? ',' + String(kes).padStart(ondalik, '0') : '');
  };
  const tl = k => fmtSayi(k, 2);
  const kg = d => fmtSayi(d, 1);

  function yeniDurum() {
    return {
      surum: 1,
      sezon: { yil: 2026, kapali: false },
      ureticiler: [], teslimatlar: [], fiyatlar: [], avanslar: [],
      odemeler: [], duzeltmeler: [], cikislar: [],
      parametreler: [{ baslangic: '2000-01-01T00:00:00', deger: { ...VARSAYILAN_PARAM } }],
      sayac: { U: 0, T: 0, F: 0, A: 0, O: 0, D: 0, C: 0 },
      kayit: []
    };
  }

  const yetkiKontrol = (rol, islem) => {
    if (!YETKI[islem].includes(rol)) hata(403, 'YETKI_YOK', 'Bu rolün bu işleme yetkisi yok');
  };
  const sezonAcik = s => { if (s.sezon.kapali) hata(409, 'SEZON_KAPALI', 'Sezon kapalı; kayıt değiştirilemez'); };
  const yeniId = (s, harf) => {
    s.sayac[harf] += 1;
    return harf + '-' + s.sezon.yil + '-' + String(s.sayac[harf]).padStart(6, '0');
  };
  const iz = (s, an, rol, olay, ayrinti) => s.kayit.unshift({ an, rol, olay, ayrinti });

  const uretici = (s, id) => s.ureticiler.find(u => u.id === id) || hata(404, 'URETICI_YOK', 'Üretici bulunamadı');
  const teslimat = (s, id) => s.teslimatlar.find(t => t.id === id) || hata(404, 'TESLIMAT_YOK', 'Teslimat bulunamadı');
  const odeme = (s, id) => s.odemeler.find(o => o.id === id) || hata(404, 'ODEME_YOK', 'Ödeme bulunamadı');

  // ---- Sürümlü değerler (ADR-003) ----
  function paramlar(s, an) {
    let p = s.parametreler[0];
    for (const x of s.parametreler) if (x.baslangic <= an) p = x;
    return p.deger;
  }
  function gecerliFiyat(s, sinif, an) {
    let f = null;
    for (const x of s.fiyatlar) if (x.sinif === sinif && x.baslangic <= an && (!f || x.baslangic >= f.baslangic)) f = x;
    return f ? f.kurusKg : null;
  }

  // ---- Saf hesap: KT-1, KT-2, K-08, K-15 ----
  function sinifBul(citlak, p) { return citlak >= p.A_ESIK ? 'A' : citlak >= p.B_ESIK ? 'B' : 'C'; }
  function nemKesintisi(net, nem, p) { return nem <= p.NEM_ESIK ? 0 : yuvarla(net * (nem - p.NEM_ESIK), 1000); }
  function tutarHesapla(degerlenen, kurusKg, vergi, p) {
    const brut = yuvarla(degerlenen * kurusKg, 10);
    const mus = vergi === 'MUSTAHSIL';
    const stopaj = mus ? yuvarla(brut * p.STOPAJ_BP, 10000) : 0;
    const borsa = yuvarla(brut * p.BORSA_BP, 10000);
    const bagkur = mus ? yuvarla(brut * p.BAGKUR_BP, 10000) : 0;
    return { brut, stopaj, borsa, bagkur, hakedis: brut - stopaj - borsa - bagkur };
  }

  // ---- Stok ve bakiye (D-2, D-3, türetilmiş) ----
  const STOKTA = ['SINIFLANDIRILDI', 'ITIRAZDA', 'ODEME_BEKLIYOR', 'ODENDI'];
  function stok(s) {
    const r = { analizBekleyen: 0, A: 0, B: 0, C: 0 };
    for (const t of s.teslimatlar) {
      if (t.durum === 'TARTILDI') r.analizBekleyen += t.net;
      if (STOKTA.includes(t.durum) && t.sonuc) r[t.sonuc.sinif] += t.sonuc.degerlenen;
    }
    for (const c of s.cikislar) r[c.sinif] -= c.kg;
    return r;
  }
  const aktifOdeme = (s, uid) => s.odemeler.find(o => o.ureticiId === uid && (o.durum === 'HAZIRLANDI' || o.durum === 'ONAYLANDI'));
  function acikHakedis(s, uid) {
    return s.teslimatlar.filter(t => t.ureticiId === uid && (t.durum === 'SINIFLANDIRILDI' || t.durum === 'ODEME_BEKLIYOR'))
      .reduce((a, t) => a + t.sonuc.hakedis, 0);
  }
  const verilenAvans = (s, uid) => s.avanslar.filter(a => a.ureticiId === uid && a.durum === 'VERILDI');
  const acikDuzeltme = (s, uid) => s.duzeltmeler.filter(d => d.ureticiId === uid && !d.kapandi);
  function bakiye(s, uid) {
    return acikHakedis(s, uid) - verilenAvans(s, uid).reduce((a, x) => a + x.tutar, 0)
      + acikDuzeltme(s, uid).reduce((a, x) => a + x.tutar, 0);
  }
  function avansLimiti(s, uid, an) {
    // Süren ödemesi olan üreticiye avans verilmez (HKA-07, model denetimi)
    if (aktifOdeme(s, uid)) return 0;
    const p = paramlar(s, an);
    const sinifli = s.teslimatlar.filter(t => t.ureticiId === uid && t.durum === 'SINIFLANDIRILDI').reduce((a, t) => a + t.sonuc.hakedis, 0);
    const avans = verilenAvans(s, uid).reduce((a, x) => a + x.tutar, 0);
    // Açık borç (eksi düzeltmeler) limitten düşülür (HKA-01)
    const dz = s.duzeltmeler.filter(d => d.ureticiId === uid && !d.kapandi).reduce((a, x) => a + x.tutar, 0);
    return Math.max(0, Math.floor(sinifli * p.AVANS_BP / 10000) - avans + Math.min(0, dz));
  }

  // ---- İşlemler ----
  function ureticiKaydet(s, rol, an, g) {
    yetkiKontrol(rol, 'uretici_kaydet');
    const ad = (g.ad || '').trim(), soyad = (g.soyad || '').trim(), telefon = (g.telefon || '').trim();
    if (!ad || !soyad || !telefon) hata(400, 'GECERSIZ_ISTEK', 'Ad, soyad ve telefon zorunlu');
    const tckn = String(g.tckn || '').trim();
    if (!/^[1-9]\d{10}$/.test(tckn)) hata(422, 'GECERSIZ_TCKN', 'TCKN 11 haneli olmalı ve 0 ile başlamamalı');
    const iban = String(g.iban || '').replace(/\s/g, '').toUpperCase();
    if (!/^TR\d{24}$/.test(iban)) hata(422, 'GECERSIZ_IBAN', 'IBAN TR ile başlamalı ve ardından 24 rakam gelmeli');
    if (!['MUSTAHSIL', 'FATURALI'].includes(g.vergiDurumu)) hata(400, 'GECERSIZ_ISTEK', 'Vergi durumu MÜSTAHSİL ya da FATURALI olmalı');
    if (s.ureticiler.some(u => u.tckn === tckn)) hata(409, 'TCKN_KAYITLI', 'Bu TCKN ile kayıtlı bir üretici var');
    const u = { id: yeniId(s, 'U'), ad, soyad, tckn, telefon, iban, vergiDurumu: g.vergiDurumu, kayit: an };
    s.ureticiler.push(u);
    iz(s, an, rol, 'Üretici kaydı', u.ad + ' ' + u.soyad);
    return u;
  }
  function ureticiBul(s, tckn) {
    return s.ureticiler.find(u => u.tckn === String(tckn).trim()) || hata(404, 'URETICI_YOK', 'Bu TCKN ile kayıtlı üretici yok');
  }

  function fiyatGir(s, rol, an, g) {
    yetkiKontrol(rol, 'fiyat_gir');
    if (!['A', 'B', 'C'].includes(g.sinif)) hata(400, 'GECERSIZ_ISTEK', 'Sınıf A, B ya da C olmalı');
    const k = sayi(g.tlKg, 2);
    if (k === null || k <= 0) hata(422, 'GECERSIZ_FIYAT', 'Fiyat sıfırdan büyük ve en fazla 2 ondalıklı olmalı');
    const bas = g.baslangic || an;
    if (bas < an) hata(422, 'GECMIS_FIYAT', 'Geçmişe dönük fiyat girilemez; tartılmış teslimatların değerini değiştirirdi');
    const f = { id: yeniId(s, 'F'), sinif: g.sinif, kurusKg: k, baslangic: bas, giris: an };
    s.fiyatlar.push(f);
    iz(s, an, rol, 'Fiyat', g.sinif + ' = ' + tl(k) + ' TL/kg, ' + bas.replace('T', ' ') + ' itibarıyla');
    return f;
  }

  function paramGuncelle(s, rol, an, yeni) {
    yetkiKontrol(rol, 'param_guncelle');
    const d = { ...paramlar(s, an), ...yeni };
    for (const [k, v] of Object.entries(d)) if (!Number.isInteger(v) || v < 0) hata(422, 'GECERSIZ_PARAMETRE', k + ' geçersiz');
    if (d.B_ESIK > d.A_ESIK || d.NEM_ESIK > d.NEM_RED) hata(422, 'GECERSIZ_PARAMETRE', 'Eşikler sırasız');
    // Üst sınırlar Lean teoremlerinin varsayımlarıdır (HKA-09)
    if (d.A_ESIK > 10000 || d.NEM_RED > 1000) hata(422, 'GECERSIZ_PARAMETRE', "Oranlar %100'ü geçemez");
    if (d.AVANS_BP > 10000) hata(422, 'GECERSIZ_PARAMETRE', "Avans oranı %100'ü geçemez");
    if (d.STOPAJ_BP + d.BORSA_BP + d.BAGKUR_BP > 5000) hata(422, 'GECERSIZ_PARAMETRE', "Kesinti oranlarının toplamı %50'yi geçemez");
    if (d.KAPASITE <= 0) hata(422, 'GECERSIZ_PARAMETRE', 'Kantar kapasitesi sıfırdan büyük olmalı');
    s.parametreler.push({ baslangic: an, deger: d });
    iz(s, an, rol, 'Parametre', 'Yeni parametre sürümü');
  }

  function agirlikDogrula(brutKg, cuvalSayisi, p) {
    const brut = sayi(brutKg, 1);
    if (brut === null || brut <= 0 || brut > p.KAPASITE) hata(422, 'GECERSIZ_AGIRLIK', 'Brüt ağırlık 0,1 ile ' + kg(p.KAPASITE) + ' kg arasında ve en fazla 1 ondalıklı olmalı');
    const cuval = Number(cuvalSayisi);
    if (!Number.isInteger(cuval) || cuval < 0) hata(400, 'GECERSIZ_ISTEK', 'Çuval sayısı 0 ya da pozitif tam sayı olmalı');
    const dara = cuval * p.DARA;
    if (dara >= brut) hata(422, 'DARA_FAZLA', 'Dara (' + kg(dara) + ' kg) brüt ağırlıktan küçük olmalı');
    return { brut, cuval, dara, net: brut - dara };
  }

  function tartim(s, rol, an, g) {
    yetkiKontrol(rol, 'tartim');
    sezonAcik(s);
    const u = uretici(s, g.ureticiId);
    const p = paramlar(s, an);
    const a = agirlikDogrula(g.brutKg, g.cuvalSayisi, p);
    const id = yeniId(s, 'T');
    const t = {
      id, fisNo: id.replace('T-', 'F-'), ureticiId: u.id, tartimAni: an, ...a,
      getiren: (g.getirenKisi || '').trim(), durum: 'TARTILDI', itirazKullanildi: false,
      olcum: null, sonuc: null, odemeId: null, gecmis: [{ an, rol, olay: 'Tartıldı', ayrinti: 'Brüt ' + kg(a.brut) + ' kg, ' + a.cuval + ' çuval, net ' + kg(a.net) + ' kg' }]
    };
    s.teslimatlar.push(t);
    iz(s, an, rol, 'Tartım', t.fisNo + ' · ' + u.ad + ' ' + u.soyad + ' · net ' + kg(t.net) + ' kg');
    return t;
  }

  function degerle(s, t, citlak, nem) {
    const p = paramlar(s, t.tartimAni);
    if (nem > p.NEM_RED) return { red: true };
    const sinif = sinifBul(citlak, p);
    const fiyat = gecerliFiyat(s, sinif, t.tartimAni);
    if (fiyat === null) hata(422, 'FIYAT_TANIMSIZ', sinif + ' sınıfı için tartım anında (' + t.tartimAni.replace('T', ' ') + ') geçerli fiyat yok');
    const nk = nemKesintisi(t.net, nem, p);
    const degerlenen = t.net - nk;
    const u = s.ureticiler.find(x => x.id === t.ureticiId);
    return { red: false, sonuc: { sinif, nemKesintisi: nk, degerlenen, birimFiyat: fiyat, ...tutarHesapla(degerlenen, fiyat, u.vergiDurumu, p) } };
  }

  // Bir teslimatın stoktaki payı değişirken eski sınıf eksiye düşmesin (D-2)
  function stokKoru(s, t, yeniSonuc) {
    if (!t.sonuc || !STOKTA.includes(t.durum)) return;
    const st = stok(s);
    const kalan = st[t.sonuc.sinif] - t.sonuc.degerlenen + (yeniSonuc && yeniSonuc.sinif === t.sonuc.sinif ? yeniSonuc.degerlenen : 0);
    if (kalan < 0) hata(409, 'YETERSIZ_STOK', t.sonuc.sinif + ' stoğu bu değişikliği karşılamıyor; o sınıftan çıkış yapılmış');
  }

  function siniflandir(s, rol, an, id, g) {
    yetkiKontrol(rol, 'siniflandir');
    sezonAcik(s);
    const t = teslimat(s, id);
    if (t.durum !== 'TARTILDI' && t.durum !== 'ITIRAZDA') hata(409, 'GECERSIZ_DURUM', 'Teslimat ' + t.durum + ' durumunda sınıflandırılamaz');
    const citlak = sayi(g.citlakOrani, 2), nem = sayi(g.nemOrani, 1);
    if (citlak === null || nem === null || citlak < 0 || citlak > 10000 || nem < 0 || nem > 1000) hata(422, 'GECERSIZ_OLCUM', 'Çıtlak (en fazla 2 ondalık) ve nem (en fazla 1 ondalık) 0–100 arasında olmalı');
    const d = degerle(s, t, citlak, nem);
    stokKoru(s, t, d.red ? null : d.sonuc);
    const once = t.durum;
    t.olcum = { citlak, nem, an };
    if (d.red) { t.durum = 'REDDEDILDI'; t.sonuc = null; }
    else { t.durum = 'SINIFLANDIRILDI'; t.sonuc = d.sonuc; }
    const ay = d.red ? 'Nem %' + fmtSayi(nem, 1) + ' > %' + fmtSayi(paramlar(s, t.tartimAni).NEM_RED, 1) + ': reddedildi'
      : 'Sınıf ' + t.sonuc.sinif + ', değerlenen ' + kg(t.sonuc.degerlenen) + ' kg, hakediş ' + tl(t.sonuc.hakedis) + ' TL';
    t.gecmis.push({ an, rol, olay: once === 'ITIRAZDA' ? 'Yeniden sınıflandırıldı' : 'Sınıflandırıldı', ayrinti: ay });
    iz(s, an, rol, 'Sınıflandırma', t.fisNo + ' · ' + ay);
    return t;
  }

  function itiraz(s, rol, an, id) {
    yetkiKontrol(rol, 'itiraz');
    sezonAcik(s);
    const t = teslimat(s, id);
    if (t.durum !== 'SINIFLANDIRILDI') hata(409, 'GECERSIZ_DURUM', 'Yalnızca SINIFLANDIRILDI teslimata itiraz edilebilir');
    if (t.itirazKullanildi) hata(409, 'ITIRAZ_HAKKI_YOK', 'Bu teslimat için itiraz hakkı kullanıldı');
    t.durum = 'ITIRAZDA'; t.itirazKullanildi = true;
    t.gecmis.push({ an, rol, olay: 'İtiraz', ayrinti: 'Yeniden ölçüm bekleniyor' });
    iz(s, an, rol, 'İtiraz', t.fisNo);
    return t;
  }

  function duzelt(s, rol, an, id, g) {
    yetkiKontrol(rol, 'duzelt');
    if (!(g.gerekce || '').trim()) hata(422, 'GEREKCE_ZORUNLU', 'Düzeltme için gerekçe zorunlu');
    sezonAcik(s);
    const t = teslimat(s, id);
    if (!['TARTILDI', 'SINIFLANDIRILDI', 'ODENDI'].includes(t.durum)) hata(409, 'GECERSIZ_DURUM', t.durum + ' durumundaki teslimat düzeltilemez');
    const p = paramlar(s, t.tartimAni);
    const a = agirlikDogrula(g.brutKg ?? kg(t.brut).replace(/\./g, ''), g.cuvalSayisi ?? t.cuval, p);
    const eski = 'Brüt ' + kg(t.brut) + ' kg, ' + t.cuval + ' çuval';
    const yeni = 'Brüt ' + kg(a.brut) + ' kg, ' + a.cuval + ' çuval';
    if (t.durum === 'ODENDI') {
      // Fark süren ödemeye yansımaz; önce o ödeme iptal edilmeli ya da tamamlanmalı (HKA-08)
      if (aktifOdeme(s, t.ureticiId)) hata(409, 'ACIK_ODEME_VAR', 'Üreticinin süren bir ödemesi var; ödenmiş teslimat, o ödeme iptal edilince ya da tamamlanınca düzeltilebilir');
      const tmp = { ...t, ...a };
      const d = degerle(s, tmp, t.olcum.citlak, t.olcum.nem);
      const yeniHak = d.red ? 0 : d.sonuc.hakedis;
      const k = { id: yeniId(s, 'D'), ureticiId: t.ureticiId, teslimatId: t.id, tutar: yeniHak - t.sonuc.hakedis, aciklama: g.gerekce.trim() + ' (' + eski + ' → ' + yeni + ')', an, kapandi: false, odemeId: null };
      s.duzeltmeler.push(k);
      t.gecmis.push({ an, rol, olay: 'Düzeltme kaydı', ayrinti: k.aciklama + '; fark ' + tl(k.tutar) + ' TL' });
      iz(s, an, rol, 'Düzeltme kaydı', t.fisNo + ' · ' + tl(k.tutar) + ' TL');
      return { duzeltmeKaydi: k };
    }
    if (t.durum === 'SINIFLANDIRILDI') {
      const d = degerle(s, { ...t, ...a }, t.olcum.citlak, t.olcum.nem);
      if (d.red) hata(422, 'GECERSIZ_AGIRLIK', 'Düzeltme sonucu geçersiz');
      d.sonuc.birimFiyat = t.sonuc.birimFiyat;
      stokKoru(s, t, d.sonuc);
      Object.assign(t, a); t.sonuc = d.sonuc;
    } else Object.assign(t, a);
    t.gecmis.push({ an, rol, olay: 'Düzeltildi', ayrinti: g.gerekce.trim() + ': ' + eski + ' → ' + yeni });
    iz(s, an, rol, 'Düzeltme', t.fisNo + ' · ' + eski + ' → ' + yeni);
    return { teslimat: t };
  }

  function teslimatIptal(s, rol, an, id, g) {
    yetkiKontrol(rol, 'teslimat_iptal');
    if (!(g.gerekce || '').trim()) hata(422, 'GEREKCE_ZORUNLU', 'İptal için gerekçe zorunlu');
    sezonAcik(s);
    const t = teslimat(s, id);
    if (t.durum !== 'TARTILDI') hata(409, 'GECERSIZ_DURUM', 'Yalnızca TARTILDI teslimat iptal edilebilir');
    t.durum = 'IPTAL';
    t.gecmis.push({ an, rol, olay: 'İptal', ayrinti: g.gerekce.trim() });
    iz(s, an, rol, 'Teslimat iptal', t.fisNo);
    return t;
  }

  function avansVer(s, rol, an, g) {
    yetkiKontrol(rol, 'avans_ver');
    const u = uretici(s, g.ureticiId);
    const tutar = sayi(g.tutar, 2);
    if (tutar === null || tutar <= 0) hata(422, 'GECERSIZ_TUTAR', 'Tutar sıfırdan büyük ve en fazla 2 ondalıklı olmalı');
    if (aktifOdeme(s, u.id)) hata(409, 'ACIK_ODEME_VAR', 'Bu üreticinin süren bir ödemesi var; avans ödeme tamamlanınca ya da iptal edilince verilebilir');
    const limit = avansLimiti(s, u.id, an);
    if (tutar > limit) hata(422, 'AVANS_LIMIT_ASIMI', 'Avans limiti aşıldı', { izinVerilen: limit });
    const a = { id: yeniId(s, 'A'), ureticiId: u.id, tutar, an, durum: 'VERILDI', odemeId: null };
    s.avanslar.push(a);
    iz(s, an, rol, 'Avans', u.ad + ' ' + u.soyad + ' · ' + tl(tutar) + ' TL');
    return { avans: a, bakiye: bakiye(s, u.id) };
  }

  function odemeHazirla(s, rol, an, g) {
    yetkiKontrol(rol, 'odeme_hazirla');
    const u = uretici(s, g.ureticiId);
    if (aktifOdeme(s, u.id)) hata(409, 'ODEME_ZATEN_VAR', 'Bu üretici için hazırlanmış ya da onaylanmış bir ödeme var');
    const ts = s.teslimatlar.filter(t => t.ureticiId === u.id && t.durum === 'SINIFLANDIRILDI');
    if (!ts.length) hata(422, 'ODENECEK_YOK', 'Ödenecek sınıflandırılmış teslimat yok');
    const av = verilenAvans(s, u.id), dz = acikDuzeltme(s, u.id).filter(d => !d.odemeId);
    const hak = ts.reduce((a, t) => a + t.sonuc.hakedis, 0);
    const avT = av.reduce((a, x) => a + x.tutar, 0), dzT = dz.reduce((a, x) => a + x.tutar, 0);
    const o = {
      id: yeniId(s, 'O'), ureticiId: u.id, teslimatIdleri: ts.map(t => t.id), avansIdleri: av.map(a => a.id), duzeltmeIdleri: dz.map(d => d.id),
      hakedisToplami: hak, avansMahsup: avT, duzeltmeToplami: dzT, odenecek: hak - avT + dzT, durum: 'HAZIRLANDI', olusturma: an, gecmis: [{ an, rol, olay: 'Hazırlandı' }]
    };
    s.odemeler.push(o);
    for (const t of ts) { t.durum = 'ODEME_BEKLIYOR'; t.odemeId = o.id; t.gecmis.push({ an, rol, olay: 'Ödemeye alındı', ayrinti: o.id }); }
    for (const d of dz) d.odemeId = o.id;
    iz(s, an, rol, 'Ödeme hazırlandı', o.id + ' · ' + u.ad + ' ' + u.soyad + ' · ' + tl(o.odenecek) + ' TL');
    return o;
  }

  function teslimatlariGeriAl(s, o, an, rol, neden) {
    for (const id of o.teslimatIdleri) {
      const t = teslimat(s, id);
      t.durum = 'SINIFLANDIRILDI'; t.odemeId = null;
      t.gecmis.push({ an, rol, olay: neden, ayrinti: o.id });
    }
    for (const d of s.duzeltmeler) if (d.odemeId === o.id) d.odemeId = null;
  }

  function tamamla(s, o, an, rol) {
    o.durum = 'TAMAMLANDI'; o.gecmis.push({ an, rol, olay: o.odenecek > 0 ? 'Banka havaleyi gönderdi' : 'Havalesiz kapatıldı' });
    for (const id of o.teslimatIdleri) {
      const t = teslimat(s, id);
      t.durum = 'ODENDI'; t.gecmis.push({ an, rol, olay: 'Ödendi', ayrinti: o.id });
    }
    for (const a of s.avanslar) if (o.avansIdleri.includes(a.id)) { a.durum = 'MAHSUP_EDILDI'; a.odemeId = o.id; }
    for (const d of s.duzeltmeler) if (o.duzeltmeIdleri.includes(d.id)) d.kapandi = true;
    if (o.odenecek < 0) {
      s.duzeltmeler.push({ id: yeniId(s, 'D'), ureticiId: o.ureticiId, teslimatId: null, tutar: o.odenecek, aciklama: o.id + ' sonrası devreden borç', an, kapandi: false, odemeId: null });
    }
  }

  function odemeOnay(s, rol, an, id) {
    yetkiKontrol(rol, 'odeme_onay');
    const o = odeme(s, id);
    if (o.durum !== 'HAZIRLANDI') hata(409, 'GECERSIZ_DURUM', 'Yalnızca HAZIRLANDI ödeme onaylanabilir');
    if (o.odenecek <= 0) tamamla(s, o, an, rol);
    else { o.durum = 'ONAYLANDI'; o.gecmis.push({ an, rol, olay: 'Onaylandı; havale talimatı bankaya gitti' }); }
    iz(s, an, rol, 'Ödeme onayı', o.id + ' → ' + o.durum);
    return o;
  }

  function odemeIptal(s, rol, an, id) {
    yetkiKontrol(rol, 'odeme_iptal');
    const o = odeme(s, id);
    if (o.durum !== 'HAZIRLANDI') hata(409, 'GECERSIZ_DURUM', 'Yalnızca HAZIRLANDI ödeme iptal edilebilir');
    o.durum = 'IPTAL'; o.gecmis.push({ an, rol, olay: 'İptal edildi' });
    teslimatlariGeriAl(s, o, an, rol, 'Ödeme iptal edildi');
    iz(s, an, rol, 'Ödeme iptal', o.id);
    return o;
  }

  function bankaSonucu(s, an, id, basarili) {
    const o = odeme(s, id);
    if (o.durum !== 'ONAYLANDI') hata(409, 'GECERSIZ_DURUM', 'Banka sonucu yalnızca ONAYLANDI ödeme için işlenir');
    if (basarili) tamamla(s, o, an, 'BANKA');
    else { o.durum = 'BASARISIZ'; o.gecmis.push({ an, rol: 'BANKA', olay: 'Banka havaleyi gönderemedi' }); teslimatlariGeriAl(s, o, an, 'BANKA', 'Banka hatası; ödeme başarısız'); }
    iz(s, an, 'BANKA', 'Banka sonucu', o.id + ' → ' + o.durum);
    return o;
  }

  function stokCikis(s, rol, an, g) {
    yetkiKontrol(rol, 'stok_cikis');
    if (!['A', 'B', 'C'].includes(g.sinif) || !['SATIS', 'FIRE'].includes(g.neden)) hata(400, 'GECERSIZ_ISTEK', 'Sınıf ve neden zorunlu');
    const m = sayi(g.kg, 1);
    if (m === null || m <= 0) hata(422, 'GECERSIZ_AGIRLIK', 'Miktar sıfırdan büyük ve en fazla 1 ondalıklı olmalı');
    // K-22: alıcı ve fiyat birlikte, yalnızca satışta
    const alici = String(g.alici || '').trim().replace(/\s+/g, ' '), fiyatYok = g.satisTlKg === undefined || g.satisTlKg === null || g.satisTlKg === '';
    let fiyat = 0;
    if (alici || !fiyatYok) {
      if (g.neden !== 'SATIS' || !alici || fiyatYok) hata(400, 'GECERSIZ_ISTEK', 'Alıcı ve satış fiyatı birlikte ve yalnızca satışta girilir');
      if (alici.length > 80) hata(422, 'GECERSIZ_ALICI', 'Alıcı adı en fazla 80 karakter olmalı');
      fiyat = sayi(g.satisTlKg, 2);
      if (fiyat === null || fiyat <= 0) hata(422, 'GECERSIZ_FIYAT', 'Satış fiyatı sıfırdan büyük ve en fazla 2 ondalıklı olmalı');
    }
    if (m > stok(s)[g.sinif]) hata(422, 'YETERSIZ_STOK', g.sinif + ' stoğu yetersiz', { mevcut: stok(s)[g.sinif] });
    const c = { id: yeniId(s, 'C'), sinif: g.sinif, kg: m, neden: g.neden, an, alici, birimFiyat: fiyat, tutar: yuvarla(m * fiyat, 10) };
    s.cikislar.push(c);
    iz(s, an, rol, 'Stok çıkışı', g.sinif + ' · ' + kg(m) + ' kg · ' + (alici ? alici + ' · ' + tl(c.tutar) + ' TL' : g.neden));
    return stok(s);
  }

  function dokum(s, rol, oturumUreticiId, uid) {
    yetkiKontrol(rol, 'dokum');
    if (rol === 'URETICI' && oturumUreticiId !== uid) hata(403, 'YETKI_YOK', 'Üretici yalnızca kendi dökümünü görebilir');
    const u = uretici(s, uid);
    return {
      uretici: u,
      teslimatlar: s.teslimatlar.filter(t => t.ureticiId === uid).slice().reverse(),
      avanslar: s.avanslar.filter(a => a.ureticiId === uid).slice().reverse(),
      odemeler: s.odemeler.filter(o => o.ureticiId === uid).slice().reverse(),
      duzeltmeler: s.duzeltmeler.filter(d => d.ureticiId === uid).slice().reverse(),
      acikHakedis: acikHakedis(s, uid), bakiye: bakiye(s, uid)
    };
  }

  function sonrakiIsGunu(tarih) {
    const d = new Date(tarih + 'T12:00:00');
    do d.setDate(d.getDate() + 1); while (d.getDay() === 0 || d.getDay() === 6);
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }

  function raporGunluk(s, rol, tarih) {
    yetkiKontrol(rol, 'rapor');
    const gun = s.teslimatlar.filter(t => t.tartimAni.slice(0, 10) === tarih);
    const sinif = { A: { adet: 0, kg: 0, brut: 0, hakedis: 0 }, B: { adet: 0, kg: 0, brut: 0, hakedis: 0 }, C: { adet: 0, kg: 0, brut: 0, hakedis: 0 } };
    for (const t of gun) if (t.sonuc && STOKTA.includes(t.durum)) {
      const r = sinif[t.sonuc.sinif]; r.adet++; r.kg += t.sonuc.degerlenen; r.brut += t.sonuc.brut; r.hakedis += t.sonuc.hakedis;
    }
    return {
      tarih, sinif, teslimatSayisi: gun.length,
      bekleyen: gun.filter(t => t.durum === 'TARTILDI' || t.durum === 'ITIRAZDA').length,
      reddedilen: gun.filter(t => t.durum === 'REDDEDILDI').length,
      iptal: gun.filter(t => t.durum === 'IPTAL').length
    };
  }

  function raporBorsa(s, rol, tarih) {
    yetkiKontrol(rol, 'rapor');
    return s.teslimatlar.filter(t => t.tartimAni.slice(0, 10) === tarih && t.sonuc && STOKTA.includes(t.durum))
      .map(t => ({ fisNo: t.fisNo, uretici: s.ureticiler.find(u => u.id === t.ureticiId), sinif: t.sonuc.sinif, kg: t.sonuc.degerlenen, brut: t.sonuc.brut, borsa: t.sonuc.borsa, sonGun: sonrakiIsGunu(tarih) }));
  }

  function sezonKapat(s, rol, an) {
    yetkiKontrol(rol, 'sezon_kapat');
    s.sezon.kapali = true;
    iz(s, an, rol, 'Sezon', s.sezon.yil + ' sezonu kapatıldı');
  }
  function sezonAc(s, rol, an) {
    yetkiKontrol(rol, 'sezon_kapat');
    s.sezon.kapali = false;
    iz(s, an, rol, 'Sezon', s.sezon.yil + ' sezonu yeniden açıldı (demo)');
  }

  const api = {
    ROLLER, YETKI, VARSAYILAN_PARAM, Hata, yuvarla, sayi, fmtSayi, tl, kg, yeniDurum, paramlar, gecerliFiyat,
    sinifBul, nemKesintisi, tutarHesapla, stok, acikHakedis, bakiye, avansLimiti, aktifOdeme,
    ureticiKaydet, ureticiBul, fiyatGir, paramGuncelle, tartim, siniflandir, itiraz, duzelt, teslimatIptal,
    avansVer, odemeHazirla, odemeOnay, odemeIptal, bankaSonucu, stokCikis, dokum, raporGunluk, raporBorsa,
    sonrakiIsGunu, sezonKapat, sezonAc
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Cekirdek = api;
})(typeof window !== 'undefined' ? window : globalThis);
