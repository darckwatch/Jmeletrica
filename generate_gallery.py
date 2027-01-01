"""
Gera o manifesto de imagens usado pelos popups (modais) da página inicial.

As imagens continuam organizadas nas pastas de public/galeria/. O script lê essas
pastas, ignora arquivos que não são imagens e grava public/galeria/galeria-data.js.

Uso: python generate_gallery.py  (ou npm run gallery)
"""
from pathlib import Path
from urllib.parse import quote
import json

BASE = Path('public/galeria')
assert BASE.exists() and BASE.is_dir(), 'public/galeria não encontrada'

IMG_EXTS = {'.jpg', '.jpeg', '.jfif', '.png', '.webp', '.gif', '.svg', '.avif'}

# Categorias do acervo (cards "Equipamentos e Categorias")
CATEGORIES = [
    {'name': 'compressores', 'title': 'Compressores', 'desc': 'Manutenção e aluguel de compressores industriais e equipamentos de ar comprimido.', 'icon': 'cloud', 'preview': 'Motocompressor de Ar vonder.webp'},
    {'name': 'esmerilhadeira', 'title': 'Esmerilhadeiras', 'desc': 'Ferramentas para corte e acabamento em metal com modelos Bosch, Makita, Dewalt e Wesco.', 'icon': 'scissors', 'preview': 'dewalt.jpg'},
    {'name': 'extrusoras', 'title': 'Extrusoras', 'desc': 'Projetos e serviços com extrusoras de solda plástica para indústria e reparos.', 'icon': 'cpu', 'preview': 'maquina extrusora solda plastico weldplast s4.jpg'},
    {'name': 'geradores', 'title': 'Geradores', 'desc': 'Soluções para geradores de energia, manutenção e assistência técnica.', 'icon': 'battery', 'preview': 'geradores de energia cat.jfif'},
    {'name': 'lixadeira', 'title': 'Lixadeiras', 'desc': 'Lixadeiras orbitais, de parede e demais ferramentas de acabamento.', 'icon': 'award', 'preview': 'lixadeira-dewalt.webp'},
    {'name': 'parafusadeira', 'title': 'Parafusadeiras', 'desc': 'Parafusadeiras, furadeiras e ferramentas elétricas para montagem e reparos.', 'icon': 'tool', 'preview': 'MAKITA.jpg'},
    {'name': 'maquinas de solda diversas marcas e modelos', 'title': 'Máquinas de Solda', 'desc': 'Máquinas de solda variadas com imagens por marca e modelo.', 'icon': 'zap', 'preview': 'esab mig-mag 277x.webp'},
    {'name': 'marteletes variados', 'title': 'Marteletes', 'desc': 'Marteletes elétricos e acessórios para trabalhos pesados em diversos modelos.', 'icon': 'hammer', 'preview': 'dewalt- grande.webp'},
    {'name': 'motores', 'title': 'Motores', 'desc': 'Motores elétricos e peças para rebobinamento e manutenção industrial.', 'icon': 'refresh-cw', 'preview': 'MOTOR 7 CV.webp'},
    {'name': 'politrz', 'title': 'Politrizes', 'desc': 'Politrizes para polimento e acabamento em metais e superfícies diversas.', 'icon': 'circle', 'preview': 'stanley.webp'},
    {'name': 'repuxadeira', 'title': 'Repuxadeiras', 'desc': 'Repuxadeiras e spotters para funilaria e chaparias com tecnologia avançada.', 'icon': 'corner-up-left', 'preview': 'repuxadeira v8.jpg'},
    {'name': 'serra marmore', 'title': 'Serra Mármore', 'desc': 'Fotos e serviços com serras mármore para cortes em pedra e concreto.', 'icon': 'rotate-cw', 'preview': 'makita.jpg'},
]

# Serviços da home (listas curadas; caminhos relativos a public/galeria/)
SERVICES = [
    {
        'key': 'servico-quadros',
        'title': 'Quadros e Instalações',
        'desc': 'Montagem, modernização e manutenção de quadros de distribuição e infraestrutura elétrica.',
        'icon': 'tool',
        'images': [
            ('quadro1.jpeg', 'Quadro de distribuição montado'),
            ('fotos/Quadro elétrico .jpg', 'Montagem de Quadro Elétrico'),
            ('fotos/Quadro elétrico .webp', 'Quadro elétrico de comando'),
        ],
    },
    {
        'key': 'servico-automacao',
        'title': 'Automação e Pontes Rolantes',
        'desc': 'Manutenção completa em pontes rolantes, reparo e configuração de inversores e IHMs.',
        'icon': 'cpu',
        'images': [
            ('fotos/ponte rolante.jpg', 'Manutenção em Ponte Rolante'),
            ('fotos/ponte-rolante.jpg', 'Ponte rolante industrial'),
            ('fotos/ihm1.jpg', 'Operação de IHM em painel industrial'),
            ('fotos/ihm.jpg', 'IHM para automação industrial'),
            ('fotos/inversor.jpg', 'Inversor de frequência'),
            ('fotos/softstarter.jpg', 'Soft starter industrial'),
            ('fotos/o-que-e-IHM-1033585605.jpg', 'Configuração de IHM'),
        ],
    },
    {
        'key': 'servico-motores',
        'title': 'Rebobinamento de Motores',
        'desc': 'Serviço especializado de rebobinamento para todos os tipos de motores elétricos.',
        'icon': 'refresh-cw',
        'images': [
            ('motor.jpeg', 'Motor elétrico em manutenção'),
            ('fotos/Motores.jpeg', 'Motor Elétrico Rebobinado'),
            ('fotos/motores.jpg', 'Conjunto de motores para rebobinamento'),
            ('fotos/Motor .png', 'Motor elétrico'),
            ('fotos/Motor  2.png', 'Motor elétrico para manutenção'),
        ],
    },
    {
        'key': 'servico-aluguel',
        'title': 'Aluguel de Máquinas',
        'desc': 'Oferecemos: Máquina de solda, marteletes (3kg e 15kg), furadeira, serra mármore, lixadeira, compressor, soprador térmico, repuxadeira e plaina.',
        'icon': 'calendar',
        'images': [
            ('fotos/maquina de solda start.jpg', 'Aluguel de Máquina de Solda'),
            ('fotos/martelete makita.jpg', 'Aluguel de Martelete'),
            ('fotos/Parafusadeira e Furadeira de Impacto DEWALT___.jpg', 'Aluguel de Furadeira de Impacto'),
            ('fotos/Parafusadeira Furadeira Sem Fio 48 2 Baterias 340w C_brocas Preto 127_220v.jpg', 'Aluguel de Parafusadeira e Furadeira sem Fio'),
            ('fotos/serram marmore.jpg', 'Aluguel de Serra Mármore'),
            ('fotos/Lixadeira Orbital a Preços Imperdíveis _ Palácio das Ferramentas.jpg', 'Aluguel de Lixadeira'),
            ('fotos/politriz.jpg', 'Aluguel de Politriz'),
            ('fotos/compressordw.jpg', 'Aluguel de Compressor de Ar'),
            ('fotos/Compressor chiap.jpg', 'Aluguel de Compressor de Ar Chiaperini'),
            ('fotos/compressor vonder.jpg', 'Aluguel de Compressor de Ar Vonder'),
            ('fotos/soprador dw.jpg', 'Aluguel de Soprador Térmico'),
            ('fotos/Soprador Termico Pistola Ar Quente Profissional 220v Vonder.jpg', 'Aluguel de Soprador Térmico Vonder'),
            ('fotos/Soprador Térmico 1800w Hg6030k Makita.jpg', 'Aluguel de Soprador Térmico Makita'),
            ('fotos/Repuxadeira De Lataria Elétrica Spotcar 840e 220v V8 Brasil.jpg', 'Aluguel de Repuxadeira'),
            ('fotos/spotterV8.jpg', 'Aluguel de Spotter V8'),
            ('fotos/Plaina-Eletrica-750W-Stanley-STPP7502-2-891396142.jpg', 'Aluguel de Plaina'),
            ('fotos/Plaina-Eletrica-26mm-220V-710W-bosch-gho2682d1-3385387456.jpg', 'Aluguel de Plaina Bosch'),
            ('fotos/plaina_eletrica_82mm_620w_kp0800_makita_220v_49_1_8e5bf3727a5b7761fb95f42f31699d12-2542757852.jpg', 'Aluguel de Plaina Makita'),
        ],
    },
    {
        'key': 'servico-carregadores',
        'title': 'Manutenção de Carregadores',
        'desc': 'Reparo e manutenção em carregadores de bateria de todos os modelos.',
        'icon': 'battery-charging',
        'images': [
            ('fotos/carregadorBateria1.jpg', 'Manutenção em Carregador de Baterias'),
            ('fotos/carregadorBateria2.jpg', 'Carregador de Baterias Vonder'),
            ('placa.jpeg', 'Reparo em placa eletrônica de carregador'),
        ],
    },
    {
        'key': 'servico-equipamentos',
        'title': 'Equipamentos e Geradores',
        'desc': 'Manutenção em máquinas de solda, compressores de ar e sistemas elétricos de geradores.',
        'icon': 'zap',
        'images': [
            ('fotos/maquina de sodla esab.jpg', 'Manutenção em Máquina de Solda'),
            ('fotos/maquina de solda lunus.jpg', 'Manutenção em Máquina de Solda Lynus'),
            ('fotos/Máquina balmer .png', 'Manutenção em Máquina de Solda Balmer'),
            ('fotos/Maquina Inversora de Solda Flama 161 MMATIG 160A Bivolt Automatico BOXER-99486.jpg', 'Manutenção em Inversora de Solda Boxer'),
            ('fotos/Máquina de Solda Inversora COMBAT 130A 220V MMA TIG Lift Compacta - V8 Brasil.jpg', 'Manutenção em Inversora de Solda V8 Brasil'),
            ('fotos/compressordw.jpg', 'Manutenção em Compressor de Ar'),
            ('fotos/Gerador  2.png', 'Manutenção em Gerador de Energia'),
            ('fotos/gerador.jpg', 'Manutenção em Gerador de Energia'),
            ('fotos/gerador.png', 'Manutenção em Gerador de Energia'),
        ],
    },
]


def is_image(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in IMG_EXTS


def url_for(*parts: str) -> str:
    """URL relativa à raiz do site, com cada segmento codificado."""
    return 'galeria/' + '/'.join(quote(part, safe='') for part in parts)


def title_from_stem(stem: str) -> str:
    return ' '.join(stem.replace('_', ' ').split())


def build_categories():
    result = {}
    missing = []
    for cat in CATEGORIES:
        folder = BASE / cat['name']
        images = []
        preview = None
        if folder.exists() and folder.is_dir():
            for img in sorted([p for p in folder.iterdir() if is_image(p)], key=lambda p: p.name.lower()):
                images.append({'src': url_for(cat['name'], img.name), 'title': title_from_stem(img.stem)})
            if cat.get('preview'):
                candidate = folder / cat['preview']
                if candidate.exists():
                    preview = url_for(cat['name'], cat['preview'])
            if not preview and images:
                preview = images[0]['src']
        if not images:
            missing.append(f"categoria vazia: {cat['name']}")
        result[cat['name']] = {
            'title': cat['title'],
            'desc': cat['desc'],
            'icon': cat['icon'],
            'preview': preview,
            'images': images,
        }
    return result, missing


def build_services():
    result = {}
    missing = []
    for service in SERVICES:
        images = []
        for rel, title in service['images']:
            path = BASE / rel
            if is_image(path):
                parts = rel.split('/')
                images.append({'src': url_for(*parts), 'title': title})
            else:
                missing.append(f"serviço {service['key']}: {rel}")
        result[service['key']] = {
            'title': service['title'],
            'desc': service['desc'],
            'icon': service['icon'],
            'preview': images[0]['src'] if images else None,
            'images': images,
        }
    return result, missing


def main():
    categories, missing_categories = build_categories()
    services, missing_services = build_services()
    data = {'services': services, 'categories': categories}
    target = BASE / 'galeria-data.js'
    content = (
        '// Arquivo gerado automaticamente por generate_gallery.py — não editar à mão.\n'
        '// Rode `npm run gallery` (ou `python generate_gallery.py`) para atualizar.\n'
        'window.JM_GALLERY = '
        + json.dumps(data, ensure_ascii=False, indent=2)
        + ';\n'
    )
    target.write_text(content, encoding='utf-8')

    total_images = sum(len(v['images']) for v in categories.values())
    total_services = sum(len(v['images']) for v in services.values())
    print('Manifesto gerado:', target)
    print(f'  Categorias: {len(categories)} ({total_images} imagens)')
    print(f'  Serviços: {len(services)} ({total_services} imagens)')
    for warning in missing_categories + missing_services:
        print('  AVISO:', warning)


if __name__ == '__main__':
    main()
