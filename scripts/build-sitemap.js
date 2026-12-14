// Generuje public/sitemap.xml ze wszystkich stron HTML do indeksowania (bez noindex, bez 404).
// lastmod = data ostatniego commita pliku w git (lub data modyfikacji pliku, jeśli plik nie jest jeszcze w git).
// Użycie: npm run build (lub npm run build:sitemap)
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const SITE = 'https://karaufg.pl';
const PUB = path.join(__dirname, '..', 'public');
const pages = fs.readdirSync(PUB).filter(f => f.endsWith('.html') && f !== '404.html').sort((a, b) => (a === 'index.html' ? -1 : b === 'index.html' ? 1 : a.localeCompare(b)));
const urls = [];
for (const f of pages) {
  const html = fs.readFileSync(path.join(PUB, f), 'utf8');
  if (/<meta name="robots" content="[^"]*noindex/i.test(html)) continue;
  const canonical = (html.match(/<link rel="canonical" href="([^"]+)"/) || [])[1];
  if (!canonical || !canonical.startsWith(SITE)) throw new Error(`Brak kanonicznego adresu https://karaufg.pl w ${f}`);
  let lastmod = '';
  try {
    const dirty = execFileSync('git', ['status', '--porcelain', '--', path.join(PUB, f)]).toString().trim();
    if (!dirty) lastmod = execFileSync('git', ['log', '-1', '--format=%cs', '--', path.join(PUB, f)]).toString().trim();
  } catch (e) { /* brak git */ }
  if (!lastmod) lastmod = fs.statSync(path.join(PUB, f)).mtime.toISOString().slice(0, 10);
  urls.push(`  <url>\n    <loc>${canonical}</loc>\n    <lastmod>${lastmod}</lastmod>\n  </url>`);
}
fs.writeFileSync(path.join(PUB, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`);
console.log(`sitemap.xml: ${urls.length} adresów`);
