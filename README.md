# JM Elétrica — Site Portfólio

Site institucional e portfólio da JM Elétrica, empresa de soluções elétricas industriais e residenciais em Rio Largo/AL.

## 🎨 Identidade visual
- Tema escuro (`gray-900` / `#111827`) com amarelo da marca (`yellow-400` / `#facc15`)
- Fonte **Inter**, ícones **Feather**, Tailwind CSS via CDN
- Layout responsivo, com cards de serviços/acervo e **popup de imagens na própria página**

## ✨ O que o site tem
- **Portfólio em popup**: os 6 serviços e as 12 categorias de equipamentos abrem um modal na mesma página, com imagem em destaque, miniaturas, navegação por setas, teclado (`←` `→` `Esc`) e swipe no celular. Nada de redirecionar nem abrir nova aba.
- **Manifesto automático**: `generate_gallery.py` lê as imagens de `public/galeria/` e gera `public/galeria/galeria-data.js` (usado pelos popups). Para atualizar, rode `npm run gallery` ou faça um push na `main` (o GitHub Actions regenera no deploy).
- **Contato direto**: WhatsApp com mensagem pré-preenchida, e-mail, endereço e mapa do Google Maps (o endereço exibido acompanha a localização do mapa), além de botão flutuante de WhatsApp.
- **Nossa História** e canais de redes sociais.

> Não há mais ERP, login administrativo, diagnóstico por IA nem páginas separadas de galeria neste repositório. O ERP será refeito do zero futuramente.

## 🛠️ Como rodar localmente

```bash
# Instalar dependências (não há dependências obrigatórias no momento)
npm install

# Servidor local com live reload
npm run dev
```

- Site: `http://127.0.0.1:3000/`
- Menu de teste (lista de páginas HTML de `public/`): `http://127.0.0.1:3000/dev`
- Celular na mesma rede Wi-Fi: use o IP local do computador mostrado no terminal, por exemplo `http://192.168.0.190:3000/` (o servidor escuta em `0.0.0.0`, aceitando conexões da rede local).

Qualquer alteração em `public/` recarrega a página automaticamente.

## 🖼️ Galeria / imagens

- As fotos ficam em `public/galeria/` (pastas por categoria como `compressores/`, `motores/`, `fotos/`, etc.).
- As listas dos serviços da home e das categorias ficam em `generate_gallery.py`.
- Para adicionar fotos: coloque os arquivos na pasta da categoria, ajuste `generate_gallery.py` se quiser um serviço novo e rode:

```bash
npm run gallery
```

Isso atualiza `public/galeria/galeria-data.js`, que alimenta os popups.

## ☁️ Deploy

O deploy é automático no **GitHub Pages** a cada push na branch `main`:
`.github/workflows/deploy.yml` roda `python generate_gallery.py` e publica a pasta `public/`.

## 📁 Estrutura principal
```
public/
  index.html              → página inicial (portfólio, história, contato e popups)
  galeria/
    galeria-data.js       → manifesto gerado com serviços, categorias e imagens
    <categorias>/         → imagens organizadas por categoria
generate_gallery.py       → gera o manifesto de imagens a partir das pastas
server.js                 → servidor local de desenvolvimento com live reload
.github/workflows/        → deploy automático no GitHub Pages
```

---

JM Elétrica — Qualidade e segurança em cada projeto. 🟡
