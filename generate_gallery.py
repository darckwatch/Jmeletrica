from pathlib import Path
from urllib.parse import quote
import html

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------
base = Path('public/galeria')
assert base.exists() and base.is_dir(), 'public/galeria não encontrada'

IMG_EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.svg', '.avif'}

categories = [
    {'name': 'compressores', 'title': 'Compressores', 'desc': 'Manutenção e aluguel de compressores industriais e equipamentos de ar comprimido.', 'icon': 'cloud'},
    {'name': 'esmerilhadeira', 'title': 'Esmerilhadeiras', 'desc': 'Esmerilhadeiras e acessórios para corte, desbaste e acabamento.', 'icon': 'scissors'},
    {'name': 'extrusoras', 'title': 'Extrusoras', 'desc': 'Extrusoras de solda plástica para indústria e reparos.', 'icon': 'cpu'},
    {'name': 'fotos', 'title': 'Fotos Gerais', 'desc': 'Galeria geral de serviços, equipamentos e projetos realizados.', 'icon': 'image'},
    {'name': 'geradores', 'title': 'Geradores', 'desc': 'Geradores de energia e sistemas de energia de reserva.', 'icon': 'battery'},
    {'name': 'lixadeira', 'title': 'Lixadeiras', 'desc': 'Lixadeiras orbitais, de parede e outras ferramentas de acabamento.', 'icon': 'award'},
    {'name': 'maquinas de solda diversas marcas e modelos', 'title': 'Máquinas de Solda', 'desc': 'Máquinas de solda por marca e modelo com foco em manutenção e aluguel.', 'icon': 'zap'},
    {'name': 'marteletes variados', 'title': 'Marteletes', 'desc': 'Marteletes elétricos e acessórios para trabalhos pesados.', 'icon': 'hammer'},
    {'name': 'motores', 'title': 'Motores', 'desc': 'Motores elétricos e peças para rebobinamento e manutenção.', 'icon': 'refresh-cw'},
    {'name': 'parafusadeira', 'title': 'Parafusadeiras', 'desc': 'Parafusadeiras e furadeiras de impacto para diversos serviços.', 'icon': 'tool'},
    {'name': 'politrz', 'title': 'Politrizes', 'desc': 'Politrizes para polimento e acabamento em metais e superfícies.', 'icon': 'circle'},
    {'name': 'repuxadeira', 'title': 'Repuxadeiras', 'desc': 'Repuxadeiras e spotters para funilaria e chaparias.', 'icon': 'corner-up-left'},
    {'name': 'serra marmore', 'title': 'Serra Mármore', 'desc': 'Serras mármore e ferramentas de corte para pedra e concreto.', 'icon': 'rotate-cw'},
]

LIGHTBOX_JS = '<script>feather.replace(); lightbox.option({ \'resizeDuration\': 200, \'wrapAround\': true, \'albumLabel\': \'Imagem %1 de %2\' });</script>'

COMMON_HEAD = '''<script src="https://cdn.tailwindcss.com"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<script src="https://unpkg.com/feather-icons"></script>
<link href="https://cdnjs.cloudflare.com/ajax/libs/lightbox2/2.11.3/css/lightbox.min.css" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/lightbox2/2.11.3/js/lightbox-plus-jquery.min.js"></script>
<style>
  body { font-family: 'Inter', sans-serif; background-color: #111827; color: #F3F4F6; }
  .service-card { transition: transform 0.3s ease-in-out, box-shadow 0.3s ease-in-out; border: 1px solid #1f2937; }
  .service-card:hover { transform: translateY(-8px); box-shadow: 0 16px 40px rgba(250, 204, 21, 0.12); border-color: rgba(250, 204, 21, 0.35); }
  .gallery-item { transition: transform 0.2s ease-in-out; border: 1px solid #1f2937; }
  .gallery-item:hover { transform: translateY(-4px); border-color: rgba(250, 204, 21, 0.5); }
</style>'''

def quote_path(value: str) -> str:
    return quote(value, safe='')

def shell(title: str, body_inner: str, extra_head: str = '') -> str:
    return f'''<!DOCTYPE html>
<html lang="pt-BR" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)} | JM Elétrica</title>
  {COMMON_HEAD}
  {extra_head}
</head>
<body class="bg-gray-900 text-gray-100">
  <header class="bg-gray-950 border-b border-yellow-500/20 sticky top-0 z-50">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5 flex flex-col md:flex-row items-center justify-between gap-4">
      <a href="/" class="text-3xl font-bold text-yellow-400">JM Elétrica</a>
      <nav class="flex flex-wrap items-center gap-4 text-gray-300">
        <a href="/" class="hover:text-yellow-400 transition">Início</a>
        <a href="/galeria/" class="hover:text-yellow-400 transition">Galeria</a>
      </nav>
    </div>
  </header>

  {body_inner}

  {LIGHTBOX_JS}
</body>
</html>'''

def build_index(categories):
    cards = []
    for cat in categories:
        folder = base / cat['name']
        preview = None
        if folder.exists() and folder.is_dir():
            images = sorted([p for p in folder.iterdir() if is_image(p)])
            if images:
                preview = quote_path(images[0].name)
        if preview:
            preview_html = (
                '<img src="/galeria/{}/{}" alt="{}" class="h-52 w-full object-cover rounded-3xl mb-5">'
                .format(quote_path(cat['name']), preview, html.escape(cat['title']))
            )
        else:
            preview_html = (
                '<div class="h-52 w-full rounded-3xl bg-gray-800 flex items-center justify-center text-gray-500 text-xl border border-gray-700">'
                '<i data-feather="image" class="h-10 w-10 opacity-50"></i> Sem imagem'
                '</div>'
            )
        card = f'''
          <a href="/galeria/{quote_path(cat["name"])}/" class="service-card bg-gray-900 p-8 rounded-3xl shadow-xl hover:bg-gray-800 transition-colors duration-300 block">
            {preview_html}
            <div class="flex items-center gap-3 mb-4 text-yellow-400">
              <i data-feather="{cat['icon']}" class="h-8 w-8"></i>
              <span class="text-lg font-semibold">{html.escape(cat['title'])}</span>
            </div>
            <p class="text-gray-400">{html.escape(cat['desc'])}</p>
            <span class="mt-6 inline-block font-semibold text-yellow-400">Ver categoria →</span>
          </a>'''
        cards.append(card)

    cards_html = '\n'.join(cards)
    body = f'''
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
    <section class="text-center mb-16">
      <p class="text-sm uppercase tracking-[0.3em] text-yellow-400 mb-4">Galeria Completa</p>
      <h1 class="text-4xl sm:text-5xl font-bold text-white mb-4">Galeria por Categoria</h1>
      <p class="text-gray-400 max-w-3xl mx-auto">Navegue pelas categorias organizadas pelas pastas do site. Cada página mostra as fotos correspondentes à categoria.</p>
    </section>
    <section class="grid gap-8 md:grid-cols-2 xl:grid-cols-3">{cards_html}
    </section>
  </main>

  <footer class="bg-black border-t border-yellow-500/20 py-8">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-gray-400">&copy; 2026 JM Elétrica. Todas as imagens pertencem ao acervo da empresa.</div>
  </footer>'''
    return shell('Galeria', body)

def is_image(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in IMG_EXTS

def build_category(cat):
    folder = base / cat['name']
    if not folder.exists() or not folder.is_dir():
        return None
    images = sorted([p for p in folder.iterdir() if is_image(p)])

    image_blocks = []
    for image in images:
        filename_quoted = quote_path(image.name)
        title = html.escape(image.stem)
        img_html = f'''
      <a href="./{filename_quoted}" data-lightbox="gallery" data-title="{title}" class="gallery-item overflow-hidden rounded-3xl border border-gray-800 bg-gray-950 shadow-lg hover:border-yellow-400 block">
        <img src="./{filename_quoted}" alt="{title}" class="h-64 w-full object-cover transition duration-300 hover:scale-105" loading="lazy" />
      </a>'''
        image_blocks.append(img_html)

    images_html = '\n'.join(image_blocks) if image_blocks else (
        '<p class="text-center text-gray-500 py-12">Nenhuma imagem publicada nesta categoria ainda.</p>'
    )

    cat_title = html.escape(cat['title'])
    cat_desc = html.escape(cat['desc'])
    body = f'''
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
    <section class="text-center mb-12">
      <p class="text-sm uppercase tracking-[0.3em] text-yellow-400 mb-4">Categoria</p>
      <h1 class="text-4xl sm:text-5xl font-bold text-white mb-4">{cat_title}</h1>
      <p class="text-gray-400 max-w-3xl mx-auto">{cat_desc}</p>
      <div class="mt-10 flex flex-col sm:flex-row items-center justify-center gap-4">
        <a href="/galeria/" class="inline-flex items-center justify-center rounded-2xl bg-yellow-400 px-6 py-3 font-semibold text-gray-900 hover:bg-yellow-300 transition">Voltar para Galeria</a>
        <a href="/" class="inline-flex items-center justify-center rounded-2xl border border-gray-700 px-6 py-3 hover:border-yellow-400 hover:text-yellow-400 transition">Voltar ao site</a>
      </div>
    </section>
    <section class="grid gap-6 sm:grid-cols-2 xl:grid-cols-3">{images_html}
    </section>
  </main>

  <footer class="bg-black border-t border-yellow-500/10 py-8 mt-16">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-gray-500">&copy; 2026 JM Elétrica. Categoria {cat_title}.</div>
  </footer>'''
    return shell(f'{cat_title} | Galeria', body)

def main():
    (base / 'index.html').write_text(build_index(categories), encoding='utf-8')
    for cat in categories:
        page = build_category(cat)
        if page is None:
            print('skip', cat['name'], 'pasta não encontrada')
            continue
        folder = base / cat['name']
        folder.mkdir(parents=True, exist_ok=True)
        (folder / 'index.html').write_text(page, encoding='utf-8')
    print('Galeria gerada com sucesso:', len(categories), 'categorias')


if __name__ == '__main__':
    main()
