/* Atlas da Terra-média — funciona offline e abre na hora.
   Cópia guardada primeiro (como um no-break): o Atlas abre direto do celular,
   sem esperar a internet. A versão nova é baixada por trás, só quando a página
   avisa que o versao.json mudou; quando termina, a página mostra
   "Versão nova pronta" e um toque troca. Sem cópia guardada (primeiro acesso),
   baixa da internet como antes. */
const CACHE = 'atlas-v3';
const PAGINA = './index.html';
const FILES = [PAGINA, './manifest.webmanifest', './icon-192.png', './icon-512.png', './icon-maskable-512.png', './apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

/* baixa da internet e guarda; só guarda se veio inteiro e sem erro */
async function baixarEGuardar(req, chave) {
  const res = await fetch(req, { cache: 'no-cache' });
  if (res && res.ok && res.type === 'basic') {
    const c = await caches.open(CACHE);
    await c.put(chave || req, res.clone());
  }
  return res;
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin || url.pathname.endsWith('versao.json')) return;
  const ehPagina = req.mode === 'navigate' || url.pathname.endsWith('/index.html');
  if (ehPagina) {
    /* qualquer endereço do Atlas (com ?v=, #ficha etc.) abre a mesma página guardada */
    e.respondWith(caches.match(PAGINA).then(r => r || baixarEGuardar(new Request(PAGINA), PAGINA)));
    return;
  }
  e.respondWith(caches.match(req).then(r => r || baixarEGuardar(req)));
});

/* a página pede a versão nova quando o versao.json mudou */
self.addEventListener('message', e => {
  const d = e.data || {};
  if (d.tipo !== 'baixar-versao') return;
  const avisar = msg => self.clients.matchAll({ includeUncontrolled: true }).then(cs => cs.forEach(c => c.postMessage(msg)));
  e.waitUntil((async () => {
    try {
      const res = await fetch(new Request(PAGINA, { cache: 'reload' }));
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const texto = await res.clone().text();
      /* confere que veio a versão anunciada e o arquivo inteiro */
      if (d.versao && !texto.includes("window.ATLAS_VERSAO='" + d.versao + "'")) throw new Error('versão diferente da anunciada');
      if (!/<\/html>\s*$/.test(texto)) throw new Error('arquivo incompleto');
      const c = await caches.open(CACHE);
      await c.put(PAGINA, res);
      await avisar({ tipo: 'versao-pronta', versao: d.versao });
    } catch (err) {
      await avisar({ tipo: 'versao-falhou', erro: String(err) });
    }
  })());
});
