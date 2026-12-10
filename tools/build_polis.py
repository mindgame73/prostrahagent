# ВНИМАНИЕ (11.12.2026): после разделения основной сайт только для агентов, клиентские страницы в нём заглушки.
# Этот скрипт собирал polis из версии до разделения (коммит 7f2d3d4). Дальше polis правим прямо в репозитории prostrah-polis.
"""Собирает клиентский сайт (полисы) для polis.prostrahagent.ru из страниц основного сайта.

Запуск: python3 tools/build_polis.py <папка основного сайта> <папка клиентского сайта>
Всё про работу агентом из клиентских страниц убирается, остаётся маленькая ссылка в подвале.
"""
import os, re, shutil, sys

SRC, DST = sys.argv[1], sys.argv[2]
MAIN = 'https://prostrahagent.ru'
POLIS = 'https://polis.prostrahagent.ru'

COPY_DIRS = ['osago', 'kbm', 'ipoteka', 'kasko', 'travel', 'spasibo', 'oplata-ne-proshla', 'fonts', 'img']
COPY_FILES = ['404.html', 'privacy.html', 'terms.html', 'consent.html', 'consent.js', 'config.js', 'docs.js',
              'script.js', 'styles.css', 'favicon.svg', 'index.html']

# чистим папку назначения, кроме .git
os.makedirs(DST, exist_ok=True)
for n in os.listdir(DST):
    if n == '.git':
        continue
    p = os.path.join(DST, n)
    shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
for d in COPY_DIRS:
    shutil.copytree(os.path.join(SRC, d), os.path.join(DST, d))
for f in COPY_FILES:
    shutil.copy(os.path.join(SRC, f), os.path.join(DST, f))


def cut_section(s, marker):
    """Удаляет <section>…</section>, внутри которого есть marker."""
    i = s.find(marker)
    if i < 0:
        return s
    a = s.rfind('<section', 0, i + len('<section'))
    b = s.find('</section>', i) + len('</section>')
    return s[:a] + s[b:]


HEADER_TG = re.compile(r'<a class="btn btn--tg btn--sm js-tg" href="https://t.me/prostrahagent" data-goal="tg_header">(.*?)<span>Наш Telegram</span>', re.S)
MAX_BTN = re.compile(r'\s*<a class="btn btn--max btn--sm".*?</a>', re.S)
FOOT_SOCIAL = re.compile(r'\s*<span class="footer__social">.*?</span>\s*(?=</div>)', re.S)


def common(s):
    s = s.replace(MAIN + '/', POLIS + '/')
    # навигация: «Стать агентом» ведёт на основной сайт для агентов
    s = re.sub(r'<a href="/?#why">Стать агентом</a>', '<a href="https://prostrahagent.ru/">Стать агентом</a>', s)
    # шапка: вместо канала для агентов — помощь менеджера, без кнопки Max
    s = MAX_BTN.sub('', s, count=1)
    s = HEADER_TG.sub(r'<a class="btn btn--tg btn--sm js-manager js-manager-always" href="https://t.me/prostrahagent" data-goal="tg_header">\1<span>Помощь в Telegram</span>', s)
    # подвал: без ссылок на канал агентов; ссылка «Стать агентом» ведёт на основной сайт
    s = FOOT_SOCIAL.sub('', s)
    s = re.sub(r'<a href="(/agent/|https://polis\.prostrahagent\.ru/agent/)">Стать страховым агентом</a>',
               f'<a href="{MAIN}/">Стать страховым агентом</a>', s)
    s = s.replace('помогаем начать работу страховым агентом и оформить страховку онлайн.', 'помогаем рассчитать и оформить страховку онлайн.')
    s = re.sub(r'Вознаграждения указаны ориентировочно.*?личном кабинете агента\.\s*', '', s, flags=re.S)
    # блок «Оформляете полисы родным и знакомым? Стать агентом»
    s = cut_section(s, 'Оформляете полисы родным и знакомым?')
    # ссылки на агентские страницы ведут на основной сайт
    s = s.replace('href="/agent/"', f'href="{MAIN}/"')
    return s


def client_index(s):
    s = s.replace('<title>ПроСтрахАгент — расчёт ОСАГО, КАСКО и страхования ипотеки онлайн, стать страховым агентом</title>',
                  '<title>Рассчитать ОСАГО, КАСКО и страхование ипотеки онлайн | ПроСтрахАгент</title>')
    s = s.replace('content="ПроСтрахАгент — расчёт ОСАГО, КАСКО и ипотеки онлайн, старт агентом"',
                  'content="Рассчитать ОСАГО, КАСКО и страхование ипотеки онлайн"')
    s = s.replace('content="Сравните цены страховых на ОСАГО, КАСКО, ипотеку и другие полисы или станьте агентом: бесплатно, онлайн, без опыта."',
                  'content="Сравните цены страховых на ОСАГО, КАСКО, ипотеку и другие полисы и оформите полис онлайн."')
    s = re.sub(r'(<meta name="description" content="[^"]*?)\s*Хотите сами[^"]*"', r'\1"', s)
    # меню клиента
    s = re.sub(r'<nav class="nav" aria-label="Основная навигация">.*?</nav>', '''<nav class="nav" aria-label="Основная навигация">
      <a href="#policy">Рассчитать полис</a>
      <a href="/kbm/">Проверить КБМ</a>
      <a href="/osago/">ОСАГО</a>
      <a href="#faq">Вопросы</a>
    </nav>''', s, count=1, flags=re.S)
    # убираем агентские блоки
    for m in ['<section class="hero">', '<section class="products"', 'id="why"', 'id="calc"', 'id="steps"',
              'Работайте из любого города России', 'id="join"']:
        s = cut_section(s, m)
    s = re.sub(r'\s*<!-- ============ (HERO|PRODUCTS MARQUEE|WHY|CALC|STEPS|JOIN|CTA)[^>]*-->', '', s)
    # калькулятор становится первым экраном: h2 -> h1
    s = s.replace('<span class="eyebrow">Рассчитать страховку</span>\n      <h2 class="h2">Рассчитайте и оформите полис онлайн</h2>',
                  '<h1 class="h2">Рассчитайте и оформите полис онлайн</h1>')
    # вопросы: только клиентские
    a = s.find('<p class="faq__group">Будущим агентам</p>')
    if a >= 0:
        b = s.find('\n    </div>', a)
        s = s[:a] + s[b:]
    s = s.replace('<p class="faq__group">Клиентам</p>\n', '')
    s = re.sub(r'\s*<a class="btn btn--accent js-tg" href="https://t.me/prostrahagent" data-goal="tg_sticky">Стать агентом</a>', '', s)
    # форма расчёта сразу под вкладками, менеджер и «почему безопасно» под ней
    a0 = s.find('    <div class="assist">'); a1 = s.find('    <script>\n      /* Виджет сам прокручивает')
    t0 = s.find('    <ul class="trust"'); t1 = s.find('</ul>\n', t0) + len('</ul>\n')
    m0 = s.find('    <p class="policy-more" id="policyMore">'); m1 = s.find('</p>\n', m0) + len('</p>\n')
    if min(a0, a1, t0, m0) > 0 and a0 < a1 <= t0 < t1 < m0:
        assist, trust = s[a0:a1], s[t0:t1]
        s = s[:a0] + s[a1:t0] + s[t1:m1] + assist + trust + s[m1:]
    s = s.replace('Сравните цены страховых компаний и оформите полис сами — или доверьте это личному менеджеру. Полис выпускает выбранная страховая компания.',
                  'Сравните цены страховых и оформите полис онлайн. Полис выпускает выбранная страховая компания.')
    return s


for dirpath, _, files in os.walk(DST):
    for f in files:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dirpath, f)
        s = open(p, encoding='utf-8').read()
        s = common(s)
        if p == os.path.join(DST, 'index.html'):
            s = client_index(s)
        open(p, 'w', encoding='utf-8').write(s)

pages = ['', 'osago/', 'kbm/', 'ipoteka/', 'kasko/', 'travel/']
open(os.path.join(DST, 'sitemap.xml'), 'w').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{POLIS}/{p}</loc></url>\n' for p in pages) + '</urlset>\n')
open(os.path.join(DST, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {POLIS}/sitemap.xml\n')
open(os.path.join(DST, 'CNAME'), 'w').write('polis.prostrahagent.ru\n')
print('ok')
