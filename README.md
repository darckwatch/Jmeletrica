# JM Elétrica — Site Empresarial

Site da empresa de soluções elétricas industriais e residenciais (Alagoas/AL).

## 🎨 Identidade visual mantida
- Tema escuro (`gray-900` / `slate-950`) com amarelo da marca (`yellow-400` / `#facc15`)
- Fonte **Inter**, ícones **Feather**, lightbox **Lightbox2** nas galerias
- Layout responsivo, Tailwind CSS via CDN

## 🐞 O que foi corrigido nesta atualização

1. **Galeria (2 tipos de bug corrigidos)**
   - A página principal da galeria referenciava ficheiros `index.html` como se fossem imagens (ex: `/galeria/extrusoras/index.html`). Agora o gerador ignora `index.html` e ficheiros não-imagem.
   - As páginas de categoria geradas pelo Python incluíam o próprio `index.html` dentro da grade de fotos e usavam cores diferentes do restante do site (`slate-950`). Agora todas as páginas da galeria usam a mesma identidade visual do site principal e exibem apenas imagens.
   - Renovei `generate_gallery.py`: ele lê as pastas de `public/galeria/`, pula `index.html` e gera o índice + uma página por categoria, consistente com o site.

2. **Página de login** (`public/login.html`): antes era uma cópia exata do painel admin. Agora é uma página de autenticação real com Google (Firebase) que redireciona para o painel administrativo.

3. **Painel administrativo / ERP** (`public/admin.html`): concluído com
   - Dashboard com estatísticas e gráfico de tráfego
   - CRUD de Serviços, Máquinas de Aluguel e Clientes
   - **Galeria**: gestão de imagens por serviço (URL direta do Google Drive/Imgur/etc.)
   - **Orçamentos**: cliente, itens, total automático, status, validade
   - **Ordens de Serviço (OS)**: número automático, cliente, descrição, valor, status
   - Todos os dados ficam no Firestore (Firebase) via `public/database.js`

4. **Menu de visualização e teste em tempo real**
   - Rode `npm run dev` (ou `node server.js`) para iniciar um servidor local em `http://127.0.0.1:3000`.
   - A raiz (`/`) é um menu com todas as páginas do site, status online/offline e links para abrir.
   - **Live reload**: qualquer alteração nos ficheiros de `public/` recarrega as páginas abertas automaticamente — ideal para testar antes de commitar.

5. **Deploy automático (qualquer commit na `main`)**
   - `.github/workflows/deploy.yml`: a cada push na `main`, o GitHub Actions roda `python generate_gallery.py` e publica a pasta `public/` no **GitHub Pages**. O site atualiza sozinho em cerca de 1 minuto.
   - Alternativa: conectar o repositório ao **Vercel** (existe `vercel.json`). O Vercel executa as funções serverless de `/api/` (Diagnóstico por IA e Tabela de preços com IA), que precisam da variável de ambiente `GEMINI_API_KEY`.

## 🛠️ Como rodar localmente

```bash
# Instalar dependências (apenas node-fetch, já no package-lock)
npm install

# Servidor de desenvolvimento com live reload e menu de teste
npm run dev
# Abre http://127.0.0.1:3000 com o menu de visualização

# Regenerar páginas da galeria a partir das imagens nas pastas
npm run gallery
```

## 🔐 Área administrativa

1. Acesse `/login.html`.
2. Entre com a conta Google autorizada.
3. Você é redirecionado para `/admin.html` (ERP).
4. Módulos disponíveis no menu lateral: Dashboard, Serviços, Aluguel de Máquinas, Galeria, Clientes, Orçamentos, Ordens de Serviço.

## ☁️ Deploy

### GitHub Pages (recomendado para o site estático)
As configurações do repositório devem usar **GitHub Actions** como fonte do Pages. Cada commit na `main` dispara o deploy automaticamente.

### Vercel (para usar as funções de IA)
Conecte o repositório ao Vercel e adicione a variável de ambiente `GEMINI_API_KEY`. As rotas de `/api/` funcionam nativamente. Nota: no GitHub Pages (estático) os endpoints `/api/*` não respondem — o frontend exibe uma mensagem de erro amigável nesses casos.

## 📁 Estrutura principal
```
public/                → site publicado (servido na raiz)
  index.html           → página inicial
  login.html           → login administrativo
  admin.html           → painel ERP (administrativo)
  criartabela/         → tabela de preços com IA (chama /api/criartabela)
  galeria/             → índice + páginas de categoria (geradas por generate_gallery.py)
  database.js          → CRUD no Firestore
api/                   → funções serverless (Vercel): diagnostico.js, criartabela.js
generate_gallery.py    → gera as páginas HTML da galeria a partir das pastas de imagens
server.js              → servidor local de desenvolvimento com live reload
```

---

JM Elétrica — Qualidade e segurança em cada projeto. 🟡
