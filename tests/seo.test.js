// Testy statyczne SEO / treści (bez przeglądarki): node tests/seo.test.js
const fs = require('fs');
const path = require('path');
const PUB = path.join(__dirname, '..', 'public');
const SITE = 'https://karaufg.pl';
let failures = 0;
const check = (name, cond, extra) => { if (cond) console.log('  PASS', name); else { failures++; console.log('  FAIL', name, extra !== undefined ? JSON.stringify(extra).slice(0, 400) : ''); } };
const decode = s => s.replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/&#x27;|&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>');
const pages = fs.readdirSync(PUB).filter(f => f.endsWith('.html'));
const indexable = pages.filter(f => !/<meta name="robots" content="[^"]*noindex/i.test(fs.readFileSync(path.join(PUB, f), 'utf8')));
const sitemap = fs.readFileSync(path.join(PUB, 'sitemap.xml'), 'utf8');

console.log('SEO (static)');
for (const f of pages) {
  const h = fs.readFileSync(path.join(PUB, f), 'utf8');
  const title = decode((h.match(/<title>(.*?)<\/title>/s) || [])[1] || '');
  const desc = decode((h.match(/<meta name="description" content="(.*?)">/s) || [])[1] || '');
  const h1 = (h.match(/<h1[\s>]/g) || []).length;
  check(`${f}: title ≤ 60 (${title.length})`, title.length > 0 && title.length <= 60, title);
  check(`${f}: exactly one H1`, h1 === 1, h1);
  if (indexable.includes(f)) {
    check(`${f}: meta description 120–158 (${desc.length})`, desc.length >= 120 && desc.length <= 158, desc);
    check(`${f}: canonical`, new RegExp(`<link rel="canonical" href="${SITE}`).test(h));
    const blocks = [...h.matchAll(/<script type="application\/ld\+json">\s*(.*?)\s*<\/script>/gs)].map(m => m[1]);
    let ok = blocks.length > 0, types = [];
    try { for (const b of blocks) { const j = JSON.parse(b); types.push(...(j['@graph'] || [j]).map(x => x['@type'])); } } catch (e) { ok = false; }
    check(`${f}: JSON-LD parses`, ok, types);
    check(`${f}: no aggregateRating/Review`, !/aggregateRating|"Review"/.test(blocks.join('')));
    const faq = types.includes('FAQPage');
    if (faq) {
      const j = JSON.parse(blocks.find(b => b.includes('FAQPage')));
      const q = (j['@graph'] || [j]).find(x => x['@type'] === 'FAQPage').mainEntity;
      const vis = decode(h.replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ');
      check(`${f}: every FAQ answer is visible on the page`, q.every(e => vis.includes(e.acceptedAnswer.text.slice(0, 60).replace(/\s+/g, ' '))));
    }
    check(`${f}: in sitemap`, sitemap.includes(`<loc>${(h.match(/rel="canonical" href="([^"]+)"/) || [])[1]}</loc>`));
  }
  const vis = h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
  check(`${f}: no placeholder in square brackets`, !/\[[A-Za-zĄĘŁŃÓŚŹŻąęłńóśźż][^\]\n<]{2,40}\]/.test(vis.replace(/\[ {2,}\]/g, '')), (vis.match(/\[[A-Za-z][^\]\n<]{2,40}\]/) || [])[0]);
  check(`${f}: no empty or '#' href`, !/href=""|href="#"/.test(h));
  check(`${f}: no phone / WhatsApp / SMS`, !/579\s?139|wa\.me|whatsapp|sms:|tel:/i.test(h));
  check(`${f}: no "2025/2026" labels`, !/2025\/2026/.test(h));
}
check('sitemap lists exactly the indexable pages', (sitemap.match(/<loc>/g) || []).length === indexable.length, [indexable.length]);
check('homepage has no Regulamin dialog', !/<dialog id="dlgTerms"/.test(fs.readFileSync(path.join(PUB, 'index.html'), 'utf8')));
for (const slug of ['kara-ufg-2026', 'stawki-kary-ufg-2027', 'raty-kary-ufg', 'wniosek-o-raty-ufg', 'umorzenie-kary-ufg', 'odwolanie-od-kary-ufg', 'regulamin', 'polityka-prywatnosci', 'kontakt'])
  check(`homepage links to /${slug}`, fs.readFileSync(path.join(PUB, 'index.html'), 'utf8').includes(`href="/${slug}"`));
check('no /pulapka-przelomu-roku-oc page (claim not verified)', !fs.existsSync(path.join(PUB, 'pulapka-przelomu-roku-oc.html')));

const robots = fs.readFileSync(path.join(PUB, 'robots.txt'), 'utf8');
for (const b of ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Bingbot', 'Applebot'])
  check(`robots.txt allows ${b}`, new RegExp(`User-agent: ${b}\\nAllow: /\\n`).test(robots));
check('robots.txt: Disallow /api/ and Sitemap', /Disallow: \/api\//.test(robots) && /Sitemap: https:\/\/karaufg\.pl\/sitemap\.xml/.test(robots));
const headers = fs.readFileSync(path.join(PUB, '_headers'), 'utf8');
check('/llms.txt has X-Robots-Tag: noindex', /\/llms\.txt\n(  .*\n)*?  X-Robots-Tag: noindex/.test(headers));
check('CSP unchanged (awin + rankomat img, no unsafe-inline)', /img-src 'self' data: https:\/\/partner\.rankomat\.pl https:\/\/www\.awin1\.com https:\/\/a1\.awin1\.com/.test(headers) && !/unsafe-inline/.test(headers));
const cfg = fs.readFileSync(path.join(PUB, 'assets', 'config.js'), 'utf8');
check('payment link and price unchanged', cfg.includes('https://buy.stripe.com/cNi8wR1vt38xcvogjJ83C00') && /price:\s*14\.99/.test(cfg));
const idx = fs.readFileSync(path.join(PUB, 'index.html'), 'utf8');
const app = fs.readFileSync(path.join(PUB, 'assets', 'app.js'), 'utf8');
check('ads: exactly 2 affiliates in config, rel sponsored noopener, label Reklama', (cfg.match(/id: 'oc-[a-z]+'/g) || []).length === 2 && /sponsored noopener/.test(app) && /Reklama/.test(app));
const llms = fs.readFileSync(path.join(PUB, 'llms.txt'), 'utf8');
check('llms.txt states 4950 zł and no unverified 2027 fine table', /4950 zł/.test(llms) && !/9900|1 980|1980/.test(llms));
check('homepage has no unverified 2027 fines', !/9900 zł|9 900 zł|1980 zł/.test(idx));
console.log(failures ? `\n${failures} FAILED` : '\nALL SEO TESTS PASSED');
process.exit(failures ? 1 : 0);
