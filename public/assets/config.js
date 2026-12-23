/* =====================================================================
   KONFIGURACJA SERWISU – jedyny plik, który edytujesz przed startem.
   NIGDY nie wpisuj tutaj kluczy Stripe (sk_…, rk_…) ani haseł –
   ten plik jest publiczny. Klucze trzymasz wyłącznie w ustawieniach
   Cloudflare Pages (Variables and Secrets).
   ===================================================================== */
window.KARAOC_CONFIG = Object.freeze({
  siteName: 'Kalkulator Kary OC',
  siteUrl: 'https://karaufg.pl/',

  // Cena PDF w zł – musi być równa cenie produktu w Stripe i zmiennej EXPECTED_AMOUNT (w groszach).
  price: 14.99,

  // Link płatności Stripe (Payment Link, tylko BLIK), np. 'https://buy.stripe.com/abc123'.
  // Pusty = sprzedaż wyłączona (na komputerze lokalnym działa tryb demonstracyjny).
  paymentUrl: 'https://buy.stripe.com/cNi8wR1vt38xcvogjJ83C00',

  // Weryfikacja płatności po stronie serwera (functions/api/verify.js na Cloudflare Pages).
  // Wymagana do sprzedaży – bez niej przycisk płatności się nie uruchomi.
  verifyEndpoint: '/api/verify',

  // Boksy partnerskie pod wynikiem kalkulatora (maks. 2). Pusty url = boks ukryty.
  // Linki otwierają się w nowej karcie z rel="sponsored noopener" i etykietą „link partnerski / reklama”.
  affiliates: Object.freeze([
    Object.freeze({
      id: 'oc-rankomat', text: 'Kup OC i uniknij kolejnej kary – porównaj oferty',
      url: 'https://partner.rankomat.pl/tracking/click/cdbace447d26cdb38afd4b76acd0bca1',
      // Baner graficzny (zamiast tekstu). Obraz musi być z hosta dozwolonego w CSP img-src (partner.rankomat.pl).
      banner: Object.freeze({
        href: 'https://partner.rankomat.pl/tracking/click/831e334deed6193d6366599ba245e49f',
        src: 'https://partner.rankomat.pl/tracking/media/831e334deed6193d6366599ba245e49f',
        width: 750, height: 200, alt: 'Porownaj ceny OC/AC w Rankomat'
      })
    }),
    // Ominimo (Awin) – kwadratowy baner 1200x1200 pokazywany w szerokości ok. 300 px (displayWidth).
    // Obraz idzie przez www.awin1.com i jest przekierowywany na a1.awin1.com – oba hosty są dozwolone w CSP img-src.
    Object.freeze({
      id: 'oc-ominimo', text: 'Ominimo: sprawdź cenę OC online',
      url: 'https://www.awin1.com/cread.php?s=5004190&v=131728&q=624298&r=3171679&clickref=karaufg',
      banner: Object.freeze({
        href: 'https://www.awin1.com/cread.php?s=5004190&v=131728&q=624298&r=3171679&clickref=karaufg',
        src: 'https://www.awin1.com/cshow.php?s=5004190&v=131728&q=624298&r=3171679',
        width: 1200, height: 1200, displayWidth: 300, alt: 'Ominimo: sprawdz cene OC online'
      })
    })
  ]),

  // Dane sprzedawcy do regulaminu i polityki prywatności.
  seller: Object.freeze({
    name: 'Mohammad Parsa Rezaei',
    address: 'ul. Politechniki 3B, pok. 717, 93-590 Łódź',
    email: 'parsa.rezaei.2014@gmail.com',
    nip: ''
  }),

  ufgAddress: 'Zarząd\nUbezpieczeniowego Funduszu Gwarancyjnego\nul. Płocka 9/11\n01-231 Warszawa',
  lawDate: '23 grudnia 2026 r.',

  // Płaca minimalna – dopisz kolejny rok (np. 2027: XXXX) po ogłoszeniu rozporządzenia.
  minWage: Object.freeze({ 2025: 4666, 2026: 4806 })
});
