const fs = require('fs');
const fsPromises = fs.promises;
const path = require('path');
const http = require('http');
const os = require('os');
const { exec } = require('child_process');

const PUBLIC_DIR = path.join(__dirname, 'public');
const PORT = parseInt(process.env.PORT || '3000', 10);
// 0.0.0.0 permite acessar tanto por 127.0.0.1 (este computador) quanto pelo IP da rede local (celular)
const HOST = process.env.HOST || '0.0.0.0';

const getLocalIPv4 = () => {
  const addresses = [];
  const interfaces = os.networkInterfaces();
  for (const name of Object.keys(interfaces)) {
    for (const net of interfaces[name] || []) {
      if (net.family === 'IPv4' && !net.internal && !net.address.startsWith('169.254.')) {
        addresses.push({ name, address: net.address });
      }
    }
  }
  return addresses;
};

// ----- Live reload (Server-Sent Events, zero dependências) -----
const clients = new Set();
let reloadTimer;

const broadcastReload = () => {
  clearTimeout(reloadTimer);
  reloadTimer = setTimeout(() => {
    const msg = 'data: {"type":"reload"}\n\n';
    for (const res of clients) {
      try { res.write(msg); } catch (_) {}
    }
  }, 150);
};

const recursiveWatcher = (dir, watchers) => {
  try {
    const watcher = fs.watch(dir, { recursive: false }, (eventType, filename) => {
      if (filename) broadcastReload();
    });
    watchers.push(watcher);
    const entries = fs.readdirSync(dir, { withFileTypes: true });
    for (const entry of entries) {
      if (entry.isDirectory() && entry.name !== 'node_modules') {
        recursiveWatcher(path.join(dir, entry.name), watchers);
      }
    }
  } catch (_) { /* diretório pode não existir mais */ }
};

const watchers = [];
recursiveWatcher(PUBLIC_DIR, watchers);

// ----- Utilidades -----
const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.jfif': 'image/jpeg',
  '.webp': 'image/webp',
  '.avif': 'image/avif',
  '.gif': 'image/gif',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.woff2': 'font/woff2'
};

const injectLiveReload = (html) => {
  const snippet = `<script>(function(){var es=new EventSource('/events');es.onmessage=function(e){try{var d=JSON.parse(e.data);if(d&&d.type==='reload'){window.location.reload()}}catch(_){}};es.onerror=function(){es.close()}})();</script>`;
  if (/<\/body>/i.test(html)) {
    return html.replace(/<\/body>/i, snippet + '</body>');
  }
  return html + snippet;
};

const readTitle = async (filePath) => {
  try {
    const content = await fsPromises.readFile(filePath, 'utf8');
    const m = content.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
    return m ? m[1].trim() : path.basename(filePath);
  } catch (_) {
    return path.basename(filePath);
  }
};

// Lista todas as páginas HTML públicas para o menu de visualização
const listHtmlPages = async (dir, base = '') => {
  const pages = [];
  const entries = await fsPromises.readdir(dir, { withFileTypes: true });
  for (const entry of entries) {
    if (entry.name === 'node_modules') continue;
    const full = path.join(dir, entry.name);
    const rel = base ? `${base}/${entry.name}` : entry.name;
    if (entry.isDirectory()) {
      pages.push(...await listHtmlPages(full, rel));
    } else if (entry.name.endsWith('.html')) {
      pages.push({ file: full, rel });
    }
  }
  pages.sort((a, b) => a.rel.localeCompare(b.rel));
  return pages;
};

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || HOST + ':' + PORT}`);

  // ---- Canal de live reload ----
  if (url.pathname === '/events') {
    res.writeHead(200, {
      'Content-Type': 'text/event-stream',
      'Cache-Control': 'no-cache',
      'Connection': 'keep-alive',
      'Access-Control-Allow-Origin': '*'
    });
    res.write(':ok\n\n');
    clients.add(res);
    req.on('close', () => { clients.delete(res); try { res.end(); } catch (_) {} });
    return;
  }

  // ---- Menu de visualização e teste em /dev ----
  if (url.pathname === '/dev' || url.pathname === '/dev/') {
    const pages = await listHtmlPages(PUBLIC_DIR);
    const itemsHtml = pages.map(p => {
      const href = p.rel === 'index.html' ? '/' : '/' + p.rel;
      return `
        <tr class="border-b border-gray-800">
          <td class="p-4 text-gray-400 text-sm font-mono truncate max-w-[200px]">${p.rel}</td>
          <td class="p-4">
            <a href="${href}" target="_blank" class="text-yellow-400 hover:text-yellow-300 text-sm font-medium underline underline-offset-4">Abrir página</a>
            <a href="${href}" class="ml-3 text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-2 py-1 rounded border border-gray-700">Mesma aba</a>
            <span id="status-${p.rel.replace(/\W/g, '_')}" class="ml-2 text-xs px-2 py-1 rounded-full bg-gray-800 border border-gray-700 text-gray-500">—</span>
          </td>
        </tr>`;
    }).join('') || '<tr><td colspan="3" class="p-4 text-center text-gray-500">Nenhuma página HTML encontrada.</td></tr>';

    const menuHtml = `<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>JM Elétrica — Visualização e Teste (Local)</title>
<script src="https://cdn.tailwindcss.com"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>body{font-family:'Inter',sans-serif;background:#111827;color:#F3F4F6}</style>
</head>
<body class="p-4 sm:p-8">
<div class="max-w-6xl mx-auto">
  <div class="flex flex-col md:flex-row justify-between items-end mb-8 gap-4">
    <div>
      <div class="inline-flex items-center gap-2 mb-2">
        <div class="w-10 h-10 rounded-xl bg-yellow-500 flex items-center justify-center text-gray-900 font-bold text-xl">JM</div>
        <h1 class="text-2xl font-bold text-white">JM Elétrica</h1>
      </div>
      <p class="text-gray-400">Menu de visualização e teste do site local — <span id="lr-status" class="text-yellow-400 font-semibold">Live reload ativo</span>. Qualquer alteração nos ficheiros de <code class="bg-gray-800 px-1.5 py-0.5 rounded text-yellow-300">public/</code> recarrega as páginas automaticamente.</p>
    </div>
    <div class="flex gap-3">
      <a href="/" class="bg-yellow-400 text-gray-900 px-5 py-2.5 rounded-xl font-semibold hover:bg-yellow-300 transition">Ir para o site</a>
    </div>
  </div>

  <div class="bg-gray-800 border border-gray-700 rounded-xl shadow-xl overflow-hidden">
    <table class="w-full text-left">
      <thead class="bg-gray-900/50">
        <tr>
          <th class="p-4 font-semibold text-gray-300">Página</th>
          <th class="p-4 font-semibold text-gray-300 text-center">Ações</th>
          <th class="p-4 font-semibold text-gray-300 text-center">Status</th>
        </tr>
      </thead>
      <tbody>
        ${itemsHtml}
      </tbody>
    </table>
  </div>

  <p class="mt-6 text-xs text-gray-500 text-center">Servidor: http://${HOST}:${PORT} &nbsp;•&nbsp; Pressione <kbd class="bg-gray-700 px-1.5 rounded">Ctrl+C</kbd> para parar.</p>
</div>
<script>
// Verifica o status de cada página e injeta script de live reload
(async () => {
  const links = document.querySelectorAll('a[target="_blank"]');
  for (const a of links) {
    const id = 'status-' + a.closest('tr').querySelector('td').textContent.replace(/\W/g, '_');
    const el = document.getElementById(id);
    try {
      const r = await fetch(a.href, { method: 'HEAD', cache: 'no-store' });
      el.textContent = r.ok ? 'Online' : 'Erro ' + r.status;
      el.className = r.ok ? 'ml-2 text-xs px-2 py-1 rounded-full bg-green-900/30 border border-green-500/30 text-green-400' : 'ml-2 text-xs px-2 py-1 rounded-full bg-red-900/30 border border-red-500/30 text-red-400';
    } catch (_) {
      el.textContent = 'Indisponível';
      el.className = 'ml-2 text-xs px-2 py-1 rounded-full bg-red-900/30 border border-red-500/30 text-red-400';
    }
  }
  // Live reload no próprio menu
  const es = new EventSource('/events');
  es.onmessage = (e) => { try { const d = JSON.parse(e.data); if (d && d.type === 'reload') location.reload(); } catch (_) {} };
})();
</script>
</body>
</html>`;
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end(menuHtml);
    return;
  }

  // ---- Servir ficheiros estáticos ----
  let decodedPath;
  try {
    decodedPath = decodeURIComponent(url.pathname);
  } catch (_) {
    res.writeHead(400, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('URL inválida');
    return;
  }
  let filePath = path.join(PUBLIC_DIR, decodedPath === '/' ? 'index.html' : decodedPath);
  // Segurança: evita sair da pasta public
  const resolved = path.resolve(filePath);
  if (!resolved.startsWith(PUBLIC_DIR + path.sep) && resolved !== PUBLIC_DIR) {
    res.writeHead(403); res.end('Proibido'); return;
  }

  try {
    const stat = await fsPromises.stat(resolved);
    if (stat.isDirectory()) {
      filePath = path.join(resolved, 'index.html');
    }
    const content = await fsPromises.readFile(filePath);
    const ext = path.extname(filePath).toLowerCase();
    const contentType = MIME[ext] || 'application/octet-stream';
    let body = content;
    if (ext === '.html') {
      body = Buffer.from(injectLiveReload(content.toString('utf8')), 'utf8');
    }
    res.writeHead(200, { 'Content-Type': contentType, 'Cache-Control': 'no-cache' });
    res.end(body);
  } catch (_) {
    res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end('<h1 style="font-family:sans-serif;background:#111;color:#f87171;padding:2rem">404 — Página não encontrada</h1>');
  }
});

server.listen(PORT, HOST, () => {
  console.log(`🚀 JM Elétrica — servidor de desenvolvimento na porta ${PORT}`);
  console.log(`🌐 Site (este computador): http://127.0.0.1:${PORT}/`);
  console.log(`🧪 Menu de teste: http://127.0.0.1:${PORT}/dev`);
  const lanAddresses = getLocalIPv4();
  if (lanAddresses.length) {
    console.log('📱 Acesso pelo celular na mesma rede Wi-Fi (use um destes IPs):');
    lanAddresses.forEach(({ name, address }) => {
      console.log(`   → http://${address}:${PORT}/  (${name})`);
    });
  } else {
    console.log('⚠️ Nenhum IP de rede local encontrado.');
  }
  console.log(`📂 Servindo: ${PUBLIC_DIR}`);
  console.log(`🔄 Live reload: ativo em todas as páginas de public/`);
  if (process.platform === 'win32') {
    exec(`start http://127.0.0.1:${PORT}`, (_) => {});
  } else {
    exec(`open http://127.0.0.1:${PORT}`, (_) => {});
  }
});
