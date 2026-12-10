"""Превращает основной сайт prostrahagent.ru в сайт для агентов и партнёров.

Клиентские страницы (полисы) переезжают на polis.prostrahagent.ru: на их месте
остаются страницы-переадресации со старых адресов. Запускать один раз, ПОСЛЕ того
как polis.prostrahagent.ru открылся (DNS + HTTPS), и после build_polis.py.

Запуск: python3 tools/split_main_for_agents.py <папка основного сайта>
"""
import os, re, sys

ROOT = sys.argv[1]
POLIS = 'https://polis.prostrahagent.ru'
MOVED = ['osago', 'osago/raschet', 'kbm', 'ipoteka', 'kasko', 'travel', 'spasibo', 'oplata-ne-proshla']
HASHES = ['osago', 'mini-kasko', 'kasko', 'ipoteka', 'kvartira', 'travel', 'antiklesh', 'titul']


def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def wr(p, s):
    open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(s)


def cut_section(s, marker):
    i = s.find(marker)
    if i < 0:
        return s
    a = s.rfind('<section', 0, i + len('<section'))
    b = s.find('</section>', i) + len('</section>')
    return s[:a] + s[b:]


def product_links(s):
    for p in ['osago', 'kbm', 'ipoteka', 'kasko', 'travel']:
        s = s.replace(f'href="/{p}/"', f'href="{POLIS}/{p}/"')
    s = s.replace('href="/#policy"', f'href="{POLIS}/"')
    return s


# 1. страницы-переадресации на месте клиентских
for p in MOVED:
    url = f'{POLIS}/{p}/'
    stub = f'''<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Страница переехала | ПроСтрахАгент</title>
  <meta name="robots" content="noindex, follow">
  <link rel="canonical" href="{url}">
  <meta http-equiv="refresh" content="0; url={url}">
  <script>location.replace("{url}" + location.search + location.hash);</script>
</head>
<body>
  <p>Страница переехала: <a href="{url}">{url}</a></p>
</body>
</html>
'''
    os.makedirs(os.path.join(ROOT, p), exist_ok=True)
    wr(f'{p}/index.html', stub)

# 2. главная: только агенты
s = rd('index.html')
s = s.replace('<title>ПроСтрахАгент — расчёт ОСАГО, КАСКО и страхования ипотеки онлайн, стать страховым агентом</title>',
              '<title>Стать страховым агентом онлайн без опыта | ПроСтрахАгент</title>')
s = s.replace('content="ПроСтрахАгент — расчёт ОСАГО, КАСКО и ипотеки онлайн, старт агентом"',
              'content="ПроСтрахАгент: стать страховым агентом онлайн"')
s = s.replace('content="Сравните цены страховых на ОСАГО, КАСКО, ипотеку и другие полисы или станьте агентом: бесплатно, онлайн, без опыта."',
              'content="Оформляйте полисы онлайн и получайте вознаграждение от страховой: бесплатно, без опыта, из любого города."')
s = re.sub(r'<meta name="description" content="[^"]*"',
           '<meta name="description" content="Как стать страховым агентом онлайн: оформляйте ОСАГО и другие полисы с телефона и получайте вознаграждение за каждый. Бесплатное обучение и куратор, без опыта, из любого города."', s, count=1)
# старые ссылки на калькулятор вида prostrahagent.ru/#osago ведут на клиентский сайт
redirect_js = ('  <script>(function(){var h=location.hash.slice(1);if(' + repr(HASHES).replace("'", '"') +
               f'.indexOf(h)>-1)location.replace("{POLIS}/#"+h);}})();</script>\n')
s = s.replace('</head>', redirect_js + '</head>', 1)
s = s.replace('<a href="#policy">Рассчитать полис</a>', f'<a href="{POLIS}/">Рассчитать полис</a>')
s = s.replace('<a class="choice__card choice__card--client" href="#policy"', f'<a class="choice__card choice__card--client" href="{POLIS}/"')
s = s.replace('Расчёт полисов онлайн · старт агентом', 'Старт страховым агентом онлайн')
s = s.replace('А если вам нужна страховка, рассчитайте её здесь же.', 'А если вам нужна страховка, рассчитайте её на нашем сайте для клиентов.')
s = s.replace('<a class="btn btn--primary" href="#policy" data-goal="sticky_policy">Рассчитать полис</a>',
              f'<a class="btn btn--primary" href="{POLIS}/" data-goal="sticky_policy">Рассчитать полис</a>')
s = cut_section(s, 'id="policy"')
s = re.sub(r'\s*<!-- ============ POLICY WIDGET ============ -->', '', s)
a = s.find('<p class="faq__group">Клиентам</p>')
b = s.find('<p class="faq__group">Будущим агентам</p>')
if 0 <= a < b:
    s = s[:a] + s[b + len('<p class="faq__group">Будущим агентам</p>'):]
s = product_links(s)
wr('index.html', s)

# 3. остальные страницы: ссылки на полисы ведут на клиентский сайт
for p in ['agent/index.html', '404.html', 'privacy.html', 'terms.html', 'consent.html']:
    wr(p, product_links(rd(p)))

# 4. карта сайта
wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
   '  <url><loc>https://prostrahagent.ru/</loc></url>\n  <url><loc>https://prostrahagent.ru/agent/</loc></url>\n</urlset>\n')
print('ok')
