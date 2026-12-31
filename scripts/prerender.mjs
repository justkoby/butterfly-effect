// Runs after `vite build`. Writes one HTML file per page so each address is served
// with its own title, description, canonical, share image and structured data,
// plus 404.html for unknown addresses. Only the <head> is prerendered.
import fs from 'node:fs';
import path from 'node:path';
process.env.NODE_ENV = 'development'; // Vite's module loader emits the development JSX runtime
const { createServer } = await import('vite');

const BASE = 'https://butterflyeffectconcepts.com';
const OUT = path.resolve(process.argv[2] || 'dist');

// The few browser values components read during their first render.
globalThis.window = { innerWidth: 1280, innerHeight: 800, matchMedia: () => ({ matches: false }) };
globalThis.localStorage = { getItem: () => null };

const vite = await createServer({ server: { middlewareMode: true, hmr: false, ws: false }, appType: 'custom', logLevel: 'error' });
try {
  const { render, portfolioProjects } = await vite.ssrLoadModule('/src/entry-server.jsx');
  const template = fs.readFileSync(path.join(OUT, 'index.html'), 'utf8')
    .replace(/\s*<title>[\s\S]*?<\/title>/, '')
    .replace(/\s*<meta (?:name="(?:title|description|keywords|robots|twitter:[^"]*)"|property="og:[^"]*")[^>]*>/g, '')
    .replace(/\s*<link rel="canonical"[^>]*>/, '');

  const headFor = (url) => {
    const tags = render(url).match(/<title>[\s\S]*?<\/title>|<meta [^>]*>|<link rel="canonical"[^>]*>|<script id="route-schema"[\s\S]*?<\/script>/g) || [];
    return tags.map((tag) => `    ${tag}\n`).join('');
  };
  const write = (file, head) => {
    const target = path.join(OUT, file);
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.writeFileSync(target, template.replace('</head>', () => `${head}  </head>`));
  };

  const inSitemap = [...fs.readFileSync(path.join(OUT, 'sitemap.xml'), 'utf8').matchAll(/<loc>([^<]*)<\/loc>/g)].map((m) => new URL(m[1]).pathname);
  const pages = new Set([...inSitemap, ...portfolioProjects.map((p) => p.route || `/projects/${p.id}`)]);
  for (const page of pages) {
    const head = headFor(page);
    // Fails the build if a page is missing, redirects or names another address.
    if (!head.includes(`<link rel="canonical" href="${BASE}${page}"`)) throw new Error(`${page} has no canonical of its own`);
    write(page === '/' ? 'index.html' : `${page}.html`, head);
  }

  const notFound = headFor('/404');
  if (!notFound.includes('content="noindex"')) throw new Error('404 page must be noindex');
  write('404.html', notFound);

  // Projects that moved to /work need a redirect, or their old address is a 404.
  const { redirects } = JSON.parse(fs.readFileSync('vercel.json', 'utf8'));
  for (const p of portfolioProjects) {
    if (p.route && !redirects.some((r) => r.source.split(/[(|)]/).includes(p.id))) throw new Error(`vercel.json has no redirect for /projects/${p.id}`);
  }
  console.log(`Prerendered ${pages.size} pages and 404.html`);
} finally {
  await vite.close();
}
