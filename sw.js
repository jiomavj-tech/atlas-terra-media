/* Atlas da Terra-média — funciona offline e abre na hora.
   Cópia guardada primeiro (como um no-break): o Atlas abre direto do celular,
   sem esperar a internet. A versão nova é baixada por trás, só quando a página
   avisa que o versao.json mudou; quando termina, a página mostra
   "Versão nova pronta" e um toque troca. Sem cópia guardada (primeiro acesso),
   baixa da internet como antes.
   Os retratos ficam em imagens/retratos/ (fora do index.html, desde a etapa 5).
   As texturas em resolução dobrada dos lugares do mapa 3D ficam em imagens/relevo/ (desde a 12.58).
   Eles são guardados junto com a página: a lista sai do próprio index.html,
   então o Atlas continua abrindo inteiro sem internet. */
const CACHE = 'atlas-v3';
const PAGINA = './index.html';
const FILES = [PAGINA, './manifest.webmanifest', './icon-192.png', './icon-512.png', './icon-maskable-512.png', './apple-touch-icon.png'];

/* endereços das imagens que a página usa (os nomes levam a impressão digital da imagem) */
function imagensDa(texto) {
  return [...new Set(texto.match(/imagens\/(?:retratos|relevo)\/[A-Za-z0-9._-]+\.(?:webp|png)/g) || [])].map(u => './' + u);
}

/* guarda as imagens que faltam; com apagar=true, tira as que a página não usa mais */
async function guardarImagens(texto, apagar) {
  const c = await caches.open(CACHE);
  const lista = imagensDa(texto);
  const faltam = [];
  for (const u of lista) if (!(await c.match(u))) faltam.push(u);
  let falhas = 0;
  for (let i = 0; i < faltam.length; i += 6) {
    await Promise.all(faltam.slice(i, i + 6).map(async u => {
      try {
        const r = await fetch(new Request(u, { cache: 'reload' }));
        if (r.ok && r.type === 'basic') await c.put(u, r); else falhas++;
      } catch (err) { falhas++; }
    }));
  }
  if (apagar) {
    const usadas = new Set(lista.map(u => new URL(u, self.location.href).href));
    for (const req of await c.keys()) if (req.url.includes('/imagens/') && !usadas.has(req.url)) await c.delete(req);
  }
  return falhas;
}

/* confere se todas as imagens da página guardada estão no celular (uma vez por abertura do Atlas) */
let conferindo = null;
function completarImagens() {
  if (!conferindo) conferindo = caches.match(PAGINA).then(r => r ? r.text() : '').then(t => t ? guardarImagens(t, true) : 0)
    .catch(() => 1).then(f => { if (f) conferindo = null; });
  return conferindo;
}

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))
    .then(() => caches.match(PAGINA)).then(r => r.text()).then(t => guardarImagens(t, false)).then(() => self.skipWaiting()));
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
    e.waitUntil(completarImagens());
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
      /* antes de avisar, guarda as imagens novas que a versão nova usa */
      if (await guardarImagens(texto, false)) throw new Error('imagens incompletas');
      const c = await caches.open(CACHE);
      await c.put(PAGINA, res);
      conferindo = null;
      await avisar({ tipo: 'versao-pronta', versao: d.versao });
    } catch (err) {
      await avisar({ tipo: 'versao-falhou', erro: String(err) });
    }
  })());
});
