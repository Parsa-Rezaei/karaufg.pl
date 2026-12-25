#!/usr/bin/env python3
"""Generuje statyczne podstrony karaufg.pl (poradniki, kontakt, prywatność, regulamin, 404) do public/.

Użycie:  python3 scripts/build-pages.py   (potem: npm run build)
Strona główna (public/index.html) jest edytowana ręcznie – ten skrypt jej nie dotyka.
Wszystkie liczby prawne pochodzą z aktów prawnych otwartych 23.12.2026 (patrz SOURCES poniżej).
"""
import datetime, html, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
SITE = 'https://karaufg.pl'
TODAY = datetime.date.today()
MONTHS = ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia', 'września', 'października', 'listopada', 'grudnia']
DATE = TODAY.isoformat()
DATE_PL = f'{TODAY.day} {MONTHS[TODAY.month - 1]} {TODAY.year} r.'
V = TODAY.strftime('%Y%m%d')
SELLER = 'Mohammad Parsa Rezaei'
SELLER_ADDR = 'ul. Politechniki 3B, pok. 717, 93-590 Łódź'
EMAIL = 'parsa.rezaei.2014@gmail.com'
PRICE = '14,99 zł'

CSP = "default-src 'self'; script-src 'self' https://static.cloudflareinsights.com https://aiweblifting.com; style-src 'self'; img-src 'self' data: https://partner.rankomat.pl https://www.awin1.com https://a1.awin1.com https://aiweblifting.com; font-src 'self'; connect-src 'self' https://cloudflareinsights.com https://aiweblifting.com wss://aiweblifting.com; object-src 'none'; base-uri 'none'; form-action 'none'; frame-src 'self' https://aiweblifting.com; media-src 'self' https://aiweblifting.com https://storage.googleapis.com"

# ---------------------------------------------------------------- kwoty (wzór z art. 88, płaca minimalna z rozporządzeń)
WAGE = {2025: 4666, 2026: 4806, 2027: 4950}

def r10(x):  # art. 88 ust. 5: zaokrąglenie do pełnych 10 zł (połówki – w górę; patrz uwaga o remisach na stronie 2027)
    return int(x / 10 + 0.5) * 10

def fees(w):
    t = lambda base: [r10(base * .2), r10(base * .5), r10(base)]
    return {'osobowy': t(2 * w), 'ciezarowy': t(3 * w), 'pozostale': t(w / 3), 'rolnicy': r10(w / 10), 'budynki': r10(w / 4)}

F26, F27 = fees(WAGE[2026]), fees(WAGE[2027])
assert F26['osobowy'] == [1920, 4810, 9610] and F26['ciezarowy'] == [2880, 7210, 14420] and F26['pozostale'] == [320, 800, 1600]
assert F26['rolnicy'] == 480 and F26['budynki'] == 1200


def zl(n):
    s = f'{n:,}'.replace(',', ' ')
    return f'{s} zł'


SRC_USTAWA = ('ustawa z dnia 22 maja 2003 r. o ubezpieczeniach obowiązkowych, Ubezpieczeniowym Funduszu Gwarancyjnym i Polskim Biurze '
              'Ubezpieczycieli Komunikacyjnych – tekst jednolity: obwieszczenie Marszałka Sejmu z 29 maja 2026 r., Dz.U. 2026 poz. 783')
SOURCES_ALL = [
    ('Ustawa', f'{SRC_USTAWA}, art. 10, 28, 31, 88, 90–94', 'https://eli.gov.pl/eli/DU/2026/783', 'eli.gov.pl/eli/DU/2026/783'),
    ('Płaca minimalna 2027', 'Rozporządzenie Rady Ministrów z dnia 14 września 2026 r. (Dz.U. 2026 poz. 1213) – 4950 zł od 1 stycznia 2027 r.', 'https://eli.gov.pl/eli/DU/2026/1213', 'eli.gov.pl/eli/DU/2026/1213'),
    ('Płaca minimalna 2026', 'Rozporządzenie Rady Ministrów z dnia 11 września 2025 r. (Dz.U. 2025 poz. 1242) – 4806 zł od 1 stycznia 2026 r.', 'https://eli.gov.pl/eli/DU/2025/1242', 'eli.gov.pl/eli/DU/2025/1242'),
    ('Płaca minimalna 2025', 'Rozporządzenie Rady Ministrów z dnia 12 września 2024 r. (Dz.U. 2024 poz. 1362) – 4666 zł od 1 stycznia 2025 r.', 'https://eli.gov.pl/eli/DU/2024/1362', 'eli.gov.pl/eli/DU/2024/1362'),
]
SRC_SOCIAL = ('Pomoc społeczna', 'Rozporządzenie Rady Ministrów z dnia 12 lipca 2024 r. w sprawie zweryfikowanych kryteriów dochodowych (Dz.U. 2024 poz. 1044) – 1010 zł (osoba samotnie gospodarująca) i 823 zł (osoba w rodzinie) od 1 stycznia 2025 r.', 'https://eli.gov.pl/eli/DU/2024/1044', 'eli.gov.pl/eli/DU/2024/1044')


def sources(keys=(0, 1, 2), extra=()):
    items = [SOURCES_ALL[i] for i in keys] + list(extra)
    li = ''.join(f'<li>{html.escape(d)}: <a class="underline underline-offset-2" href="{u}">{t}</a></li>' for _, d, u, t in items)
    return (f'<section class="mt-12" aria-labelledby="zrodla"><h2 id="zrodla" class="text-xl font-semibold">Źródła</h2>'
            f'<ul class="mt-3 space-y-2 text-sm text-slate-700 list-disc pl-5">{li}</ul>'
            f'<p class="mt-3 text-sm text-slate-600">Źródła urzędowe odczytano {DATE_PL} Stan prawny na: {DATE_PL} '
            f'Ostatnia aktualizacja: <time datetime="{DATE}">{DATE_PL}</time></p></section>')


# ---------------------------------------------------------------- elementy HTML
def esc(s): return html.escape(s, quote=True)
def P(t): return f'<p class="mt-4 text-slate-800 leading-relaxed">{t}</p>'
def H2(t, i): return f'<h2 id="{i}" class="mt-10 text-2xl font-semibold tracking-tight">{t}</h2>'
def H3(t): return f'<h3 class="mt-6 text-lg font-semibold">{t}</h3>'
def UL(items): return '<ul class="mt-4 space-y-2 list-disc pl-5 text-slate-800">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
def OL(items): return '<ol class="mt-4 space-y-2 list-decimal pl-5 text-slate-800">' + ''.join(f'<li>{x}</li>' for x in items) + '</ol>'
def ANS(t): return f'<div class="mt-6 rounded-xl bg-teal-50 ring-1 ring-teal-200 p-4 text-slate-900 leading-relaxed" role="note"><p class="font-semibold">W skrócie</p><p class="mt-1">{t}</p></div>'
def EX(title, t): return f'<div class="mt-5 card"><p class="font-semibold">{title}</p><p class="mt-2 text-slate-800 leading-relaxed">{t}</p></div>'
def A(href, text): return f'<a class="underline underline-offset-2" href="{href}">{text}</a>'

CTA = ('<p class="mt-8 flex flex-col sm:flex-row gap-3"><a href="/#kalkulator" class="btn-primary">Oblicz swoją karę</a>'
       '<a href="/#wniosek" class="btn-secondary">Przygotuj pismo do UFG (PDF)</a></p>')


def table_2026():
    rows = [('Samochód osobowy (2 × 4806 zł)', F26['osobowy']), ('Samochód ciężarowy, ciągnik samochodowy, autobus (3 × 4806 zł)', F26['ciezarowy']),
            ('Pozostałe pojazdy: motocykl, motorower, przyczepa, quad, ciągnik rolniczy (⅓ × 4806 zł)', F26['pozostale'])]
    body = ''.join(f'<tr><th scope="row" class="p-3 text-left font-semibold">{n}</th>' + ''.join(f'<td class="p-3">{zl(v)}</td>' for v in vals) + '</tr>' for n, vals in rows)
    body += f'<tr><th scope="row" class="p-3 text-left font-semibold">OC rolników (1/10 × 4806 zł)</th><td class="p-3" colspan="3">{zl(F26["rolnicy"])} (opłata stała)</td></tr>'
    body += f'<tr><th scope="row" class="p-3 text-left font-semibold">Budynki rolnicze (¼ × 4806 zł)</th><td class="p-3" colspan="3">{zl(F26["budynki"])} (opłata stała)</td></tr>'
    return ('<div class="mt-5 overflow-x-auto rounded-xl ring-1 ring-slate-200"><table class="w-full min-w-[560px] text-sm"><caption class="sr-only">Opłaty za brak OC w 2026 r.</caption>'
            '<thead class="bg-slate-100 text-left"><tr><th scope="col" class="p-3">Rodzaj pojazdu / ubezpieczenia</th><th scope="col" class="p-3">1–3 dni (20%)</th>'
            '<th scope="col" class="p-3">4–14 dni (50%)</th><th scope="col" class="p-3">ponad 14 dni (100%)</th></tr></thead>'
            f'<tbody class="divide-y divide-slate-100">{body}</tbody></table></div>'
            '<p class="mt-2 text-sm text-slate-600">Kwoty wyliczone ze wzoru z art. 88 ustawy i płacy minimalnej 4806 zł (Dz.U. 2025 poz. 1242), zaokrąglone do 10 zł. '
            'UFG ogłasza kwoty na dany rok do 3 stycznia (art. 88 ust. 3a).</p>')


def table_2027():
    rows = [('Samochód osobowy (2 × 4950 zł)', F27['osobowy']), ('Samochód ciężarowy, ciągnik samochodowy, autobus (3 × 4950 zł)', F27['ciezarowy']),
            ('Pozostałe pojazdy (⅓ × 4950 zł)', F27['pozostale'])]
    body = ''.join(f'<tr><th scope="row" class="p-3 text-left font-semibold">{n}</th>' + ''.join(f'<td class="p-3">{zl(v)}</td>' for v in vals) + '</tr>' for n, vals in rows)
    body += f'<tr><th scope="row" class="p-3 text-left font-semibold">OC rolników (1/10 × 4950 zł)</th><td class="p-3" colspan="3">{zl(F27["rolnicy"])}</td></tr>'
    body += f'<tr><th scope="row" class="p-3 text-left font-semibold">Budynki rolnicze (¼ × 4950 zł)</th><td class="p-3" colspan="3">{zl(F27["budynki"])}</td></tr>'
    return ('<div class="mt-5 overflow-x-auto rounded-xl ring-1 ring-slate-200"><table class="w-full min-w-[560px] text-sm"><caption class="sr-only">Prognoza opłat za brak OC w 2027 r. (wyliczenie, nie komunikat UFG)</caption>'
            '<thead class="bg-slate-100 text-left"><tr><th scope="col" class="p-3">Prognoza 2027 – rodzaj pojazdu</th><th scope="col" class="p-3">1–3 dni</th>'
            '<th scope="col" class="p-3">4–14 dni</th><th scope="col" class="p-3">ponad 14 dni</th></tr></thead>'
            f'<tbody class="divide-y divide-slate-100">{body}</tbody></table></div>')


GUIDES = [  # (slug, krótka nazwa do linków)
    ('kara-ufg-2026', 'Kara UFG 2026 – stawki i wzór'),
    ('stawki-kary-ufg-2027', 'Kara UFG 2027 – płaca minimalna i prognoza'),
    ('raty-kary-ufg', 'Kara UFG – termin, płatność, egzekucja'),
    ('wniosek-o-raty-ufg', 'Wniosek do UFG o raty – jak napisać'),
    ('umorzenie-kary-ufg', 'Umorzenie kary UFG'),
    ('odwolanie-od-kary-ufg', 'Odwołanie od kary UFG'),
]


def related(current):
    items = ''.join(f'<li><a class="underline underline-offset-2" href="/{s}">{html.escape(n)}</a></li>' for s, n in GUIDES if s != current)
    return (f'<section class="mt-12" aria-labelledby="powiazane"><h2 id="powiazane" class="text-xl font-semibold">Powiązane poradniki</h2>'
            f'<ul class="mt-3 space-y-2 list-disc pl-5 text-slate-800">{items}<li><a class="underline underline-offset-2" href="/#kalkulator">Kalkulator kary UFG za brak OC</a></li></ul></section>')


def faq_html(faq):
    if not faq: return ''
    d = ''.join(f'<details class="p-4"><summary class="flex justify-between gap-3 font-semibold"><h3>{esc(q)}</h3><span class="chev transition" aria-hidden="true">▾</span></summary><p class="mt-2 text-slate-700">{esc(a)}</p></details>' for q, a in faq)
    return f'<section class="mt-12" aria-labelledby="faq"><h2 id="faq" class="text-2xl font-semibold tracking-tight">Najczęstsze pytania</h2><div class="mt-4 divide-y divide-slate-200 rounded-2xl ring-1 ring-slate-200">{d}</div></section>'


ORG = {"@type": "Organization", "@id": SITE + "/#organization", "name": "karaufg.pl", "url": SITE + "/",
       "logo": {"@type": "ImageObject", "url": SITE + "/icon-512.png", "width": 512, "height": 512},
       "email": EMAIL, "founder": {"@type": "Person", "name": SELLER}}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "karaufg.pl", "inLanguage": "pl-PL", "publisher": {"@id": SITE + "/#organization"}}


def jsonld(path, title, desc, h1, crumbs, kind, faq, published):
    url = SITE + path
    g = [ORG, WEBSITE]
    page = {"@type": "Article" if kind == 'article' else "WebPage", "@id": url + "#webpage", "url": url, "inLanguage": "pl-PL",
            "description": desc, "dateModified": DATE, "image": SITE + "/og-image.png", "isPartOf": {"@id": SITE + "/#website"},
            "breadcrumb": {"@id": url + "#breadcrumb"}}
    if kind == 'article':
        page.update({"headline": h1, "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "datePublished": published,
                     "author": {"@id": SITE + "/#organization"}, "publisher": {"@id": SITE + "/#organization"}})
    else:
        page["name"] = h1
    g.append(page)
    g.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]})
    if faq:
        g.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    return '<script type="application/ld+json">\n' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, indent=2) + '\n</script>\n'


FOOTER = f'''<footer class="border-t border-slate-200 bg-slate-50">
  <div class="max-w-3xl mx-auto px-4 py-10 text-sm text-slate-700 space-y-4">
    <p class="font-semibold text-slate-900">karaufg.pl – niezależny serwis informacyjny. To nie jest strona Ubezpieczeniowego Funduszu Gwarancyjnego (UFG) ani strona rządowa. Treści nie stanowią porady prawnej.</p>
    <p>Strona może zawierać linki partnerskie. Jeśli coś kupisz przez taki link, możemy otrzymać prowizję – bez dodatkowych kosztów dla Ciebie.</p>
    <nav aria-label="Poradniki" class="flex flex-wrap gap-x-2">{''.join(f'<a href="/{s}" class="footer-link">{html.escape(n)}</a>' for s, n in GUIDES)}</nav>
    <nav aria-label="Serwis" class="flex flex-wrap gap-x-2"><a href="/" class="footer-link">Kalkulator</a><a href="/regulamin" class="footer-link">Regulamin</a><a href="/polityka-prywatnosci" class="footer-link">Prywatność i cookies</a><a href="/kontakt" class="footer-link">O serwisie / Kontakt / Reklama</a></nav>
    <nav aria-label="Inne nasze serwisy" class="flex flex-wrap gap-x-2 items-center"><span class="text-slate-600">Inne serwisy dla kierowców:</span><a href="https://kalkulatorakcyzy.pl/" class="footer-link">Kalkulator akcyzy na samochód</a><a href="https://dziuralodz.pl/" class="footer-link">Dziury w Łodzi – zgłoś i odzyskaj odszkodowanie</a></nav>
  </div>
</footer>'''


def page(path, title, desc, h1, body, crumbs=None, kind='page', faq=None, published=None, robots='index,follow,max-image-preview:large'):
    assert len(title) <= 60, (path, len(title), title)
    if robots.startswith('index'):
        assert 120 <= len(desc) <= 158, (path, len(desc), desc)
    url = SITE + path
    ld = canon = ''
    if robots.startswith('index'):
        ld = jsonld(path, title, desc, h1, crumbs, kind, faq, published or DATE)
        canon = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'
    crumb_html = ''
    if crumbs:
        parts = [A(u, esc(n)) for n, u in crumbs[:-1]] + [f'<span aria-current="page">{esc(crumbs[-1][0])}</span>']
        crumb_html = '<nav aria-label="Okruszki" class="text-sm text-slate-600">' + ' › '.join(parts) + '</nav>\n'
    return f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
{canon}<meta name="theme-color" content="#0f766e">
<meta property="og:type" content="{'article' if kind == 'article' else 'website'}">
<meta property="og:locale" content="pl_PL">
<meta property="og:site_name" content="karaufg.pl">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Kara UFG za brak OC – kalkulator karaufg.pl">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/og-image.png">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="stylesheet" href="/assets/styles.css?v={V}">
{ld}</head>
<body class="bg-white text-slate-900 antialiased">
<a href="#tresc" class="skip-link">Przejdź do treści</a>
<header class="border-b border-slate-200 bg-white">
  <div class="max-w-3xl mx-auto px-4 h-16 flex items-center justify-between gap-3">
    <a href="/" class="flex items-center gap-2 font-semibold text-slate-900 min-h-11" aria-label="karaufg.pl – strona główna">
      <svg width="28" height="28" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#0f766e"/><path d="M32 12l16 6v12c0 11-7 18-16 22-9-4-16-11-16-22V18z" fill="#fff"/></svg>
      <span>karaufg.pl</span>
    </a>
    <a href="/#kalkulator" class="btn-primary">Oblicz karę</a>
  </div>
</header>
<main id="tresc" class="max-w-3xl mx-auto px-4 py-10">
{crumb_html}<h1 class="mt-3 text-3xl md:text-4xl font-semibold tracking-tight">{esc(h1)}</h1>
<p class="mt-3 text-sm text-slate-600">Ostatnia aktualizacja: <time datetime="{DATE}">{DATE_PL}</time> · Serwis niezależny – to nie jest strona UFG ani strona rządowa.</p>
{body}
</main>
{FOOTER}
<script src="https://aiweblifting.com/widget.js" data-client="karaufg-pl" data-token="5d32f719-9cf4-4590-8e4f-1f7a0ef153c7" async></script>
</body>
</html>
'''


OUT = {}
HOME = ('Strona główna', '/')

# ================================================================ 1. KARA UFG 2026
faq = [
    ('Ile wynosi kara UFG za brak OC w 2026 roku?', f'Dla samochodu osobowego {zl(F26["osobowy"][0])} (przerwa do 3 dni), {zl(F26["osobowy"][1])} (do 14 dni) albo {zl(F26["osobowy"][2])} (ponad 14 dni). Dla ciężarowego, ciągnika samochodowego i autobusu {zl(F26["ciezarowy"][0])}, {zl(F26["ciezarowy"][1])}, {zl(F26["ciezarowy"][2])}; dla pozostałych pojazdów {zl(F26["pozostale"][0])}, {zl(F26["pozostale"][1])}, {zl(F26["pozostale"][2])}. Kwoty wynikają z art. 88 ustawy i płacy minimalnej 4806 zł.'),
    ('Ile wynosi kara za 3 dni braku OC?', f'Za przerwę do 3 dni opłata to 20% pełnej opłaty: {zl(F26["osobowy"][0])} dla samochodu osobowego i {zl(F26["pozostale"][0])} dla motocykla (art. 88 ust. 3 pkt 1 ustawy). Od 4. dnia przerwy opłata rośnie do 50%.'),
    ('Ile wynosi kara UFG za brak OC na motocykl?', f'Motocykl należy do „pozostałych pojazdów”: {zl(F26["pozostale"][0])} (do 3 dni), {zl(F26["pozostale"][1])} (do 14 dni) albo {zl(F26["pozostale"][2])} (ponad 14 dni) w 2026 r.'),
    ('Co jeśli nie przedstawię dokumentów do ustalenia wysokości opłaty?', f'Zgodnie z art. 88 ust. 4 ustawy, jeśli nie przedstawisz dokumentów stanowiących podstawę do ustalenia wysokości opłaty według długości przerwy, zapłacisz opłatę w pełnej wysokości – {zl(F26["osobowy"][2])} dla samochodu osobowego w 2026 r.'),
    ('Czy zapłata kary zwalnia z obowiązku kupienia OC?', 'Nie. Art. 93 ustawy stanowi, że wniesienie opłaty nie zwalnia z obowiązku zawarcia umowy ubezpieczenia obowiązkowego.'),
]
body = ANS(f'Kara UFG za brak OC w 2026 r. dla samochodu osobowego to <strong>{zl(F26["osobowy"][0])}</strong> (przerwa do 3 dni), <strong>{zl(F26["osobowy"][1])}</strong> (4–14 dni) albo <strong>{zl(F26["osobowy"][2])}</strong> (ponad 14 dni). '
           f'Dla motocykla: {zl(F26["pozostale"][0])}, {zl(F26["pozostale"][1])} albo {zl(F26["pozostale"][2])}. Kwoty wynikają z art. 88 ustawy i płacy minimalnej 4806 zł.') + \
    H2('Skąd biorą się kwoty kary UFG', 'podstawa') + \
    P('Opłata za brak obowiązkowego OC nie jest mandatem. Nalicza ją Ubezpieczeniowy Fundusz Gwarancyjny (UFG) na podstawie art. 88 ustawy o ubezpieczeniach obowiązkowych. Ustawa nie podaje kwot w złotych – <strong>wiąże je z minimalnym wynagrodzeniem za pracę</strong>. W 2026 r. wynosi ono 4806 zł (rozporządzenie Rady Ministrów z 11 września 2025 r.). Dlatego opłaty zmieniają się co roku razem z płacą minimalną.') + \
    P('Pełna opłata to wielokrotność płacy minimalnej (art. 88 ust. 2):') + \
    UL(['<strong>samochód osobowy</strong> – dwukrotność,', '<strong>samochód ciężarowy, ciągnik samochodowy, autobus</strong> – trzykrotność,', '<strong>pozostałe pojazdy</strong> (motocykl, motorower, przyczepa, quad, ciągnik rolniczy) – jedna trzecia,', '<strong>OC rolników</strong> – jedna dziesiąta; <strong>budynki rolnicze</strong> – jedna czwarta.']) + \
    P('U posiadaczy pojazdów liczy się też długość przerwy w ochronie (art. 88 ust. 3): do 3 dni – <strong>20%</strong> pełnej opłaty, do 14 dni – <strong>50%</strong>, ponad 14 dni – <strong>100%</strong>. Wynik zaokrągla się do pełnych 10 zł (art. 88 ust. 5).') + \
    H2('Tabela: kara UFG za brak OC w 2026 roku', 'tabela') + table_2026() + \
    H2('Wzór i przykłady obliczeń', 'wzor') + \
    P('<strong>Kara = płaca minimalna × mnożnik pojazdu × procent za długość przerwy</strong>, zaokrąglona do 10 zł.') + \
    EX('Przykład 1: samochód osobowy, 7 dni bez OC', 'Polisa skończyła się 3 marca 2026 r., nowa chroni od 11 marca. Dniami bez OC są 4–10 marca, czyli 7 dni – przedział „do 14 dni”, 50%. Obliczenie: 4806 zł × 2 × 50% = 4806 zł, po zaokrągleniu <strong>4810 zł</strong>.') + \
    EX('Przykład 2: motocykl, 10 dni bez OC', 'Obliczenie: 4806 zł ÷ 3 = 1602 zł pełnej opłaty; 50% = 801 zł, po zaokrągleniu <strong>800 zł</strong>.') + \
    EX('Przykład 3: samochód ciężarowy, 20 dni bez OC', 'Obliczenie: 4806 zł × 3 = 14 418 zł; ponad 14 dni to 100%, po zaokrągleniu <strong>14 420 zł</strong>.') + \
    H2('Ile kary za 3 dni braku OC?', 'trzy-dni') + \
    P(f'Za przerwę od 1 do 3 dni płacisz 20% pełnej opłaty: <strong>{zl(F26["osobowy"][0])}</strong> za samochód osobowy, <strong>{zl(F26["ciezarowy"][0])}</strong> za ciężarowy, ciągnik samochodowy lub autobus i <strong>{zl(F26["pozostale"][0])}</strong> za motocykl lub przyczepę. Nie ma znaczenia, czy przerwa trwała 1, 2 czy 3 dni. Dni liczysz od pierwszego do ostatniego dnia bez ochrony, oba włącznie. Pamiętaj, że umowa OC nie może obejmować okresu sprzed jej zawarcia (art. 10 ust. 1a) – „wsteczne” OC nie istnieje.') + \
    H2('Kara UFG za motocykl', 'motocykl') + \
    P(f'Motocykl, motorower, przyczepa, quad i ciągnik rolniczy to „pozostałe pojazdy”. Pełna opłata w 2026 r. to jedna trzecia płacy minimalnej: 4806 zł ÷ 3 = 1602 zł, po zaokrągleniu <strong>{zl(F26["pozostale"][2])}</strong>. Obowiązek OC dotyczy każdego zarejestrowanego pojazdu – także stojącego w garażu poza sezonem.') + \
    H2('Przerwa na przełomie roku', 'przelom-roku') + \
    P('Art. 88 ust. 3 ustawy odnosi okres bez ochrony do „każdego roku kalendarzowego”, a ust. 2 mówi o opłacie „obowiązującej w każdym roku kalendarzowym”. Kalkulator na tej stronie pokazuje więc przerwę rozbitą na lata. Jak UFG naliczy opłatę, gdy przerwa obejmuje 31 grudnia i 1 stycznia, wynika z wezwania – porównaj w nim okres i kwotę ze swoimi danymi. Opublikowanego przez UFG stanowiska w tej sprawie nie mogliśmy zweryfikować, dlatego go nie przytaczamy.') + \
    H2('Rodzaj pojazdu decyduje o stawce', 'rodzaj') + \
    P('Przynależność pojazdu do kategorii ustala UFG, kierując się przepisami prawa o ruchu drogowym (art. 88 ust. 6). Jeśli kategoria w wezwaniu wydaje Ci się błędna (np. „ciężarowy” zamiast „osobowy”), przedstaw dokumenty pojazdu – opisujemy to w poradniku ' + A('/odwolanie-od-kary-ufg', 'jak odwołać się od kary UFG') + '.') + \
    H2('Co dalej', 'co-dalej') + \
    P('Policz dokładną kwotę dla swoich dat w ' + A('/#kalkulator', 'kalkulatorze kary UFG') + '. Jeśli dostałeś wezwanie, przeczytaj ' + A('/raty-kary-ufg', 'ile masz czasu i co grozi po terminie') + ', a gdy nie możesz zapłacić od razu – ' + A('/wniosek-o-raty-ufg', 'jak napisać wniosek o raty') + '. Informacje o stawkach na kolejny rok: ' + A('/stawki-kary-ufg-2027', 'kara UFG 2027') + '.') + \
    CTA + faq_html(faq) + related('kara-ufg-2026') + sources((0, 2))
OUT['kara-ufg-2026.html'] = page('/kara-ufg-2026', 'Kara UFG 2026 za brak OC – stawki i jak je obliczyć',
    'Kara UFG 2026 za brak OC: auto osobowe 1920, 4810 lub 9610 zł, motocykl 320–1600 zł. Wzór z art. 88, tabela stawek, kara za 3 dni i przykłady obliczeń.',
    'Kara UFG 2026 za brak OC – ile wynosi i jak się ją oblicza', body, [HOME, ('Kara UFG 2026', '/kara-ufg-2026')], 'article', faq, '2026-12-13')

# ================================================================ 2. STAWKI 2027
faq = [
    ('Ile wyniesie płaca minimalna w 2027 roku?', 'Od 1 stycznia 2027 r. minimalne wynagrodzenie za pracę wyniesie 4950 zł (rozporządzenie Rady Ministrów z 14 września 2026 r., Dz.U. 2026 poz. 1213).'),
    ('Kiedy UFG poda stawki kary za brak OC na 2027 rok?', 'Art. 88 ust. 3a ustawy wymaga, aby UFG podał wysokość opłat na dany rok do publicznej wiadomości do 3 stycznia tego roku. Po publikacji dodamy oficjalne kwoty na 2027 r.'),
    ('Czy kwoty z prognozy są oficjalne?', 'Nie. To wyliczenie ze wzoru z art. 88 ustawy i płacy minimalnej 4950 zł. Oficjalne kwoty poda UFG. Przy kilku kwotach wynik wypada dokładnie w połowie 10 zł, więc sposób zaokrąglenia przez UFG trzeba potwierdzić w komunikacie.'),
    ('Czy kara za przerwę z 2026 roku zmieni się w 2027?', 'Opłata zależy od minimalnego wynagrodzenia „ustalonego na podstawie ustawy” i od okresu bez ochrony w roku kalendarzowym (art. 88 ust. 2 i 3). Jakiej kwoty UFG zażąda za dany okres, wynika z wezwania – sprawdź ją w kalkulatorze i porównaj z pismem.'),
]
body = ANS(f'Od 1 stycznia 2027 r. płaca minimalna wyniesie <strong>4950 zł</strong> (Dz.U. 2026 poz. 1213), więc według wzoru z art. 88 pełna opłata za samochód osobowy wyniesie około <strong>{zl(F27["osobowy"][2])}</strong>. To <strong>prognoza</strong> z {DATE_PL} – oficjalne stawki na 2027 r. UFG poda do 3 stycznia 2027 r.') + \
    H2('Co jest pewne: płaca minimalna 2027', 'placa') + \
    P('Rozporządzenie Rady Ministrów z dnia 14 września 2026 r. w sprawie wysokości minimalnego wynagrodzenia za pracę oraz wysokości minimalnej stawki godzinowej w 2027 r. ustala od 1 stycznia 2027 r. minimalne wynagrodzenie na <strong>4950 zł</strong> (stawka godzinowa 32,30 zł). W 2026 r. było to 4806 zł, a w 2025 r. – 4666 zł. Wzrost z 2026 na 2027 r. to 144 zł, czyli 3%.') + \
    UL(['2025: 4666 zł (Dz.U. 2024 poz. 1362),', '2026: 4806 zł (Dz.U. 2025 poz. 1242),', '2027: 4950 zł (Dz.U. 2026 poz. 1213).']) + \
    H2('Wzór z ustawy', 'wzor') + \
    P('Art. 88 ust. 2 ustawy ustala pełną opłatę jako wielokrotność płacy minimalnej, a ust. 3 stopniuje ją według długości przerwy w ochronie: 20% (do 3 dni), 50% (do 14 dni), 100% (ponad 14 dni). Kwoty zaokrągla się do pełnych 10 zł (ust. 5), a wysokość opłat na dany rok UFG podaje do publicznej wiadomości do 3 stycznia (ust. 3a).') + \
    H2('Prognoza kar UFG na 2027 rok (to nie komunikat UFG)', 'prognoza') + table_2027() + \
    P(f'<strong>Jak czytać tę tabelę.</strong> To wyliczenie własne z {DATE_PL} wg wzoru: płaca minimalna 4950 zł × mnożnik pojazdu × 20% / 50% / 100%, zaokrąglone do 10 zł. Nie jest to informacja UFG. Kilka wyników wypada dokładnie w połowie dziesiątki (np. 4950 × 3 × 50% = 7425 zł; ⅓ × 4950 zł × 50% = 825 zł; 1/10 × 4950 zł = 495 zł; ¼ × 4950 zł = 1237,50 zł), a ustawa nie mówi wprost, w którą stronę zaokrąglać połówki – tu przyjęliśmy zaokrąglenie w górę. Oficjalne kwoty mogą się więc różnić o 10 zł. Zastąpimy tę tabelę kwotami z komunikatu UFG po jego publikacji.') + \
    EX('Przykład obliczenia (prognoza): samochód osobowy, 7 dni bez OC w 2027 r.', 'Przedział „do 14 dni” to 50%. Obliczenie: 4950 zł × 2 × 50% = 4950 zł – kwota jest już „okrągła”, więc zaokrąglenie nie zmienia wyniku. Dla porównania ta sama przerwa w 2026 r. kosztuje 4810 zł (4806 zł × 2 × 50% = 4806 zł → 4810 zł).') + \
    H2('Jak nie zapłacić kary w 2027 roku', 'jak-uniknac') + \
    UL(['<strong>Odnowienie z mocy ustawy.</strong> Jeśli nie wypowiesz umowy OC najpóźniej na dzień przed końcem 12 miesięcy, uważa się, że zawarto następną na kolejne 12 miesięcy (art. 28 ust. 1). Ubezpieczyciel ma wysłać informację o odnowieniu najpóźniej 14 dni przed końcem okresu (art. 28 ust. 1b).', '<strong>Kupno auta.</strong> Polisa poprzedniego właściciela przechodzi na Ciebie, ale kończy się z upływem okresu, na jaki ją zawarto (art. 31 ust. 1) – nie odnawia się jak zwykła polisa. Zadbaj o nową umowę przed jej końcem.', '<strong>Brak „wstecznego” OC.</strong> Umowa nie może obejmować okresu przed jej zawarciem (art. 10 ust. 1a), więc każdy dzień bez polisy zostaje dniem bez ochrony.', '<strong>Zapłata kary nie zwalnia z obowiązku.</strong> Wniesienie opłaty nie zastępuje ubezpieczenia (art. 93).']) + \
    P('Szczegóły dotyczące kwot z 2026 r.: ' + A('/kara-ufg-2026', 'Kara UFG 2026 – stawki i wzór') + '. Policz karę w ' + A('/#kalkulator', 'kalkulatorze') + '. Kalkulator liczy dziś według stawek 2025 i 2026; stawki 2027 dodamy po komunikacie UFG.') + \
    CTA + faq_html(faq) + related('stawki-kary-ufg-2027') + sources((0, 1, 2, 3))
OUT['stawki-kary-ufg-2027.html'] = page('/stawki-kary-ufg-2027', 'Kara UFG 2027 – płaca minimalna 4950 zł i prognoza',
    'Kara UFG za brak OC w 2027 r.: płaca minimalna wzrośnie do 4950 zł. Wzór z art. 88, oznaczona jako prognoza tabela kwot i termin ogłoszenia stawek przez UFG.',
    'Kara UFG 2027 – płaca minimalna 4950 zł i prognoza stawek', body, [HOME, ('Kara UFG 2027', '/stawki-kary-ufg-2027')], 'article', faq)

# ================================================================ 3. TERMIN / PŁATNOŚĆ / EGZEKUCJA
faq = [
    ('Ile mam czasu na zapłatę kary UFG?', 'Wezwanie wyznacza 30 dni od dnia jego doręczenia na zapłatę opłaty albo na przedstawienie dokumentów potwierdzających spełnienie obowiązku OC lub wykazanie, że obowiązek nie istniał (art. 90 ust. 1 ustawy).'),
    ('Co się stanie, jeśli nie zapłacę kary UFG w terminie?', 'Opłata staje się wymagalna następnego dnia po upływie terminu, jeśli nie udokumentowałeś umowy OC, nie wykazałeś braku obowiązku ani nie wniosłeś powództwa do sądu (art. 90 ust. 4). Do egzekucji opłaty stosuje się przepisy o postępowaniu egzekucyjnym w administracji, a tytuł wykonawczy wystawia UFG (art. 91).'),
    ('Czy wniosek o raty wstrzymuje bieg 30 dni?', 'Ustawa tego nie przewiduje. Art. 90 ust. 4 wymienia trzy sposoby, by opłata nie stała się wymagalna – dokumenty OC, wykazanie braku obowiązku albo powództwo z art. 10 ust. 2. Wniosek o ulgę z art. 94 nie jest na tej liście, dlatego złóż go przed upływem terminu i nie licz na jego skutek wstrzymujący.'),
    ('Czy kara UFG się przedawnia?', 'Tak. Roszczenia z tytułu opłaty przedawniają się z upływem 3 lat od dnia kontroli, nie później niż z upływem 3 lat od ostatniego dnia roku kalendarzowego, w którym nie spełniono obowiązku (art. 92 ust. 1). Bieg przedawnienia przerywają m.in. czynności organu egzekucyjnego i uznanie opłaty przez zobowiązanego.'),
    ('Czy po zapłacie kary muszę kupić OC?', 'Tak. Wniesienie opłaty nie zwalnia z obowiązku zawarcia umowy ubezpieczenia obowiązkowego (art. 93).'),
]
body = ANS('Na zapłatę kary UFG albo przedstawienie dokumentów masz <strong>30 dni od doręczenia wezwania</strong> (art. 90 ust. 1). Po tym terminie opłata staje się wymagalna i może trafić do egzekucji w administracji (art. 90 ust. 4 i art. 91). Jeśli nie możesz zapłacić od razu, możesz poprosić UFG o ulgę w spłacie (art. 94) – ale zrób to przed upływem terminu.') + \
    H2('Termin: 30 dni od doręczenia', 'termin') + \
    P('UFG wzywa do zapłaty pismem. Zgodnie z art. 90 ust. 1 ustawy masz <strong>30 dni od dnia doręczenia wezwania</strong>, aby (1) uiścić opłatę, (2) przedstawić dokumenty potwierdzające, że w roku kontroli obowiązek OC był spełniony, albo (3) wykazać, że obowiązek nie istniał. Jeśli przedstawisz dokumenty albo wykażesz brak obowiązku, opłaty się nie pobiera (art. 90 ust. 3).') + \
    EX('Przykład liczenia terminu', 'Wezwanie doręczono 1 grudnia 2026 r. – trzydziesty dzień przypada 31 grudnia 2026 r. Wpisz datę doręczenia w ' + A('/#kalkulator', 'kalkulatorze') + ', a pokaże termin; jeśli ostatni dzień wypada w dzień wolny, kalkulator pokaże najbliższy dzień roboczy, ale dla bezpieczeństwa działaj wcześniej.') + \
    H2('Jak zapłacić karę UFG', 'platnosc') + \
    OL(['Porównaj w wezwaniu kwotę, okres bez OC i rodzaj pojazdu z własnymi danymi i wynikiem kalkulatora.', 'Zapłać przelewem według danych i tytułu przelewu podanych <strong>w wezwaniu</strong> – nie korzystaj z danych z innych stron ani wiadomości SMS.', 'Zachowaj potwierdzenie przelewu i kopię wezwania.', 'Zawrzyj umowę OC, jeśli jeszcze jej nie masz – zapłata nie zwalnia z obowiązku ubezpieczenia (art. 93).']) + \
    H2('Co po terminie: wymagalność i egzekucja', 'po-terminie') + \
    P('Opłata staje się <strong>wymagalna następnego dnia po upływie terminu</strong>, jeżeli zobowiązany nie udokumentował umowy OC, nie wykazał nieistnienia obowiązku ani nie wniósł powództwa do sądu powszechnego według art. 10 ust. 2 (art. 90 ust. 4). Do egzekucji opłaty stosuje się przepisy o postępowaniu egzekucyjnym w administracji, a tytuł wykonawczy wystawia UFG (art. 91 ust. 1). Egzekucję stosuje się, gdy zobowiązany nie wystąpił z powództwem do sądu w ciągu 30 dni od otrzymania wezwania albo gdy sąd prawomocnie ustalił istnienie obowiązku (art. 91 ust. 2). Na postanowienia Zarządu UFG wydane w toku egzekucji przysługuje odwołanie do Rady UFG (art. 91 ust. 3).') + \
    H2('Przedawnienie opłaty', 'przedawnienie') + \
    P('Roszczenia z tytułu opłaty przedawniają się z upływem 3 lat od dnia kontroli, nie później jednak niż z upływem 3 lat od ostatniego dnia roku kalendarzowego, w którym nie spełniono obowiązku (art. 92 ust. 1). Bieg przedawnienia przerywa m.in. każda czynność organu egzekucyjnego podjęta w celu wyegzekwowania opłaty oraz uznanie przez zobowiązanego niespełnienia obowiązku i opłaty (art. 92 ust. 2). Nie traktuj przedawnienia jako strategii – wezwanie jest wiążące, dopóki go skutecznie nie zakwestionujesz.') + \
    H2('Raty i odroczenie – ulga w spłacie', 'raty') + \
    P('Art. 94 ust. 1 ustawy pozwala UFG, w uzasadnionych przypadkach i kierując się przede wszystkim wyjątkowo trudną sytuacją materialną i majątkową zobowiązanego oraz jego sytuacją życiową, <strong>umorzyć opłatę w całości lub w części albo udzielić ulgi w jej spłacie</strong>. Tryb rozpatrywania takich spraw określa statut UFG (art. 94 ust. 2). Ustawa nie określa maksymalnej liczby rat – liczba i terminy to Twoja propozycja, a decyzja należy do UFG. Własny harmonogram policzysz w ' + A('/#raty', 'symulatorze rat') + '.') + \
    EX('Przykład: kara 9610 zł w 12 ratach', 'Rata = 9610 zł ÷ 12 = 800,83 zł. Po zaokrągleniu do groszy: 11 rat po 800,83 zł oraz ostatnia rata 800,87 zł (razem 9610,00 zł). Taki harmonogram możesz zaproponować we wniosku – o jego przyjęciu zdecyduje UFG.') + \
    P('Jak napisać wniosek: ' + A('/wniosek-o-raty-ufg', 'Wniosek do UFG o raty – jak napisać'), ) + \
    CTA + faq_html(faq) + related('raty-kary-ufg') + sources((0,))
OUT['raty-kary-ufg.html'] = page('/raty-kary-ufg', 'Kara UFG na raty – jak zapłacić i co po 30 dniach',
    'Jak zapłacić karę UFG za brak OC, ile masz dni na reakcję (art. 90), co oznacza wymagalność, egzekucja i przedawnienie oraz kiedy prosić o raty.',
    'Kara UFG na raty – jak zapłacić, jaki termin i co po 30 dniach', body, [HOME, ('Kara UFG – termin i płatność', '/raty-kary-ufg')], 'article', faq, '2026-12-13')

# ================================================================ 4. WNIOSEK O RATY
faq = [
    ('Gdzie złożyć wniosek o raty kary UFG?', 'Wniosek kierujesz do Zarządu Ubezpieczeniowego Funduszu Gwarancyjnego. Sposób złożenia (adres, ewentualny kanał elektroniczny) sprawdź w swoim wezwaniu – jeśli wysyłasz list, wybierz przesyłkę poleconą i zachowaj dowód nadania.'),
    ('Czy ustawa gwarantuje raty?', 'Nie. Art. 94 ust. 1 ustawy daje UFG uprawnienie (może) udzielenia ulgi w spłacie, zwłaszcza przy wyjątkowo trudnej sytuacji materialnej, majątkowej i życiowej. To decyzja uznaniowa, więc wniosek trzeba uzasadnić i udokumentować.'),
    ('Na ile rat mogę się ubiegać?', 'Ustawa nie podaje maksymalnej liczby rat. Zaproponuj liczbę rat, którą realnie udźwigniesz – rata nie powinna przekraczać miesięcznej nadwyżki budżetu domowego.'),
    ('Czy mogę złożyć wniosek o raty i jednocześnie zaprzeczyć karze?', 'Lepiej rozdzielić te kwestie. Jeśli kwestionujesz samą opłatę (miałeś OC, sprzedałeś auto), najpierw przedstaw dokumenty w trybie art. 90 ust. 1 i 3. Wniosek o ulgę zakłada, że opłata jest należna, więc może zostać odczytany jako jej uznanie.'),
]
body = ANS('Wniosek o raty kierujesz do Zarządu UFG na podstawie <strong>art. 94 ust. 1</strong> ustawy. Napisz w nim: kim jesteś i jakiej sprawy dotyczy pismo (sygnatura z wezwania), czego żądasz (liczba rat i terminy albo odroczenie), dlaczego nie możesz zapłacić od razu oraz jakie dokumenty dołączasz. Złóż go <strong>przed upływem 30 dni</strong> od doręczenia wezwania.') + \
    H2('Z czego składa się wniosek', 'elementy') + \
    OL(['<strong>Dane i adresat:</strong> imię, nazwisko, adres, ewentualnie PESEL; adresat – Zarząd Ubezpieczeniowego Funduszu Gwarancyjnego (adres z wezwania).', '<strong>Oznaczenie sprawy:</strong> sygnatura i data wezwania, kwota opłaty, pojazd i okres, którego dotyczy.', '<strong>Żądanie (petitum):</strong> np. rozłożenie opłaty na określoną liczbę rat miesięcznych w podanej wysokości albo odroczenie terminu do wskazanej daty.', '<strong>Uzasadnienie:</strong> okoliczności przerwy w OC i aktualna sytuacja finansowa – dochody, stałe wydatki, zadłużenie, osoby na utrzymaniu.', '<strong>Prośba o nieskierowanie sprawy do egzekucji</strong> do czasu rozpatrzenia wniosku.', '<strong>Załączniki i podpis.</strong>']) + \
    H2('Przykładowe sformułowania', 'przyklady') + \
    EX('Żądanie – raty', '„Na podstawie art. 94 ust. 1 ustawy z dnia 22 maja 2003 r. o ubezpieczeniach obowiązkowych, Ubezpieczeniowym Funduszu Gwarancyjnym i Polskim Biurze Ubezpieczycieli Komunikacyjnych wnoszę o udzielenie ulgi w spłacie opłaty w kwocie 9610 zł poprzez rozłożenie jej na 12 miesięcznych rat w wysokości 800,83 zł (ostatnia rata 800,87 zł), płatnych do 10. dnia każdego miesiąca, począwszy od lutego 2027 r.”') + \
    EX('Żądanie – odroczenie', '„Wnoszę o odroczenie terminu zapłaty opłaty w kwocie … zł do dnia … 2027 r., ponieważ do tego czasu otrzymam środki umożliwiające jej uregulowanie.”') + \
    EX('Uzasadnienie – fragment', '„Nie uchylam się od obowiązku zapłaty. Moje miesięczne dochody netto wynoszą … zł, a stałe wydatki (czynsz, media, leki, raty kredytu) … zł; pozostaje … zł miesięcznie. Jednorazowa zapłata przekracza moje możliwości. Proponowana rata mieści się w nadwyżce mojego budżetu.”') + \
    P('To tylko wzorcowe frazy – dopasuj je do swojej sytuacji i nie wpisuj niczego, czego nie możesz potwierdzić dokumentem. Całe pismo (z tabelą budżetu domowego i listą załączników) przygotujesz w ' + A('/#wniosek', 'kreatorze wniosku') + ' – ścieżka A.') + \
    H2('Załączniki, które wzmacniają wniosek', 'zalaczniki') + \
    UL(['kopia wezwania UFG,', 'zaświadczenie o dochodach lub decyzja o przyznaniu świadczenia (ZUS, KRUS, pomoc społeczna),', 'wyciągi z rachunku bankowego z ostatnich miesięcy,', 'rachunki za czynsz i media, umowy lub harmonogramy kredytów,', 'dokumenty o osobach na utrzymaniu i o kosztach leczenia,', 'aktualna polisa OC – pokazuje, że przerwa się skończyła.']) + \
    H2('Jak dobrać liczbę rat', 'dobor') + \
    P('Zacznij od budżetu: dochód netto gospodarstwa minus stałe wydatki to Twoja miesięczna nadwyżka. Rata, którą zaproponujesz, nie powinna jej przekraczać – UFG będzie oceniał wiarygodność. Przykład: kara 4810 zł, nadwyżka 450 zł → 4810 ÷ 450 ≈ 10,7, czyli co najmniej 11 rat po ok. 437,27 zł. Tabelę rat dla dowolnej kwoty zobaczysz w ' + A('/#raty', 'symulatorze rat') + '. Ustawa nie podaje maksymalnej liczby rat, więc proponuj wartość, którą potrafisz uzasadnić.') + \
    H2('Po złożeniu wniosku', 'po-zlozeniu') + \
    UL(['Zachowaj kopię pisma i dowód nadania. Trzymaj się rat, które UFG przyzna – ich pominięcie może skończyć się egzekucją.', 'Wniosek o ulgę nie jest wymieniony wśród sposobów, które zapobiegają wymagalności opłaty (art. 90 ust. 4), więc nie czekaj z nim do ostatniego dnia. O terminach i skutkach po terminie przeczytasz w poradniku ' + A('/raty-kary-ufg', 'Kara UFG – termin, płatność, egzekucja') + '.', 'Jeśli UFG odmówi lub przyzna mniej, niż prosiłeś, rozważ umorzenie w części – zobacz ' + A('/umorzenie-kary-ufg', 'umorzenie kary UFG') + '.']) + \
    CTA + faq_html(faq) + related('wniosek-o-raty-ufg') + sources((0,))
OUT['wniosek-o-raty-ufg.html'] = page('/wniosek-o-raty-ufg', 'Wniosek do UFG o raty – jak napisać, co dołączyć',
    'Jak napisać wniosek do UFG o rozłożenie kary za brak OC na raty lub odroczenie: elementy pisma, przykładowe sformułowania, załączniki i dobór liczby rat.',
    'Wniosek do UFG o raty – jak go napisać i co dołączyć', body, [HOME, ('Wniosek o raty', '/wniosek-o-raty-ufg')], 'article', faq)

# ================================================================ 5. UMORZENIE
faq = [
    ('Kiedy UFG może umorzyć karę za brak OC?', 'W uzasadnionych przypadkach, kierując się przede wszystkim wyjątkowo trudną sytuacją materialną i majątkową zobowiązanego, a także jego sytuacją życiową – wtedy UFG może umorzyć opłatę w całości lub w części albo udzielić ulgi w spłacie (art. 94 ust. 1 ustawy).'),
    ('Czy umorzenie kary UFG przysługuje z automatu?', 'Nie. Przepis mówi, że UFG „może” umorzyć opłatę – to decyzja uznaniowa, którą trzeba uzasadnić i udokumentować. Tryb postępowania określa statut UFG (art. 94 ust. 2).'),
    ('Jakie dokumenty dołączyć do wniosku o umorzenie?', 'Zaświadczenia o dochodach wszystkich osób w gospodarstwie, wyciągi z rachunku, rachunki za stałe wydatki, dokumenty o zadłużeniu, o niepełnosprawności, chorobie lub bezrobociu oraz o osobach na utrzymaniu. Do każdej okoliczności z uzasadnienia dołącz dokument.'),
    ('Czym różni się umorzenie od odwołania od wezwania?', 'Odwołanie kwestionuje samą opłatę (miałeś OC, sprzedałeś auto, błędny okres lub kategoria) i opiera się na art. 90 ust. 1 i 3. Umorzenie zakłada, że opłata jest należna, ale jej ściągnięcie byłoby wyjątkowo trudne (art. 94).'),
]
body = ANS('Umorzenie kary UFG to wyjątek z <strong>art. 94 ust. 1</strong> ustawy: UFG <em>może</em> umorzyć opłatę w całości lub w części, gdy uzasadnia to wyjątkowo trudna sytuacja materialna, majątkowa i życiowa. To decyzja uznaniowa – potrzebujesz konkretnych liczb i dokumentów. Jeśli kwestionujesz samą opłatę, zacznij od <a class="underline underline-offset-2" href="/odwolanie-od-kary-ufg">odwołania</a>.') + \
    H2('Na czym polega umorzenie', 'istota') + \
    P('Art. 94 ust. 1 ustawy pozwala UFG, w uzasadnionych przypadkach, <strong>umorzyć opłatę w całości lub w części albo udzielić ulgi w jej spłacie</strong>. Ustawa wskazuje trzy kryteria: wyjątkowo trudną sytuację materialną, majątkową i życiową zobowiązanego. Szczegółowy tryb ustala statut UFG (art. 94 ust. 2). Umorzenie różni się od rat: raty rozkładają dług, a umorzenie go zmniejsza lub znosi.') + \
    H2('Co pokazać we wniosku: liczby', 'liczby') + \
    UL(['<strong>Dochody netto</strong> wszystkich osób w gospodarstwie domowym i liczba osób.', '<strong>Stałe wydatki:</strong> czynsz lub rata za mieszkanie, media, żywność, leki i leczenie, kredyty, alimenty, dojazdy.', '<strong>Majątek i zadłużenie:</strong> oszczędności, nieruchomości, pojazdy, łączny dług, ewentualna egzekucja komornicza.', '<strong>Okoliczności życiowe:</strong> bezrobocie, niepełnosprawność, choroba, samotne wychowywanie dzieci, opieka nad osobą niesamodzielną, zdarzenie losowe.']) + \
    EX('Przykład zestawienia budżetu', 'Rodzina 3-osobowa: dochód netto 4200 zł (praca) + 1600 zł (świadczenia) = 5800 zł, czyli 1933,33 zł na osobę. Stałe wydatki: czynsz 1800 zł, media 600 zł, żywność 1500 zł = 3900 zł. Nadwyżka: 1900 zł miesięcznie. Kara 9610 zł to ok. 1,7 miesięcznego dochodu rodziny. Takie zestawienie pokazuje UFG, ile realnie zostaje do dyspozycji.') + \
    P('Dla orientacji: kryterium dochodowe uprawniające do świadczeń z pomocy społecznej wynosi od 1 stycznia 2025 r. <strong>1010 zł</strong> dla osoby samotnie gospodarującej i <strong>823 zł</strong> na osobę w rodzinie (Dz.U. 2024 poz. 1044). To nie jest próg UFG ani warunek umorzenia – odniesienie pokazuje jedynie, jak Twój dochód wypada na tle urzędowego kryterium ubóstwa. Budżet i takie porównanie wyliczy ' + A('/#wniosek', 'kreator wniosku') + ' (ścieżka B).') + \
    H2('Wniosek główny i ewentualny', 'wniosek') + \
    P('W jednym piśmie możesz wnosić o umorzenie w całości, a <em>ewentualnie</em> – jeśli UFG tego nie uwzględni – o umorzenie w części albo o rozłożenie opłaty na raty (art. 94 ust. 1 pozwala na każdą z tych form). Dzięki temu jedna decyzja pokrywa kilka scenariuszy. Przy umorzeniu w części wskaż kwotę, którą jesteś w stanie zapłacić, i uzasadnij ją budżetem.') + \
    H2('Kiedy to nie umorzenie, tylko odwołanie', 'odwolanie') + \
    P('Opłata nie jest należna, jeśli w roku kontroli spełniłeś obowiązek OC albo nie ciążył on na Tobie – wtedy przedstawiasz dokumenty w terminie 30 dni (art. 90 ust. 1 i 3), a opłaty się nie pobiera. Typowe sytuacje:') + \
    UL(['<strong>Miałeś ważną polisę</strong> w spornym okresie (np. u innego ubezpieczyciela) – dołącz polisę i zaświadczenie o okresie ochrony.', '<strong>Sprzedałeś samochód</strong> przed okresem z wezwania – dołącz umowę sprzedaży. Pamiętaj, że przy zbyciu umowa OC przechodzi na nabywcę i kończy się z upływem okresu, na który ją zawarto, chyba że nabywca ją wypowie (art. 31 ust. 1).', '<strong>Pojazd zezłomowano lub wyrejestrowano</strong> – dołącz zaświadczenie o demontażu i decyzję o wyrejestrowaniu.', '<strong>Kategoria pojazdu lub okres są błędne</strong> – UFG przypisuje kategorię według prawa o ruchu drogowym (art. 88 ust. 6); dołącz dowód rejestracyjny i polisy.']) + \
    P('Więcej o dokumentach i krokach: ' + A('/odwolanie-od-kary-ufg', 'Jak odwołać się od kary UFG') + '.') + \
    H2('Czego unikać', 'bledy') + \
    UL(['Nie wpisuj nieprawdziwych danych – oświadczenie o sytuacji majątkowej składasz pod własnym nazwiskiem.', 'Nie czekaj z wnioskiem do końca terminu: wniosek o ulgę nie jest wśród sposobów, które zapobiegają wymagalności opłaty (art. 90 ust. 4).', 'Nie licz na umorzenie „z automatu” – przepis jest fakultatywny. Przygotuj plan B: raty.']) + \
    CTA + faq_html(faq) + related('umorzenie-kary-ufg') + sources((0,), (SRC_SOCIAL,))
OUT['umorzenie-kary-ufg.html'] = page('/umorzenie-kary-ufg', 'Umorzenie kary UFG – kiedy możliwe i jak o nie prosić',
    'Umorzenie opłaty UFG za brak OC (art. 94): na czym polega, jakie dochody i wydatki udokumentować oraz czym różni się od odwołania od wezwania do zapłaty.',
    'Umorzenie kary UFG – kiedy jest możliwe i jak o nie wnioskować', body, [HOME, ('Umorzenie kary UFG', '/umorzenie-kary-ufg')], 'article', faq)

# ================================================================ 6. ODWOŁANIE
faq = [
    ('Jak odwołać się od wezwania UFG do zapłaty za brak OC?', 'W terminie 30 dni od doręczenia wezwania przedstaw UFG dokumenty potwierdzające, że w roku kontroli obowiązek OC był spełniony, albo wykaż, że obowiązek nie istniał (art. 90 ust. 1). Wtedy opłaty się nie pobiera (art. 90 ust. 3).'),
    ('Czy mogę pójść do sądu w sprawie kary UFG?', 'Ustalenia spełnienia lub nieistnienia obowiązku ubezpieczenia można dochodzić przed sądem powszechnym (art. 10 ust. 2 ustawy). Wniesienie powództwa jest jedną z dróg, by opłata nie stała się wymagalna (art. 90 ust. 4). Sąd rozstrzyga o obowiązku ubezpieczenia, a nie o łagodzeniu kary z powodów życiowych.'),
    ('Sprzedałem samochód – czy muszę płacić karę UFG?', 'Jeśli przerwa przypada na okres po zbyciu, obowiązek OC spoczywał już na nabywcy. Dołącz umowę sprzedaży. Przy zbyciu umowa OC przechodzi na nabywcę i kończy się z upływem okresu, na który ją zawarto, chyba że nabywca ją wypowie (art. 31 ust. 1).'),
    ('Co jeśli kara UFG została naliczona w złej kategorii pojazdu?', 'Przynależność pojazdu do kategorii ustala UFG według przepisów prawa o ruchu drogowym (art. 88 ust. 6). Dołącz dowód rejestracyjny i poproś o ponowne ustalenie kwoty zgodnie z właściwą kategorią.'),
    ('Czy odwołanie wydłuża termin zapłaty?', 'Ustawa nie przewiduje, że samo pismo wydłuża termin. Opłata nie staje się wymagalna, gdy w terminie udokumentujesz OC, wykażesz brak obowiązku albo wniesiesz powództwo (art. 90 ust. 4) – dlatego dokumenty powinny dotrzeć do UFG przed upływem 30 dni.'),
]
body = ANS('Od wezwania UFG „odwołujesz się”, przedstawiając <strong>w ciągu 30 dni od doręczenia</strong> dokumenty, że w roku kontroli miałeś ważne OC albo że obowiązek nie istniał (art. 90 ust. 1 i 3) – wtedy opłaty się nie pobiera. W sporze o sam obowiązek możesz też wnieść powództwo do sądu powszechnego (art. 10 ust. 2). Jeśli opłata jest należna, a Twoja sytuacja jest wyjątkowo trudna, zobacz <a class="underline underline-offset-2" href="/umorzenie-kary-ufg">umorzenie</a> lub <a class="underline underline-offset-2" href="/wniosek-o-raty-ufg">raty</a>.') + \
    H2('Kiedy odwołanie ma sens', 'kiedy') + \
    UL(['<strong>Miałeś OC</strong> w okresie z wezwania (np. w innym zakładzie ubezpieczeń) – dane mogły nie trafić do UFG.', '<strong>Sprzedałeś pojazd</strong> przed okresem przerwy – obowiązek OC spoczywał już na nabywcy.', '<strong>Pojazd skradziono, zezłomowano lub wyrejestrowano</strong> przed okresem z wezwania.', '<strong>Okres przerwy jest błędny</strong> – np. pomylono daty polis; od okresu zależy przedział 20% / 50% / 100%.', '<strong>Kategoria pojazdu jest błędna</strong> – od niej zależy mnożnik (2 ×, 3 × albo ⅓ płacy minimalnej; art. 88 ust. 2 i 6).']) + \
    P('Jeśli przerwa naprawdę była, a żadna z tych sytuacji nie zachodzi, odwołanie raczej nie pomoże. Rozważ wtedy <a class="underline underline-offset-2" href="/wniosek-o-raty-ufg">raty</a> albo <a class="underline underline-offset-2" href="/umorzenie-kary-ufg">umorzenie</a>.') + \
    H2('Jakie dokumenty dołączyć', 'dokumenty') + \
    UL(['<strong>Ciągłość OC:</strong> kopia polisy z okresem z wezwania, zaświadczenie ubezpieczyciela o okresie ochrony, potwierdzenie zapłaty składki.', '<strong>Sprzedaż:</strong> umowa sprzedaży, potwierdzenie zawiadomienia ubezpieczyciela i zgłoszenia zbycia w wydziale komunikacji.', '<strong>Kradzież:</strong> zaświadczenie Policji o zgłoszeniu kradzieży i decyzja o wyrejestrowaniu.', '<strong>Demontaż:</strong> zaświadczenie o demontażu pojazdu i decyzja o wyrejestrowaniu.', '<strong>Czasowe wycofanie z ruchu:</strong> decyzja organu rejestrującego.', '<strong>Błąd kategorii:</strong> kopia dowodu rejestracyjnego.']) + \
    H2('Kroki: jak złożyć odwołanie', 'kroki') + \
    OL(['Sprawdź datę doręczenia wezwania i policz 30 dni (' + A('/#kalkulator', 'kalkulator') + ' pokaże termin).', 'Zbierz dokumenty i zrób ich kopie.', 'Napisz pismo do Zarządu UFG: sygnatura sprawy, wyjaśnienie, wniosek o uznanie, że obowiązek był spełniony lub nie istniał (albo o korektę kwoty), lista załączników. Gotowy wzór przygotujesz w ' + A('/#wniosek', 'kreatorze wniosku') + ' – ścieżka C.', 'Wyślij pismo sposobem wskazanym w wezwaniu (przy liście – polecony, z dowodem nadania). Zachowaj kopię całości.']) + \
    EX('Przykład: sprzedaż auta przed przerwą', 'Wezwanie dotyczy okresu 1–20 marca 2026 r. Auto sprzedałeś 20 lutego 2026 r. Dołączasz umowę sprzedaży z datą 20 lutego oraz potwierdzenia zawiadomienia ubezpieczyciela i wydziału komunikacji. W piśmie wskazujesz, że w okresie z wezwania nie byłeś posiadaczem pojazdu, więc obowiązek OC Cię nie dotyczył (art. 90 ust. 1 – „wykazanie nieistnienia obowiązku”).') + \
    H2('Sąd powszechny: powództwo o ustalenie', 'sad') + \
    P('Art. 10 ust. 2 ustawy pozwala dochodzić ustalenia spełnienia lub nieistnienia obowiązku ubezpieczenia przed sądem powszechnym. Wniesienie powództwa w terminie jest jedną z dróg, by opłata nie stała się wymagalna (art. 90 ust. 4). Pamiętaj, że sąd rozstrzyga o obowiązku ubezpieczenia – nie obniża opłaty z powodu Twojej sytuacji życiowej (od tego jest art. 94). W skomplikowanej sprawie skorzystaj z pomocy adwokata, radcy prawnego albo punktu nieodpłatnej pomocy prawnej.') + \
    H2('Odwołanie czy umorzenie – co najpierw', 'kolejnosc') + \
    P('Jeśli kwestionujesz samą opłatę, zacznij od dokumentów z art. 90. Wniosek o ulgę zakłada, że opłata jest należna, więc może zostać odczytany jako jej uznanie. Kwoty i wzór obliczenia sprawdzisz w poradniku ' + A('/kara-ufg-2026', 'Kara UFG 2026') + '.') + \
    CTA + faq_html(faq) + related('odwolanie-od-kary-ufg') + sources((0,))
OUT['odwolanie-od-kary-ufg.html'] = page('/odwolanie-od-kary-ufg', 'Jak odwołać się od kary UFG – dokumenty, termin, sąd',
    'Jak zakwestionować wezwanie UFG do zapłaty za brak OC: gdy miałeś polisę, sprzedałeś auto lub UFG pomylił okres albo kategorię. Dokumenty, termin 30 dni, sąd.',
    'Jak odwołać się od kary UFG – dokumenty, termin 30 dni i sąd', body, [HOME, ('Odwołanie od kary UFG', '/odwolanie-od-kary-ufg')], 'article', faq, '2026-12-13')

# ================================================================ KONTAKT (bez telefonu)
body = H2('O serwisie', 'o-serwisie') + \
    P(f'karaufg.pl to <strong>niezależny</strong> serwis informacyjny z kalkulatorem opłaty za brak obowiązkowego OC i kreatorem pism do UFG. Serwis prowadzi <strong>{SELLER}</strong>, {SELLER_ADDR}. Nie jesteśmy Ubezpieczeniowym Funduszem Gwarancyjnym, zakładem ubezpieczeń ani instytucją państwową i nie mamy dostępu do Twojej sprawy w UFG.') + \
    P('Kalkulator liczy kwoty według art. 88 ustawy o ubezpieczeniach obowiązkowych i płacy minimalnej na dany rok. Liczby prawne sprawdzamy w aktach opublikowanych na eli.gov.pl i podajemy je ze źródłem oraz datą. <strong>To nie jest porada prawna.</strong> Wiążąca jest kwota i treść wezwania UFG. W skomplikowanej sprawie skorzystaj z pomocy adwokata, radcy prawnego lub punktu nieodpłatnej pomocy prawnej.') + \
    P('Dane wpisane do kalkulatora i kreatora zostają w Twojej przeglądarce – nie wysyłamy ich na serwer. Szczegóły: ' + A('/polityka-prywatnosci', 'Prywatność i cookies') + '; zasady zakupu pliku PDF: ' + A('/regulamin', 'Regulamin') + '.') + \
    H2('Kontakt', 'kontakt') + \
    P(f'E-mail: <a class="underline underline-offset-2" href="mailto:{EMAIL}">{EMAIL}</a>. W sprawie zakupionego pliku PDF podaj adres e-mail użyty przy płatności. W sprawie samego wezwania kontaktuj się z UFG – dane są na wezwaniu.') + \
    H2('Reklama i współpraca', 'reklama') + \
    P(f'Jesteś agentem ubezpieczeniowym, porównywarką OC albo kancelarią? Na karaufg.pl trafiają kierowcy, którzy właśnie dostali wezwanie z UFG lub nie mają OC. Napisz na <a class="underline underline-offset-2" href="mailto:{EMAIL}">{EMAIL}</a> – przedstawimy możliwości reklamy. Reklamy na stronie są oznaczone słowem „Reklama”.') + \
    H2('Poradniki', 'poradniki') + UL([A('/' + s, html.escape(n)) for s, n in GUIDES]) + sources((0, 1, 2))
OUT['kontakt.html'] = page('/kontakt', 'O serwisie i kontakt – karaufg.pl, kalkulator kary UFG',
    'O serwisie karaufg.pl: kto go prowadzi, kontakt e-mail, reklama i współpraca. Niezależny serwis – to nie jest strona UFG ani porada prawna.',
    'O serwisie i kontakt', body, [HOME, ('O serwisie i kontakt', '/kontakt')])

# ================================================================ POLITYKA PRYWATNOŚCI
body = P(f'Administratorem danych jest {SELLER}, {SELLER_ADDR}, e-mail: <a class="underline underline-offset-2" href="mailto:{EMAIL}">{EMAIL}</a>.') + \
    P('<strong>Czat i asystent głosowy AI.</strong> Na stronie działa czat tekstowy i głosowy AiWebLifting (aiweblifting.com). Odpowiada sztuczna inteligencja, nie człowiek, i może się mylić. Skrypt czatu ładuje się z serwera aiweblifting.com, który otrzymuje techniczne dane połączenia (np. adres IP). Czat może otrzymać adres i tytuł strony, tekst widoczny na stronie (do ok. 5000 znaków) oraz to, co napiszesz lub powiesz w czacie. Formularze i kalkulatory same nie wysyłają wpisanych danych, ale dane wyświetlone na ekranie (np. w wyniku lub podglądzie dokumentu) mogą trafić do czatu – to wyjątek od zapewnień, że dane zostają tylko w przeglądarce. Mikrofon działa tylko po Twojej zgodzie w przeglądarce. Czat zapisuje ustawienia i ostatnie wiadomości w pamięci przeglądarki (localStorage), od 30 minut do ok. 14 dni. Nie podawaj w czacie numeru PESEL, danych o zdrowiu, numerów kont ani haseł. Podstawa: art. 6 ust. 1 lit. f RODO (odpowiadanie na pytania użytkowników).') + \
    H2('Dane w kalkulatorze i kreatorze', 'formularze') + \
    P('Dane wpisywane do kalkulatora i kreatora wniosku (w tym PESEL) są przetwarzane <strong>wyłącznie w Twojej przeglądarce</strong> i nie są wysyłane na nasz serwer. Plik PDF powstaje na Twoim urządzeniu. Formularz jest przechowywany tylko w pamięci bieżącej karty (sessionStorage) i znika po jej zamknięciu albo po kliknięciu „Wyczyść moje dane”.') + \
    H2('Płatności', 'platnosci') + \
    P('Płatność BLIK obsługuje Stripe, który przetwarza dane płatnicze jako odrębny administrator. Otrzymujemy od Stripe dane transakcji (np. adres e-mail, kwotę, identyfikator płatności) w celu wykonania umowy (art. 6 ust. 1 lit. b RODO) i obowiązków podatkowych (art. 6 ust. 1 lit. c RODO). Po powrocie ze strony płatności nasz serwer (funkcja /api/verify) odpytuje Stripe o status zamówienia, aby odblokować plik. W pamięci przeglądarki (localStorage) zapisujemy tylko losowy identyfikator zamówienia i identyfikator płatności – bez danych osobowych – aby umożliwić ponowne pobranie opłaconego pliku przez 30 dni.') + \
    H2('Pliki cookies i statystyki', 'cookies') + \
    P('Serwis karaufg.pl <strong>nie ustawia własnych plików cookies</strong> i nie używa pikseli reklamowych. Do anonimowych statystyk odwiedzin może działać Cloudflare Web Analytics, które według dostawcy nie używa plików cookies i nie śledzi użytkowników między witrynami. Dostawca hostingu i sieci dostarczania treści (Cloudflare) rejestruje techniczne dane połączeń, np. adres IP, w celu zapewnienia bezpieczeństwa i działania serwisu (art. 6 ust. 1 lit. f RODO).') + \
    H2('Reklamy i linki partnerskie', 'partnerzy') + \
    P('Pod wynikiem kalkulatora mogą pojawić się dwa banery oznaczone „Reklama”: porównywarki ubezpieczeń Rankomat oraz Ominimo (ubezpieczenie OC online). Obraz banera Rankomat jest pobierany z serwerów Rankomat (partner.rankomat.pl). Obraz banera Ominimo jest pobierany z serwerów sieci afiliacyjnej Awin (www.awin1.com i a1.awin1.com). Pobierając obraz, partner lub Awin może otrzymać Twój adres IP, dane przeglądarki i informację o stronie, z której przychodzisz, oraz może zapisać pliki cookies. Po kliknięciu banera Awin może zapisać Twój adres IP i ustawić pliki cookies, aby przypisać ewentualny zakup do naszego serwisu (znacznik „clickref=karaufg”), a następnie przekierowuje Cię na stronę Ominimo (ominimo.pl); baner Rankomat prowadzi na stronę partnera Rankomat. Awin, Ominimo i Rankomat są odrębnymi administratorami danych – zasady ich przetwarzania opisują ich własne polityki prywatności. Jeśli coś kupisz przez link partnerski, możemy otrzymać prowizję – bez dodatkowych kosztów dla Ciebie. Nie obiecujemy oszczędności: cena i warunki polisy zależą od ubezpieczyciela.') + \
    H2('Twoje prawa', 'prawa') + \
    P('Masz prawo dostępu do danych, ich sprostowania, usunięcia, ograniczenia przetwarzania, przenoszenia, sprzeciwu oraz prawo skargi do Prezesa Urzędu Ochrony Danych Osobowych. Kontakt w sprawach danych: ' + f'<a class="underline underline-offset-2" href="mailto:{EMAIL}">{EMAIL}</a>.')
OUT['polityka-prywatnosci.html'] = page('/polityka-prywatnosci', 'Polityka prywatności i cookies – karaufg.pl, kara UFG',
    'Polityka prywatności karaufg.pl: dane z kalkulatora zostają w przeglądarce, płatność Stripe, banery Rankomat i Ominimo (Awin), Cloudflare, prawa RODO.',
    'Polityka prywatności i cookies', body, [HOME, ('Prywatność i cookies', '/polityka-prywatnosci')])

# ================================================================ REGULAMIN (poza stroną główną)
body = P(f'<strong>§ 1. Usługodawca.</strong> Serwis dostępny pod adresem karaufg.pl prowadzi {SELLER}, {SELLER_ADDR}, e-mail: <a class="underline underline-offset-2" href="mailto:{EMAIL}">{EMAIL}</a> („Usługodawca”). Serwis nie jest powiązany z Ubezpieczeniowym Funduszem Gwarancyjnym.') + \
    P(f'<strong>§ 2. Usługi.</strong> 1. Bezpłatnie: kalkulator opłaty za brak OC, symulator rat, poradniki i podgląd pisma. 2. Odpłatnie: wygenerowanie pliku PDF pisma do UFG (wniosek o raty lub odroczenie, wniosek o umorzenie albo odwołanie od wezwania) na podstawie danych wprowadzonych przez Użytkownika, w cenie {PRICE} brutto. 3. Serwis ma charakter informacyjny i nie stanowi porady prawnej. Usługodawca nie gwarantuje określonego rozstrzygnięcia UFG; za treść danych wprowadzonych do pisma odpowiada Użytkownik.') + \
    P('<strong>§ 3. Wymagania techniczne.</strong> Urządzenie z dostępem do internetu, aktualna przeglądarka z włączoną obsługą JavaScript i możliwość zapisu plików PDF.') + \
    P('<strong>§ 4. Zawarcie umowy i płatność.</strong> Umowa o dostarczenie treści cyfrowej zostaje zawarta z chwilą złożenia zamówienia przyciskiem „Zamawiam z obowiązkiem zapłaty”. Płatności BLIK obsługuje zewnętrzny operator płatności (Stripe). Treść cyfrowa jest dostarczana niezwłocznie po potwierdzeniu płatności – przez udostępnienie pobrania pliku PDF w przeglądarce Użytkownika; dostęp do ponownego pobierania trwa 30 dni w tej samej przeglądarce, w której złożono zamówienie.') + \
    P('<strong>§ 5. Odstąpienie od umowy.</strong> Konsumentowi przysługuje prawo odstąpienia od umowy w terminie 14 dni. Prawo to nie przysługuje, jeżeli dostarczanie treści cyfrowej rozpoczęło się za wyraźną i uprzednią zgodą konsumenta, który został poinformowany przed rozpoczęciem świadczenia, że po jego spełnieniu utraci prawo odstąpienia od umowy, i przyjął to do wiadomości, a Usługodawca przekazał potwierdzenie zawarcia umowy.') + \
    P('<strong>§ 6. Reklamacje.</strong> Reklamacje, w tym dotyczące zgodności treści cyfrowej z umową, można składać na adres e-mail Usługodawcy. Usługodawca odpowiada na reklamację w terminie 14 dni od jej otrzymania.') + \
    P('<strong>§ 7. Reklamy i linki partnerskie.</strong> Serwis może zawierać oznaczone słowem „Reklama” banery i linki partnerskie. Usługodawca może otrzymać prowizję za zakup dokonany przez taki link, bez dodatkowych kosztów dla Użytkownika. Usługodawca nie jest stroną umów zawieranych z partnerami.') + \
    P('<strong>§ 8. Postanowienia końcowe.</strong> Do umów stosuje się prawo polskie. Konsument może skorzystać z pozasądowych sposobów rozpatrywania sporów, m.in. z pomocy miejskiego lub powiatowego rzecznika konsumentów albo Inspekcji Handlowej. Zasady przetwarzania danych określa ' + A('/polityka-prywatnosci', 'Polityka prywatności') + '.')
OUT['regulamin.html'] = page('/regulamin', 'Regulamin serwisu karaufg.pl – zakup pliku PDF do UFG',
    'Regulamin karaufg.pl: usługi bezpłatne i płatne (PDF 14,99 zł), płatność BLIK, dostarczenie treści cyfrowej, odstąpienie od umowy, reklamacje i reklamy.',
    'Regulamin serwisu', body, [HOME, ('Regulamin', '/regulamin')])

# ================================================================ 404
body = ('<p class="mt-6 text-slate-700">Adres mógł się zmienić. Kalkulator kary UFG za brak OC jest na stronie głównej.</p>'
        '<div class="mt-8 flex flex-col sm:flex-row gap-3"><a href="/" class="btn-primary">Przejdź do kalkulatora kary UFG</a><a href="/kara-ufg-2026" class="btn-secondary">Stawki kary UFG 2026</a></div>')
OUT['404.html'] = page('/404', 'Nie znaleziono strony – karaufg.pl', 'Nie znaleziono strony.', 'Nie znaleźliśmy tej strony (błąd 404)', body, robots='noindex')

for name, s in OUT.items():
    with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as f:
        f.write(s)
    words = len(re.sub(r'<[^>]+>', ' ', s.split('<main', 1)[1].split('</main>')[0]).split())
    print(f'{name}: {words} słów')
