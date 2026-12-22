// Kabul kriterleri (AC) ve sınır örnekleri — Spesifikasyon Paketi (Aşama 2)
const C = require('./cekirdek.js');
let ok = 0, fail = 0;
const t = (ad, f) => { try { f(); ok++; } catch (e) { fail++; console.log('FAIL', ad, '→', e.kod || '', e.message); } };
const esit = (a, b, m) => { if (a !== b) throw new Error((m || '') + ' beklenen ' + JSON.stringify(b) + ', gelen ' + JSON.stringify(a)); };
const hataBekle = (f, status, kod) => {
  try { f(); } catch (e) { if (e.kod === kod && e.status === status) return e; throw new Error('beklenen ' + status + ' ' + kod + ', gelen ' + e.status + ' ' + e.kod + ' ' + e.message); }
  throw new Error('hata bekleniyordu: ' + kod);
};

function kur(vergi = 'MUSTAHSIL') {
  const s = C.yeniDurum();
  const an0 = '2026-09-15T07:00:00';
  const ali = C.ureticiKaydet(s, 'KANTARCI', an0, { ad: 'Ali', soyad: 'Yılmaz', tckn: '12345678901', telefon: '0555 000 00 01', iban: 'TR' + '1'.repeat(24), vergiDurumu: vergi });
  for (const [k, f] of [['A', '400,00'], ['B', '350,00'], ['C', '280,00']]) C.fiyatGir(s, 'YONETICI', an0, { sinif: k, tlKg: f, baslangic: '2026-09-15T08:00:00' });
  return { s, ali };
}
const AN = '2026-09-15T10:00:00';

// ---- Tartım ----
t('AC-01', () => {
  const { s, ali } = kur();
  const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '1000,0', cuvalSayisi: 20 });
  esit(x.durum, 'TARTILDI'); esit(x.dara, 100); esit(x.net, 9900); esit(C.stok(s).analizBekleyen, 9900);
});
t('AC-02', () => { const { s, ali } = kur(); hataBekle(() => C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '0,0', cuvalSayisi: 0 }), 422, 'GECERSIZ_AGIRLIK'); esit(s.teslimatlar.length, 0); });
t('AC-03', () => { const { s, ali } = kur(); hataBekle(() => C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '30000,1', cuvalSayisi: 0 }), 422, 'GECERSIZ_AGIRLIK'); });
t('AC-04', () => { const { s, ali } = kur(); hataBekle(() => C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '1000,05', cuvalSayisi: 0 }), 422, 'GECERSIZ_AGIRLIK'); });
t('AC-05', () => { const { s, ali } = kur(); hataBekle(() => C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '10,0', cuvalSayisi: 20 }), 422, 'DARA_FAZLA'); });
t('AC-06', () => { const { s } = kur(); hataBekle(() => C.ureticiBul(s, '11111111110'), 404, 'URETICI_YOK'); });
t('AC-07', () => { const { s, ali } = kur(); C.sezonKapat(s, 'YONETICI', AN); hataBekle(() => C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '100', cuvalSayisi: 0 }), 409, 'SEZON_KAPALI'); });
t('AC-08', () => {
  const { s, ali } = kur();
  const a = C.tartim(s, 'KANTARCI', '2026-09-15T09:00:00', { ureticiId: ali.id, brutKg: '1000,0', cuvalSayisi: 20 });
  C.fiyatGir(s, 'YONETICI', '2026-09-15T09:30:00', { sinif: 'A', tlKg: '420,00', baslangic: '2026-09-15T12:00:00' });
  const b = C.tartim(s, 'KANTARCI', '2026-09-15T14:00:00', { ureticiId: ali.id, brutKg: '500,0', cuvalSayisi: 10 });
  C.siniflandir(s, 'EKSPER', '2026-09-15T15:00:00', a.id, { citlakOrani: '88', nemOrani: '7,0' });
  C.siniflandir(s, 'EKSPER', '2026-09-15T15:00:00', b.id, { citlakOrani: '88', nemOrani: '7,0' });
  esit(s.teslimatlar.length, 2); esit(a.fisNo !== b.fisNo, true);
  esit(a.sonuc.birimFiyat, 40000); esit(b.sonuc.birimFiyat, 42000); esit(b.net, 4950);
});

// ---- Sınıflandırma ----
function ac10(vergi) {
  const { s, ali } = kur(vergi);
  const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '1000,0', cuvalSayisi: 20 });
  C.siniflandir(s, 'EKSPER', '2026-09-15T11:00:00', x.id, { citlakOrani: '88,00', nemOrani: '9,0' });
  return { s, ali, x };
}
t('AC-10', () => {
  const { s, x } = ac10();
  const r = x.sonuc;
  esit(r.sinif, 'A'); esit(r.nemKesintisi, 198); esit(r.degerlenen, 9702); esit(r.birimFiyat, 40000);
  esit(r.brut, 38808000); esit(r.stopaj, 776160); esit(r.borsa, 77616); esit(r.bagkur, 388080); esit(r.hakedis, 37566144);
  esit(x.durum, 'SINIFLANDIRILDI'); esit(C.stok(s).A, 9702); esit(C.stok(s).analizBekleyen, 0);
});
t('AC-11', () => { const { x } = ac10('FATURALI'); esit(x.sonuc.stopaj, 0); esit(x.sonuc.bagkur, 0); esit(x.sonuc.borsa, 77616); esit(x.sonuc.hakedis, 38730384); });
t('AC-12', () => {
  const { s, ali } = kur();
  const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '1000,0', cuvalSayisi: 20 });
  C.siniflandir(s, 'EKSPER', AN, x.id, { citlakOrani: '88', nemOrani: '15,1' });
  esit(x.durum, 'REDDEDILDI'); esit(x.sonuc, null); const st = C.stok(s); esit(st.A + st.B + st.C, 0); esit(st.analizBekleyen, 0);
});
t('AC-13', () => {
  const s = C.yeniDurum();
  const u = C.ureticiKaydet(s, 'KANTARCI', AN, { ad: 'A', soyad: 'B', tckn: '12345678901', telefon: '1', iban: 'TR' + '2'.repeat(24), vergiDurumu: 'MUSTAHSIL' });
  C.fiyatGir(s, 'YONETICI', '2026-09-15T07:00:00', { sinif: 'A', tlKg: '400', baslangic: '2026-09-15T08:00:00' });
  const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: u.id, brutKg: '100', cuvalSayisi: 0 });
  hataBekle(() => C.siniflandir(s, 'EKSPER', AN, x.id, { citlakOrani: '80,00', nemOrani: '7' }), 422, 'FIYAT_TANIMSIZ');
  esit(x.durum, 'TARTILDI');
});
t('AC-14', () => { const { s, ali } = kur(); const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '100', cuvalSayisi: 0 }); hataBekle(() => C.siniflandir(s, 'EKSPER', AN, x.id, { citlakOrani: '100,01', nemOrani: '7' }), 422, 'GECERSIZ_OLCUM'); });
t('AC-15', () => { const { s, x } = ac10(); const h = x.sonuc.hakedis; hataBekle(() => C.siniflandir(s, 'EKSPER', AN, x.id, { citlakOrani: '70', nemOrani: '7' }), 409, 'GECERSIZ_DURUM'); esit(x.sonuc.hakedis, h); });
function fiyatAni(tartimAni) {
  const { s, ali } = kur();
  C.fiyatGir(s, 'YONETICI', '2026-09-15T09:00:00', { sinif: 'A', tlKg: '410,00', baslangic: '2026-09-15T10:00:00' });
  const x = C.tartim(s, 'KANTARCI', tartimAni, { ureticiId: ali.id, brutKg: '100', cuvalSayisi: 0 });
  C.siniflandir(s, 'EKSPER', '2026-09-15T11:00:00', x.id, { citlakOrani: '88', nemOrani: '7' });
  return x.sonuc.birimFiyat;
}
t('AC-16', () => esit(fiyatAni('2026-09-15T10:00:00'), 41000));
t('AC-17', () => esit(fiyatAni('2026-09-15T09:59:59'), 40000));
t('AC-18', () => {
  const { s, ali } = kur();
  const x = C.tartim(s, 'KANTARCI', '2026-09-14T10:00:00'.replace('14', '15'), { ureticiId: ali.id, brutKg: '100', cuvalSayisi: 0 });
  C.fiyatGir(s, 'YONETICI', '2026-09-16T08:00:00', { sinif: 'A', tlKg: '380,00', baslangic: '2026-09-17T08:00:00' });
  C.siniflandir(s, 'EKSPER', '2026-09-17T10:00:00', x.id, { citlakOrani: '88', nemOrani: '7' });
  esit(x.sonuc.birimFiyat, 40000);
});

// ---- Avans ----
t('AC-20', () => { const { s, ali } = ac10(); const r = C.avansVer(s, 'YONETICI', AN, { ureticiId: ali.id, tutar: '187830,72' }); esit(r.bakiye, 18783072); });
t('AC-21', () => { const { s, ali } = ac10(); const e = hataBekle(() => C.avansVer(s, 'YONETICI', AN, { ureticiId: ali.id, tutar: '187830,73' }), 422, 'AVANS_LIMIT_ASIMI'); esit(e.ayrinti.izinVerilen, 18783072); });
t('AC-22', () => { const { s, ali } = ac10(); C.avansVer(s, 'YONETICI', AN, { ureticiId: ali.id, tutar: '100000,00' }); const e = hataBekle(() => C.avansVer(s, 'YONETICI', AN, { ureticiId: ali.id, tutar: '87830,73' }), 422, 'AVANS_LIMIT_ASIMI'); esit(e.ayrinti.izinVerilen, 8783072); });
t('AC-23', () => { const { s, ali } = kur(); const e = hataBekle(() => C.avansVer(s, 'YONETICI', AN, { ureticiId: ali.id, tutar: '1,00' }), 422, 'AVANS_LIMIT_ASIMI'); esit(e.ayrinti.izinVerilen, 0); });
t('AC-24', () => { const { s, ali } = ac10(); hataBekle(() => C.avansVer(s, 'YONETICI', AN, { ureticiId: ali.id, tutar: '0,00' }), 422, 'GECERSIZ_TUTAR'); });

// ---- Ödeme ----
function ac30() { const r = ac10(); C.avansVer(r.s, 'YONETICI', AN, { ureticiId: r.ali.id, tutar: '100000' }); const o = C.odemeHazirla(r.s, 'MUHASEBE', AN, { ureticiId: r.ali.id }); return { ...r, o }; }
t('AC-30', () => { const { o, x } = ac30(); esit(o.durum, 'HAZIRLANDI'); esit(o.odenecek, 27566144); esit(x.durum, 'ODEME_BEKLIYOR'); });
t('AC-31', () => { const { s, ali, o, x } = ac30(); C.odemeOnay(s, 'YONETICI', AN, o.id); C.bankaSonucu(s, AN, o.id, true); esit(o.durum, 'TAMAMLANDI'); esit(x.durum, 'ODENDI'); esit(s.avanslar[0].durum, 'MAHSUP_EDILDI'); esit(C.bakiye(s, ali.id), 0); });
t('AC-32', () => { const { s, ali, o, x } = ac30(); C.odemeOnay(s, 'YONETICI', AN, o.id); C.bankaSonucu(s, AN, o.id, false); esit(o.durum, 'BASARISIZ'); esit(x.durum, 'SINIFLANDIRILDI'); esit(s.avanslar[0].durum, 'VERILDI'); esit(C.bakiye(s, ali.id), 27566144); });
t('AC-33', () => { const { s, ali } = ac30(); hataBekle(() => C.odemeHazirla(s, 'MUHASEBE', AN, { ureticiId: ali.id }), 409, 'ODEME_ZATEN_VAR'); });
t('AC-34', () => { const { s, ali } = kur(); hataBekle(() => C.odemeHazirla(s, 'MUHASEBE', AN, { ureticiId: ali.id }), 422, 'ODENECEK_YOK'); });
t('AC-35', () => { const { s, o, x } = ac30(); C.odemeIptal(s, 'YONETICI', AN, o.id); esit(o.durum, 'IPTAL'); esit(x.durum, 'SINIFLANDIRILDI'); });
t('AC-36', () => {
  const { s, ali } = ac10();
  // hakedişi 100.000,00 olan ikinci teslimat: FATURALI değil; doğrudan sonuç atayarak değil, hesapla üret
  const y = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '100', cuvalSayisi: 0 });
  C.siniflandir(s, 'EKSPER', AN, y.id, { citlakOrani: '88', nemOrani: '7' });
  const toplam = 37566144 + y.sonuc.hakedis;
  const o = C.odemeHazirla(s, 'MUHASEBE', AN, { ureticiId: ali.id });
  esit(o.odenecek, toplam); esit(o.teslimatIdleri.length, 2);
});

// ---- İtiraz, düzeltme, stok, yetki ----
t('AC-40', () => { const { s, ali, x } = ac10(); C.itiraz(s, 'KANTARCI', AN, x.id); esit(x.durum, 'ITIRAZDA'); hataBekle(() => C.odemeHazirla(s, 'MUHASEBE', AN, { ureticiId: ali.id }), 422, 'ODENECEK_YOK'); });
t('AC-41', () => {
  const { s, x } = ac10(); C.itiraz(s, 'KANTARCI', AN, x.id);
  C.siniflandir(s, 'EKSPER', AN, x.id, { citlakOrani: '80,00', nemOrani: '9,0' });
  esit(x.sonuc.sinif, 'B'); esit(x.sonuc.birimFiyat, 35000); esit(x.sonuc.brut, 33957000); esit(C.stok(s).A, 0); esit(C.stok(s).B, 9702); esit(x.durum, 'SINIFLANDIRILDI');
});
t('AC-42', () => { const { s, x } = ac10(); C.itiraz(s, 'KANTARCI', AN, x.id); C.siniflandir(s, 'EKSPER', AN, x.id, { citlakOrani: '80', nemOrani: '9' }); hataBekle(() => C.itiraz(s, 'KANTARCI', AN, x.id), 409, 'ITIRAZ_HAKKI_YOK'); });
t('AC-43', () => { const { s, ali } = kur(); const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '1000,0', cuvalSayisi: 20 }); C.duzelt(s, 'YONETICI', AN, x.id, { brutKg: '1010,0', gerekce: 'kantar okuma hatası' }); esit(x.net, 10000); esit(x.gecmis.some(g => g.ayrinti.includes('1.000,0')), true); });
t('AC-44', () => { const { s, ali } = kur(); const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '1000,0', cuvalSayisi: 20 }); hataBekle(() => C.duzelt(s, 'YONETICI', AN, x.id, { brutKg: '1010,0', gerekce: '' }), 422, 'GEREKCE_ZORUNLU'); });
t('AC-45', () => { const { s, ali } = kur(); const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '1000,0', cuvalSayisi: 20 }); hataBekle(() => C.duzelt(s, 'KANTARCI', AN, x.id, { brutKg: '1010,0', gerekce: 'x' }), 403, 'YETKI_YOK'); });
t('AC-46', () => {
  const { s, ali, o, x } = ac30(); C.odemeOnay(s, 'YONETICI', AN, o.id); C.bankaSonucu(s, AN, o.id, true);
  const eski = x.sonuc.hakedis;
  const r = C.duzelt(s, 'YONETICI', AN, x.id, { brutKg: '990,0', gerekce: 'kantar kalibrasyon hatası' });
  esit(x.brut, 10000); esit(x.durum, 'ODENDI'); esit(r.duzeltmeKaydi.tutar < 0, true); esit(C.bakiye(s, ali.id), r.duzeltmeKaydi.tutar); esit(x.sonuc.hakedis, eski);
});
t('AC-47', () => { const { s } = ac10(); C.stokCikis(s, 'YONETICI', AN, { sinif: 'A', kg: '970,2', neden: 'SATIS' }); esit(C.stok(s).A, 0); });
t('AC-59', () => { const { s } = ac10(); C.stokCikis(s, 'YONETICI', AN, { sinif: 'A', kg: '100,5', neden: 'SATIS', alici: 'Toptancı Kemal Aydın', satisTlKg: '525,25' }); esit(s.cikislar[0].tutar, 5278763); });
t('AC-60', () => { const { s } = ac10(); hataBekle(() => C.stokCikis(s, 'YONETICI', AN, { sinif: 'A', kg: '1', neden: 'FIRE', alici: 'X', satisTlKg: '1' }), 400, 'GECERSIZ_ISTEK'); });
t('AC-48', () => { const { s } = ac10(); hataBekle(() => C.stokCikis(s, 'YONETICI', AN, { sinif: 'A', kg: '970,3', neden: 'SATIS' }), 422, 'YETERSIZ_STOK'); esit(C.stok(s).A, 9702); });
t('AC-49', () => { const { s, ali } = kur(); const v = C.ureticiKaydet(s, 'KANTARCI', AN, { ad: 'Veli', soyad: 'K', tckn: '22345678901', telefon: '1', iban: 'TR' + '3'.repeat(24), vergiDurumu: 'MUSTAHSIL' }); hataBekle(() => C.dokum(s, 'URETICI', ali.id, v.id), 403, 'YETKI_YOK'); C.dokum(s, 'URETICI', ali.id, ali.id); });
t('AC-50', () => { const { s } = kur(); hataBekle(() => C.fiyatGir(s, 'KANTARCI', AN, { sinif: 'A', tlKg: '400', baslangic: AN }), 403, 'YETKI_YOK'); });
t('AC-51', () => { const { s } = kur(); hataBekle(() => C.fiyatGir(s, 'YONETICI', AN, { sinif: 'A', tlKg: '400', baslangic: '2026-09-15T09:00:00' }), 422, 'GECMIS_FIYAT'); });
t('AC-52', () => { const { s } = kur(); hataBekle(() => C.fiyatGir(s, 'YONETICI', AN, { sinif: 'A', tlKg: '0,00', baslangic: AN }), 422, 'GECERSIZ_FIYAT'); });

// ---- Sınır örnekleri ----
const p = C.VARSAYILAN_PARAM;
for (const [c, beklenen] of [[7499, 'C'], [7500, 'B'], [8499, 'B'], [8500, 'A']]) t('SB sınıf ' + c, () => esit(C.sinifBul(c, p), beklenen));
for (const [nem, beklenen] of [[70, 0], [71, 10], [150, 792]]) t('SB nem ' + nem, () => esit(C.nemKesintisi(9900, nem, p), beklenen));
t('SB nem 15,1 red', () => { const { s, ali } = kur(); const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '1000', cuvalSayisi: 20 }); C.siniflandir(s, 'EKSPER', AN, x.id, { citlakOrani: '88', nemOrani: '15,1' }); esit(x.durum, 'REDDEDILDI'); });
t('SB nem 15,0 kabul', () => { const { s, ali } = kur(); const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '1000', cuvalSayisi: 20 }); C.siniflandir(s, 'EKSPER', AN, x.id, { citlakOrani: '88', nemOrani: '15,0' }); esit(x.sonuc.nemKesintisi, 792); });
for (const [b, gecerli] of [['0,0', false], ['0,1', true], ['30000,0', true], ['30000,1', false]]) t('SB brüt ' + b, () => {
  const { s, ali } = kur(); const f = () => C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: b, cuvalSayisi: 0 });
  if (gecerli) f(); else hataBekle(f, 422, 'GECERSIZ_AGIRLIK');
});

// ---- Yuvarlama (T-YUV-1) ----
t('T-YUV-1', () => {
  const { s, ali } = kur();
  C.fiyatGir(s, 'YONETICI', '2026-09-15T09:00:00', { sinif: 'A', tlKg: '333,33', baslangic: '2026-09-15T09:30:00' });
  const x = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '0,1', cuvalSayisi: 0 });
  C.siniflandir(s, 'EKSPER', AN, x.id, { citlakOrani: '88', nemOrani: '7' });
  const r = x.sonuc; esit(r.brut, 3333); esit(r.stopaj, 67); esit(r.borsa, 7); esit(r.bagkur, 33); esit(r.hakedis, 3226);
});

// ---- Ek: havalesiz kapanış ve devreden borç ----
t('Ödenecek ≤ 0', () => {
  const { s, ali, o, x } = ac30(); C.odemeOnay(s, 'YONETICI', AN, o.id); C.bankaSonucu(s, AN, o.id, true);
  C.duzelt(s, 'YONETICI', AN, x.id, { brutKg: '100,0', gerekce: 'yanlış girildi' });
  const y = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '10', cuvalSayisi: 0 });
  C.siniflandir(s, 'EKSPER', AN, y.id, { citlakOrani: '88', nemOrani: '7' });
  const o2 = C.odemeHazirla(s, 'MUHASEBE', AN, { ureticiId: ali.id });
  esit(o2.odenecek < 0, true);
  C.odemeOnay(s, 'YONETICI', AN, o2.id); esit(o2.durum, 'TAMAMLANDI'); esit(y.durum, 'ODENDI');
  esit(C.bakiye(s, ali.id), o2.odenecek);
});

t('HKA-01 borçlu üreticiye avans yok', () => {
  const { s, ali, x } = ac10(); const o = C.odemeHazirla(s, 'MUHASEBE', AN, { ureticiId: ali.id }); C.odemeOnay(s, 'YONETICI', AN, o.id); C.bankaSonucu(s, AN, o.id, true);
  const k = C.duzelt(s, 'YONETICI', AN, x.id, { brutKg: '500,0', gerekce: 'yanlış tartım' }).duzeltmeKaydi; esit(k.tutar, -18972800);
  const y = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '100,0', cuvalSayisi: 0 }); C.siniflandir(s, 'EKSPER', AN, y.id, { citlakOrani: '88', nemOrani: '7' });
  const e = hataBekle(() => C.avansVer(s, 'YONETICI', AN, { ureticiId: ali.id, tutar: '19360,00' }), 422, 'AVANS_LIMIT_ASIMI'); esit(e.ayrinti.izinVerilen, 0);
});
t('HKA-07 süren ödemede avans yok', () => {
  const { s, ali } = ac10(); C.odemeHazirla(s, 'MUHASEBE', AN, { ureticiId: ali.id });
  const y = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '500,0', cuvalSayisi: 0 }); C.siniflandir(s, 'EKSPER', AN, y.id, { citlakOrani: '88', nemOrani: '7' });
  hataBekle(() => C.avansVer(s, 'YONETICI', AN, { ureticiId: ali.id, tutar: '1000,00' }), 409, 'ACIK_ODEME_VAR'); esit(C.avansLimiti(s, ali.id, AN), 0);
});
t('HKA-08 süren ödemede ödenmiş teslimat düzeltilmez', () => {
  const { s, ali, x } = ac10(); const o = C.odemeHazirla(s, 'MUHASEBE', AN, { ureticiId: ali.id }); C.odemeOnay(s, 'YONETICI', AN, o.id); C.bankaSonucu(s, AN, o.id, true);
  const y = C.tartim(s, 'KANTARCI', AN, { ureticiId: ali.id, brutKg: '500,0', cuvalSayisi: 0 }); C.siniflandir(s, 'EKSPER', AN, y.id, { citlakOrani: '88', nemOrani: '7' });
  const o2 = C.odemeHazirla(s, 'MUHASEBE', AN, { ureticiId: ali.id });
  hataBekle(() => C.duzelt(s, 'YONETICI', AN, x.id, { brutKg: '100,0', gerekce: 'kantar' }), 409, 'ACIK_ODEME_VAR');
  C.odemeIptal(s, 'YONETICI', AN, o2.id); esit(!!C.duzelt(s, 'YONETICI', AN, x.id, { brutKg: '100,0', gerekce: 'kantar' }).duzeltmeKaydi, true);
});
t('HKA-09 oran üst sınırları (Lean varsayımları)', () => {
  const { s } = kur();
  for (const y of [{ AVANS_BP: 10001 }, { NEM_RED: 1001 }, { A_ESIK: 10001 }, { STOPAJ_BP: 4000, BAGKUR_BP: 1000, BORSA_BP: 1 }, { KAPASITE: 0 }])
    hataBekle(() => C.paramGuncelle(s, 'YONETICI', AN, y), 422, 'GECERSIZ_PARAMETRE');
  C.paramGuncelle(s, 'YONETICI', AN, { STOPAJ_BP: 4000, BAGKUR_BP: 980, BORSA_BP: 20 });
});
console.log(`\n${ok} geçti, ${fail} başarısız`);
process.exit(fail ? 1 : 0);
