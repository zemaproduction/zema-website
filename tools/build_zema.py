#!/usr/bin/env python3
"""Builds the new ZEMA pages from one shared header and footer.

It only writes NEW files. Existing Production pages are never opened for writing:
  index.zema.html                 the new ZEMA homepage (becomes index.html only at the approved switch-over)
  production/index.html           today's homepage, copied with its links adjusted for one folder deeper
  production/commercial/index.html
  hospitality/index.html
  zema/about/index.html
  zema/contact/index.html
Run from the repository root:  python3 tools/build_zema.py
"""
import os, re, html, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.zemaproduction.com'
WA = '447449727801'
IG = 'https://www.instagram.com/zemaproduction_'
APP = 'https://hospitality.zemaproduction.com/'
VER = '202611300001'

def wa(text):
    from urllib.parse import quote
    return f'https://wa.me/{WA}?text={quote(text)}'

WA_HOSP = wa("Hello Zema Hospitality, I'd like to know more about the system for my restaurant.")
WA_ZEMA = wa('Hello ZEMA, ')
WA_COMM = wa("Hello Zema Production, I'd like to talk about a commercial project.")

def write(rel, text):
    p = os.path.join(ROOT, rel)
    if os.path.exists(p) and rel not in GENERATED:
        raise SystemExit(f'refusing to overwrite an existing file: {rel}')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)
    print('wrote', rel)

GENERATED = {'hospitality/index.html', 'index.zema.html', 'production/index.html', 'production/commercial/index.html',
             'hospitality/index.html', 'zema/about/index.html', 'zema/contact/index.html'}

# ---------------------------------------------------------------- ZEMA shell
def head(up, title, desc, path, image='img/p/na3a5629.jpg', extra_css='', ld=None, robots='', site_name='Zema Hospitality'):
    t = html.escape(title); d = html.escape(desc)
    return f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="theme-color" content="#0b0b0a">
{robots}<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{site_name}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant:ital,wght@0,300;0,400;1,300&family=Lato:wght@300;400&display=swap">
<link rel="stylesheet" href="{up}assets/zema.css?v={VER}">
{extra_css}{('<script type="application/ld+json">'+json.dumps(ld, ensure_ascii=False)+'</script>') if ld else ''}
</head>
<body>'''

def header(up, cur=''):
    def a(href, label, key):
        return f'<a href="{up}{href}"{" aria-current=\"page\"" if cur == key else ""}>{label}</a>'
    nav = a('production/', 'Production', 'production') + a('hospitality/', 'Hospitality', 'hospitality') + a('zema/about/', 'About', 'about') + a('zema/contact/', 'Contact', 'contact')
    return f'''
<header class="zh"><div class="wrap">
<a class="mark" href="{up or './'}" aria-label="ZEMA home"><img src="{up}img/zema/zema-wordmark-white.png" alt="ZEMA" width="106" height="22"></a>
<nav aria-label="Main">{nav}</nav>
<button class="menu" aria-expanded="false" aria-controls="zm">Menu</button>
</div></header>
<div class="zm" id="zm">{nav}<small>ZEMA · London</small></div>
'''

def footer(up):
    return f'''
<footer class="zf"><div class="wrap">
<div class="top">
<div><img src="{up}img/zema/zema-wordmark-white.png" alt="ZEMA" width="96" height="20" loading="lazy"><p>A London group with two businesses: Zema Production and Zema Hospitality.</p></div>
<div><h4>Production</h4><a href="{up}production/">Zema Production</a><a href="{up}portfolio/">Portfolio</a><a href="{up}services/">Wedding packages</a><a href="{up}production/commercial/">Commercial</a><a href="{up}contact/">Enquire</a></div>
<div><h4>Hospitality</h4><a href="{up}hospitality/">Zema Hospitality</a><a href="{up}hospitality/#features">What it does</a><a href="{up}hospitality/#restaurants">Restaurants</a><a href="{WA_HOSP}" target="_blank" rel="noopener">Get in touch</a></div>
<div><h4>ZEMA</h4><a href="{up}zema/about/">About</a><a href="{up}zema/contact/">Contact</a><a href="{IG}" target="_blank" rel="noopener">Instagram</a><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a></div>
</div>
<div class="base"><span>© <span id="yr">2026</span> ZEMA · London</span><span>Zema Production · Zema Hospitality</span></div>
</div></footer>
<script src="{up}assets/site.js?v=202611130101" defer></script>
<script src="{up}assets/zema.js?v={VER}" defer></script>
</body>
</html>
'''

def img(up, name, alt, sizes='(max-width: 900px) 100vw, 50vw', cls='', lazy=True):
    small = os.path.exists(os.path.join(ROOT, 'img/p/s', name))
    srcset = f' srcset="{up}img/p/s/{name} 800w, {up}img/p/{name} 1800w" sizes="{sizes}"' if small else ''
    return f'<img{" class=%s" % chr(34)+cls+chr(34) if cls else ""} src="{up}img/p/{name}" alt="{html.escape(alt)}"{" loading=\"lazy\"" if lazy else " fetchpriority=\"high\""} decoding="async"{srcset}>'

ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "ZEMA", "url": SITE + "/",
       "logo": SITE + "/img/zema/zema-wordmark-black.png", "sameAs": [IG],
       "address": {"@type": "PostalAddress", "addressLocality": "London", "addressCountry": "GB"},
       "subOrganization": [{"@type": "ProfessionalService", "name": "Zema Production", "url": SITE + "/production/"},
                           {"@type": "Organization", "name": "Zema Hospitality", "url": SITE + "/hospitality/"}]}

# ---------------------------------------------------------------- homepage
def home():
    up = ''
    work = [
        ('na3a1387.jpg', 'Bride and groom laughing together in black and white', 'Wedding', 'Production', ''),
        ('APP:app-floor.jpg', 'Zema Hospitality floor plan showing every table live', 'Live floor plan', 'Hospitality', 'wide'),
        ('na3a5005.jpg', 'A couple in traditional dress celebrating at night', 'Celebration', 'Production', ''),
        ('APP:app-guest-menu.jpg', 'A guest menu on a phone in English, Amharic and Tigrinya', 'Guest menu', 'Hospitality', ''),
        ('na3a7086.jpg', 'Couple on a church balcony in the city', 'Church & tradition', 'Production', ''),
        ('APP:app-kitchen.jpg', 'Zema Hospitality kitchen display with tickets in progress', 'Kitchen display', 'Hospitality', 'wide'),
        ('na3a8299.jpg', 'Couple in traditional dress with a basket of oranges', 'Pre-wedding', 'Production', ''),
    ]
    figs = []
    for src, alt, cap, who, cls in work:
        if src.startswith('APP:'):
            im = f'<img src="{up}img/zema/{src[4:]}" alt="{html.escape(alt)}" loading="lazy" decoding="async" style="object-fit:cover;object-position:left top">'
        else:
            im = img(up, src, alt, '(max-width: 900px) 80vw, 30vw')
        figs.append(f'<figure class="{cls}">{im}<figcaption><b>{cap}</b><span>{who}</span></figcaption></figure>')
    body = f'''
<main>
<section class="hero" aria-label="ZEMA">
<video autoplay muted loop playsinline preload="metadata" poster="{up}img/p/na3a5629.jpg"><source src="{up}img/hero-loop-sm.mp4" type="video/mp4" media="(max-width: 800px)"><source src="{up}img/hero-loop.mp4" type="video/mp4"></video>
<div class="wrap in">
<div><img class="wm" src="{up}img/zema/zema-wordmark-white.png" alt="ZEMA" width="520" height="108"><h1>Two businesses, one house. Stories told on camera, and the restaurants that bring people together.</h1></div>
<div class="doors">
<a class="door" href="{up}production/"><div><b>Zema Production</b><span>Weddings, events and commercial film</span></div><i aria-hidden="true">→</i></a>
<a class="door h" href="{up}hospitality/"><div><b>Zema Hospitality</b><span>The operating system for restaurants</span></div><i aria-hidden="true">→</i></a>
</div>
</div>
</section>

<section class="sec"><div class="wrap statement">
<div class="rise"><p class="kick">About ZEMA</p><h2 style="margin-top:16px">Built in London, made for people who gather</h2></div>
<div class="rise"><p class="lead">ZEMA began with a camera. Over seven years of weddings and celebrations, Zema Production became known for photography and film that honour the cultures and traditions behind every day.</p>
<p class="lead">The same eye for detail now runs Zema Hospitality, a system that helps restaurants serve better, from the first order to the final receipt. Two businesses, each with its own team and its own clients, under one name.</p>
<div class="acts"><a class="btn" href="{up}zema/about/">Our story</a></div></div>
</div></section>

<section aria-label="The two businesses"><div class="divs">
<a class="div rise" href="{up}production/">
{img(up, 'na3a1290.jpg', 'Bride and groom walking through a candlelit hotel corridor', '(max-width: 820px) 100vw, 50vw', 'bgimg')}
<p class="kick">Division one</p><h2>Zema Production</h2>
<p>Wedding and event photography and film, commercial production and cinematic storytelling, from London to anywhere in the world.</p>
<ul><li>Weddings</li><li>Events</li><li>Commercial</li><li>Film</li></ul>
<span class="go">Explore Production <span aria-hidden="true">→</span></span>
</a>
<a class="div hosp rise" href="{up}hospitality/">
<img class="bgimg" src="{up}img/zema/app-dashboard.jpg" alt="The Zema Hospitality owner dashboard" loading="lazy" decoding="async">
<p class="kick">Division two</p><h2>Zema Hospitality</h2>
<p>One system for the whole restaurant: owner, manager, waiters, kitchen, cashier and guests, on the phones and iPads you already have.</p>
<ul><li>Floor plan</li><li>Kitchen</li><li>Guest menu</li><li>Profit</li></ul>
<span class="go">Explore Hospitality <span aria-hidden="true">→</span></span>
</a>
</div></section>

<section class="sec"><div class="wrap">
<div class="work-h rise"><div><p class="kick">Selected work</p><h2 style="margin-top:12px">From the camera and the dining room</h2></div>
<div class="nav2" data-strip="strip"><button class="p" aria-label="Previous">←</button><button class="n" aria-label="Next">→</button></div></div>
<div class="strip rise" id="strip" tabindex="0" aria-label="Selected work, scroll sideways">{''.join(figs)}</div>
<p style="margin-top:14px;font-size:13px;color:var(--faint)">Hospitality screens show the demo restaurant with sample data.</p>
</div></section>

<section class="sec tight"><div class="wrap">
<div class="rise"><p class="kick">How we work</p><h2 style="margin-top:12px;font-size:clamp(32px,3.6vw,48px)">What runs through both businesses</h2></div>
<div class="vals">
<div class="rise"><h3>Culture first</h3><p>Habesha weddings, church ceremonies, Melse and Hammawiti, menus in Amharic and Tigrinya. We build around the traditions our clients live by.</p></div>
<div class="rise"><h3>Made with care</h3><p>A film edited frame by frame, a floor plan drawn table by table. Small details are what people remember.</p></div>
<div class="rise"><h3>Technology that serves</h3><p>Our own tools, the Zema Planner for couples and Zema Hospitality for restaurants, so the people we work with spend less time on admin.</p></div>
</div>
</div></section>

<section class="sec band"><div class="wrap founder">
<img class="rise" src="https://images-pw.pixieset.com/site/g7Q59r/WM3wRv/7O6A6643-Edit-01f05065-1000.JPG" alt="Abenezer Mesfin, founder of ZEMA" loading="lazy" decoding="async">
<div class="rise"><p class="kick">From the founder</p>
<blockquote style="margin-top:18px">My journey began with a love for art, photography and the stories that images can tell.</blockquote>
<cite>Abenezer Mesfin, founder</cite>
<p class="lead" style="margin-top:22px">With a background in Fine Art and filmmaking and over seven years photographing and filming weddings and events, Abenezer founded Zema Production. ZEMA brings that work together with Zema Hospitality.</p>
<div class="acts"><a class="btn" href="{up}zema/about/">About ZEMA</a></div></div>
</div></section>

<section class="sec"><div class="wrap">
<div class="rise"><p class="kick">Work with us</p><h2 style="margin-top:12px;font-size:clamp(34px,4vw,54px)">Where would you like to start?</h2></div>
<div class="routes">
<div class="route rise"><h3>A wedding, event or film</h3><p>Check your date, ask about packages or tell us about a commercial project.</p><div class="acts"><a class="btn solid" href="{up}contact/">Check your date</a><a class="btn" href="{up}production/commercial/">Commercial</a></div></div>
<div class="route hosp rise"><h3>A restaurant</h3><p>See how Zema Hospitality would work in your restaurant. Message us on WhatsApp and we’ll show you.</p><div class="acts"><a class="btn gold" href="{WA_HOSP}" target="_blank" rel="noopener">Get in touch</a><a class="btn" href="{up}hospitality/">How it works</a></div></div>
</div>
</div></section>
</main>'''
    return head(up, 'ZEMA · Zema Production and Zema Hospitality, London',
                'ZEMA is the London home of two businesses: Zema Production, wedding, event and commercial photography and film, and Zema Hospitality, the operating system for restaurants.',
                '/', ld=ORG) + header(up) + body + footer(up)

# ---------------------------------------------------------------- production landing (today's homepage, unchanged content)
def production():
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    def fix(url):
        if not url or re.match(r'^(https?:|//|#|mailto:|tel:|data:|\.\./)', url):
            return url
        if url == './':
            return './'
        return '../' + url
    src = re.sub(r'(href|src|poster)="([^"]*)"', lambda m: f'{m.group(1)}="{fix(m.group(2))}"', src)
    src = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + ', '.join(
        (lambda p: fix(p[0]) + (' ' + p[1] if len(p) > 1 else ''))(part.strip().split(' ', 1)) for part in m.group(1).split(',')) + '"', src)
    # the Production home is now /production/; the old home link becomes this page
    src = src.replace('<a href="../" aria-current="page">Home</a>', '<a href="./" aria-current="page">Home</a>')
    src = src.replace(f'href="{SITE}/"', f'href="{SITE}/production/"').replace(f'content="{SITE}/"', f'content="{SITE}/production/"')
    src = src.replace('"url": "https://www.zemaproduction.com/"', '"url": "https://www.zemaproduction.com/production/"')
    # one quiet way back to the group
    src = src.replace('<nav class="nav" aria-label="Main">', '<nav class="nav" aria-label="Main"><a href="../" title="ZEMA home">ZEMA</a>', 1)
    src = src.replace('<div class="mnav" id="mnav">\n', '<div class="mnav" id="mnav">\n<a href="../">ZEMA</a>', 1)
    src = src.replace('<nav class="nav" aria-label="Footer">', '<nav class="nav" aria-label="Footer"><a href="../">ZEMA</a>', 1)
    assert 'href="../about/"' in src and 'src="../img/p/' in src and 'href="../contact/"' in src
    return src

# ---------------------------------------------------------------- commercial (Production look, from the services page template)
def commercial():
    tpl = open(os.path.join(ROOT, 'services/index.html'), encoding='utf-8').read()
    top = tpl.split('<main>')[0]
    bottom = '</main>' + tpl.split('</main>')[1]
    top = re.sub(r'(href|src)="\.\./', r'\1="../../', top)
    bottom = re.sub(r'(href|src)="\.\./', r'\1="../../', bottom)
    top = re.sub(r'<title>[^<]*</title>', '<title>Commercial production · Zema Production</title>', top)
    d = 'Commercial photography and film by Zema Production in London: brand films, food and restaurant photography, product shoots, corporate events and social content.'
    top = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + d, top)
    top = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + d, top)
    top = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>Commercial production · Zema Production', top)
    top = top.replace(f'{SITE}/services/', f'{SITE}/production/commercial/')
    top = top.replace('aria-current="page"', '')
    top = top.replace('<nav class="nav" aria-label="Main">', '<nav class="nav" aria-label="Main"><a href="../../" title="ZEMA home">ZEMA</a>', 1)
    top = top.replace('<div class="mnav" id="mnav">\n', '<div class="mnav" id="mnav">\n<a href="../../">ZEMA</a><a href="./">Commercial</a>', 1)
    enquire = '../../contact/?package=' + 'Commercial%20production'
    items = [('Brand films', 'Short films that show who you are, for your website, launches and social channels.'),
             ('Food & restaurant photography', 'Menus, dishes and dining rooms photographed to make people hungry. A natural partner to Zema Hospitality.'),
             ('Product photography', 'Clean studio or styled lifestyle images for online shops, catalogues and adverts.'),
             ('Corporate events', 'Conferences, launches, galas and staff events covered in photography and film.'),
             ('Social content', 'Reels, short videos and photo sets planned for Instagram and TikTok.'),
             ('Music & creative', 'Music videos, portraits and creative projects with a cinematic finish.')]
    roman = ['I', 'II', 'III', 'IV', 'V', 'VI']
    cards = ''.join(f'<li><span class="jn">{roman[i]}</span><h3>{t}</h3><p>{p}</p></li>' for i, (t, p) in enumerate(items))
    main = f'''<main>
<section class="phead"><div class="wrap"><p class="italic">Commercial</p><h1 class="display xl">Commercial photography &amp; film</h1><p class="lead">The cinematic eye behind our weddings, brought to brands, restaurants, products and events. Tell us what you’re making and we’ll shape a shoot around it.</p>
<div class="hero-cta"><a class="pill solid" href="{enquire}">Enquire about a project</a><a class="pill" href="{WA_COMM}" target="_blank" rel="noopener">WhatsApp us</a></div></div></section>
<section class="sec tight flush-top"><div class="wrap">
<ol class="journey how rise">{cards}</ol>
</div></section>
<section class="sec"><div class="wrap">
<div class="xp-head rise"><div class="eyebrow">How it works</div><h2 class="display">From brief to delivery</h2><p class="lead">A short call to understand the brief, a plan with dates, locations and a fixed quote, then the shoot, edit and delivery in the formats you need. A commercial portfolio is coming soon.</p></div>
<div class="hero-cta center rise" style="margin-top:var(--gap-lg)"><a class="pill solid" href="{enquire}">Start an enquiry</a></div>
</div></section>
</main>'''
    return top + main + bottom


def hosp_header(up):
    nav = (f'<a href="#how">How it works</a><a href="#owner">For owners</a><a href="#profit">Profit</a>'
           f'<a href="{up}" title="Wedding and event photography and film">Zema Production</a>')
    return f'''
<header class="zh"><div class="wrap">
<a class="mark hm" href="./" aria-label="Zema Hospitality"><b>Zema</b> Hospitality</a>
<nav aria-label="Main">{nav}<a class="btn gold sm" href="{WA_HOSP}" target="_blank" rel="noopener">Get in touch</a></nav>
<button class="menu" aria-expanded="false" aria-controls="zm">Menu</button>
</div></header>
<div class="zm" id="zm">{nav}<a href="{WA_HOSP}" target="_blank" rel="noopener">Get in touch</a><small>Zema Hospitality · London</small></div>
'''

def hosp_footer(up):
    return f'''
<section class="other"><div class="wrap">
<p class="kick">Other services</p>
<a class="oprod" href="{up}">
<img src="{up}img/p/s/na3a5629.jpg" alt="A bride and groom embracing, photographed by Zema Production" loading="lazy" decoding="async">
<div><h2>Zema Production</h2><p>Wedding and event photography and film in London and worldwide, from the same founder.</p><span class="go">Visit Zema Production <span aria-hidden="true">→</span></span></div>
</a>
</div></section>
<footer class="zf"><div class="wrap">
<div class="base" style="margin-top:0;border-top:0;padding-top:0">
<span>© <span id="yr">2026</span> Zema Hospitality · London</span>
<span><a href="{up}" style="display:inline;padding:0">Zema Production</a> · <a href="{WA_HOSP}" target="_blank" rel="noopener" style="display:inline;padding:0">WhatsApp</a> · <a href="{APP}" target="_blank" rel="noopener" style="display:inline;padding:0">Restaurant sign-in</a></span>
</div>
</div></footer>
<script src="{up}assets/site.js?v=202611130101" defer></script>
<script src="{up}assets/zema.js?v={VER}" defer></script>
</body>
</html>
'''

# ---------------------------------------------------------------- hospitality
EXAMPLES = [
    ('Tsehay Kitchen', 'Ethiopian restaurant', 'Full service with floor plan, kitchen display and the guest menu in three languages.', 'sun'),
    ('Merkato Café & Bar', 'Café, bar and shisha', 'Quick counter orders and open tabs, with coffee, drinks and shisha on one menu.', 'cup'),
    ('Gojo Grill House', 'Grill restaurant', 'Busy weekend service with sharing platters, split bills and digital receipts.', 'hut'),
]
def logo_svg(kind, name):
    marks = {
        'sun': '<circle cx="32" cy="32" r="11" fill="#d9ba78"/><g stroke="#d9ba78" stroke-width="3" stroke-linecap="round">' + ''.join(
            f'<line x1="{32+17*__import__("math").cos(i*0.785):.1f}" y1="{32+17*__import__("math").sin(i*0.785):.1f}" x2="{32+24*__import__("math").cos(i*0.785):.1f}" y2="{32+24*__import__("math").sin(i*0.785):.1f}"/>' for i in range(8)) + '</g>',
        'cup': '<path d="M14 26h30v10a15 15 0 0 1-30 0z" fill="none" stroke="#d9ba78" stroke-width="3"/><path d="M44 29h4a6 6 0 0 1 0 12h-5" fill="none" stroke="#d9ba78" stroke-width="3"/><path d="M22 12c-3 4 3 6 0 10M30 12c-3 4 3 6 0 10M38 12c-3 4 3 6 0 10" fill="none" stroke="#d9ba78" stroke-width="2.5" stroke-linecap="round"/>',
        'hut': '<path d="M8 34 32 10l24 24" fill="none" stroke="#d9ba78" stroke-width="3" stroke-linejoin="round"/><path d="M15 31v20h34V31" fill="none" stroke="#d9ba78" stroke-width="3"/><path d="M27 51V40h10v11" fill="none" stroke="#d9ba78" stroke-width="3"/><circle cx="32" cy="8" r="3" fill="#d9ba78"/>',
    }
    return f'<svg viewBox="0 0 64 64" width="64" height="64" role="img" aria-label="{html.escape(name)} sample logo">{marks[kind]}</svg>'

def hospitality():
    up = '../'
    css = f'<link rel="stylesheet" href="{up}assets/hospitality.css?v={VER}">\n'
    I = lambda n: f'{up}img/zema/{n}'
    def phone(n, alt): return f'<div class="dev phone"><img src="{I(n)}" alt="{html.escape(alt)}" loading="lazy" decoding="async"></div>'
    def tab(n, alt): return f'<div class="dev tablet"><img src="{I(n)}" alt="{html.escape(alt)}" loading="lazy" decoding="async"></div>'
    steps = [
        ('Guest', 'The guest scans the QR code on the table',
         'The menu opens on their own phone, with no app to download. Large food photos, the story behind each dish and a switch between English, Amharic and Tigrinya. From the same page they can call the waiter, send an order for the waiter to approve, or ask for the bill.',
         phone('app-guest-menu.jpg', 'The guest menu on a phone after scanning the table QR code')),
        ('Waiter', 'The waiter takes the order at the table',
         'On their phone the waiter taps the table, picks the dishes, adds notes like “no onions” and presses Send. No paper, no walking to the kitchen.',
         phone('app-order.jpg', 'A waiter taking an order for a table on a phone')),
        ('Kitchen', 'The order lands on the kitchen screen instantly',
         'The kitchen sees every ticket the moment it is sent, with the table, the notes and a timer. Chefs tap Start, then Ready, so everyone knows where each order is.',
         tab('app-kitchen-ipad.jpg', 'The kitchen display on an iPad with tickets in progress')),
        ('Waiter', 'The waiter is told the food is ready',
         'The waiter’s phone shows which of their tables have food ready to serve and which guests are asking for the bill, so nothing waits on the pass.',
         phone('app-waiter.jpg', 'The waiter’s shift view showing food ready to serve')),
        ('Cashier', 'The bill is paid at the table or the till',
         'Card, cash or Apple Pay. Split the bill equally, by person or by item, add a discount or service charge, and the table is freed for the next guests.',
         tab('app-bills.jpg', 'Open bills and payments on an iPad')),
        ('Guest', 'The guest takes the receipt home on their phone',
         'Instead of paper, the waiter shows a QR code. The guest scans it and keeps a private copy of the receipt for 90 days, ready to save as a PDF or share.',
         '<div class="pair">' + phone('app-receipt-qr.jpg', 'The receipt QR code shown by the waiter') + phone('app-receipt.jpg', 'The digital receipt on the guest’s phone') + '</div>'),
    ]
    flow = ''.join(
        f'<li class="step rise"><div class="txt"><span class="num">{i + 1}</span><p class="who">{w}</p><h3>{t}</h3><p>{d}</p></div><div class="pic">{pic}</div></li>'
        for i, (w, t, d, pic) in enumerate(steps))
    notes = [('Payment taken', '£88.31 · Table 4 · Card', 'now'), ('New guest order', 'Table 7 is waiting for approval', '2 min ago'),
             ('Bill requested', 'Table 12 asked for the bill', '5 min ago'), ('Stock running low', 'Injera · 6 left', '18 min ago'),
             ('New booking', 'Saturday 19:30 · 6 guests', '1 h ago')]
    ntf = ''.join(f'<div class="ntf"><span class="ap">Z</span><div><b>Zema Kitchen <small>{w}</small></b><strong>{t}</strong><span>{d}</span></div></div>' for t, d, w in notes)
    roles = [('Owner', 'Sales, profit, staff, menu and prices, live from anywhere.'), ('Manager', 'Runs the floor, reservations, stock and the team on shift.'),
             ('Waiters', 'Take orders, split bills and get told when food is ready.'), ('Kitchen', 'A clear screen of tickets in the order they need cooking.'),
             ('Cashier', 'Card, cash and Apple Pay, refunds and the day’s payments.'), ('Guests', 'The menu on their phone in three languages, and a digital receipt.')]
    rlist = ''.join(f'<li><b>{r}</b><span>{d}</span></li>' for r, d in roles)
    more = ['Reservations and table holds', 'Stock and items running low', 'Staff sign in with their own PIN', 'Walk-outs and comped items recorded',
            'Reports by day, week, month and year', 'Best-selling dishes and top waiters', 'Works as an app on iPhone and iPad', 'Set up for you by our team']
    mlist = ''.join(f'<li>{m}</li>' for m in more)
    themes = ''.join(f'<figure><img src="{I("theme-" + k + ".jpg")}" alt="Zema Kitchen guest menu in the {n} theme" loading="lazy" decoding="async"><figcaption>{n}</figcaption></figure>'
                     for k, n in [('habesha', 'Habesha Gold'), ('coffee', 'Coffee Ceremony'), ('emerald', 'Emerald'), ('ivory', 'Ivory')])
    body = f"""
<main class="hz">
<section class="hhero"><div class="wrap">
<div class="copy"><p class="kick">Zema Hospitality</p><h1>The operating system for restaurants</h1>
<p class="lead">From the moment a guest scans the menu to the moment they pay, every phone and iPad in your restaurant works together, and you can watch it all live.</p>
<div class="acts"><a class="btn gold" href="{WA_HOSP}" target="_blank" rel="noopener">Get in touch on WhatsApp</a><a class="btn" href="#how">See how it works</a></div></div>
<div class="stage"><img class="lap" src="{I('app-dashboard.jpg')}" alt="The Zema Hospitality owner dashboard" fetchpriority="high" decoding="async"><img class="ph" src="{I('app-guest-menu.jpg')}" alt="The guest menu on a phone" decoding="async"></div>
</div></section>

<nav class="jump" aria-label="On this page"><div class="wrap"><a href="#how">How it works</a><a href="#owner">For the owner</a><a href="#menu">Live menu</a><a href="#profit">Profit</a><a href="#restaurants">Your look</a><a href="#start">Getting started</a></div></nav>

<section class="sec" id="how"><div class="wrap">
<div class="rise head"><p class="kick">How it works</p><h2>From the table to the kitchen and back, in six steps</h2>
<p class="lead">Follow one table at Zema Kitchen, our demo restaurant, from the first scan to the final receipt.</p></div>
<ol class="flow">{flow}</ol>
</div></section>

<section class="sec band-g" id="owner"><div class="wrap duo">
<div class="rise"><p class="kick">For the owner</p><h2>Watch your restaurant live, wherever you are</h2>
<p class="lead">The dashboard shows today’s sales, open tables, what the kitchen is cooking and which guests are waiting, updating every few seconds. On the floor plan you see who is seated, eating or asking for the bill at every table.</p>
<p class="lead" style="margin-top:14px">Choose the notifications you want on your phone. Turn on <b class="g">every payment</b> and you see the money come in as it happens, even when you are not there.</p></div>
<div class="live rise"><img class="dash" src="{I('app-floor.jpg')}" alt="The live floor plan with every table’s status" loading="lazy" decoding="async"><div class="ntfs" aria-label="Example notifications on the owner’s phone">{ntf}</div></div>
</div></section>

<section class="sec" id="menu"><div class="wrap duo rev">
<div class="rise"><p class="kick">Live menu</p><h2>Change the menu in seconds</h2>
<ul class="ticks"><li><b>Sold out?</b> Tap the dish to Sold out and it disappears from every waiter’s phone and the guest menu at once.</li><li><b>New price?</b> Change it once and the order screen, the till and the guest menu all update.</li><li><b>Happy hour or late-night prices</b> switch on and off by themselves at the times you set.</li><li><b>Hide a dish</b> for the season and bring it back with one tap.</li></ul></div>
<div class="rise">{tab('app-menu.jpg', 'The menu screen where dishes are switched between Available, Sold out and Hidden')}</div>
</div></section>

<section class="sec band-g" id="profit"><div class="wrap">
<div class="rise head"><p class="kick">Costs, profit and daily income</p><h2>Know what you really make, every day</h2>
<p class="lead">Add what each dish costs you and your running costs once. Zema Hospitality does the sums for today, the last seven days, the month and the year.</p></div>
<div class="sum rise" aria-label="How profit is worked out"><div><b>Sales</b><span>every payment, live</span></div><i>−</i><div><b>Food &amp; drink cost</b><span>what each dish costs you</span></div><i>−</i><div><b>Running costs</b><span>rent, wages, bills</span></div><i>=</i><div class="res"><b>Profit</b><span>today, week, month, year</span></div></div>
<div class="duo" style="margin-top:44px">
<div class="rise">{tab('app-profit.jpg', 'Costs and profit, with the most profitable dishes')}</div>
<ul class="ticks rise"><li><b>Daily income</b> on the dashboard, compared with the same day last week.</li><li><b>Most profitable dishes</b>, not just the best sellers, so you know what to push.</li><li><b>Running costs</b> by type, shared out per day, so a quiet Tuesday and a busy Saturday are both honest.</li><li><b>Reports</b> by hour, day, month and year, plus covers, average spend and each waiter’s sales.</li></ul>
</div>
<p class="note">Figures shown are sample data from the demo restaurant.</p>
</div></section>

<section class="sec tight"><div class="wrap roles-w">
<div class="rise"><p class="kick">One system, every role</p><h2>Everyone sees exactly what they need</h2></div>
<ul class="roles rise">{rlist}</ul>
</div></section>

<section class="sec tight"><div class="wrap">
<div class="rise"><p class="kick">Also included</p><h2 style="max-width:20ch">Built for Habesha restaurants, ready for any restaurant</h2></div>
<ul class="more rise">{mlist}</ul>
</div></section>

<section class="sec" id="restaurants"><div class="wrap">
<div class="rise"><p class="kick">Your restaurant, your look</p><h2>Every restaurant gets its own menu, colours and team</h2>
<p class="lead" style="margin-top:16px">Here is Zema Kitchen, our demo restaurant, in four of the themes a restaurant can choose from. Your menu, photos and floor plan are set up just for you.</p></div>
<div class="themes rise">{themes}</div>
</div></section>

<section class="sec tight" id="start"><div class="wrap duo">
<div class="rise"><p class="kick">Getting started</p><h2>We set it up with you</h2></div>
<ol class="steps rise"><li><b>A short visit or call</b><span>We look at your menu, your room and how your team works.</span></li><li><b>We build your restaurant</b><span>Menu with photos and three languages, your floor plan, your colours, your staff and QR codes for your tables.</span></li><li><b>You open on the system</b><span>Your team signs in on their own phones and iPads. One simple monthly subscription.</span></li></ol>
</div></section>

<section class="sec cta-g"><div class="wrap">
<div class="rise"><h2>See it running in your restaurant</h2><p class="lead" style="margin-top:14px">Message us on WhatsApp and we’ll arrange a demo at a time that suits you.</p>
<div class="acts"><a class="btn gold" href="{WA_HOSP}" target="_blank" rel="noopener">Get in touch on WhatsApp</a><a class="btn" href="{APP}" target="_blank" rel="noopener">Restaurant sign-in</a></div></div>
</div></section>
</main>"""
    ld = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Zema Hospitality", "applicationCategory": "BusinessApplication",
          "operatingSystem": "Web, iOS, iPadOS", "url": SITE + "/hospitality/", "publisher": {"@type": "Organization", "name": "Zema Production"}}
    return head(up, 'Zema Hospitality · The operating system for restaurants',
                'See how Zema Hospitality works: guests scan the QR menu, waiters send orders to the kitchen, bills are paid and receipts go to the guest’s phone, while the owner watches sales, payments and profit live.',
                '/hospitality/', image='img/zema/app-dashboard.jpg', extra_css=css, ld=ld) + hosp_header(up) + body + hosp_footer(up)

# ---------------------------------------------------------------- about ZEMA
def about():
    up = '../../'
    body = f'''
<main>
<section class="phead"><div class="wrap"><p class="kick">About ZEMA</p><h1>One founder, two businesses, one standard</h1>
<p class="lead">ZEMA is the London home of Zema Production and Zema Hospitality. Each has its own team, its own clients and its own way of working. What they share is a founder and a belief that the details matter.</p></div></section>
<section class="sec tight"><div class="wrap statement">
<div class="rise"><p class="kick">Where it started</p><h2 style="margin-top:16px">With a camera</h2></div>
<div class="rise"><p class="lead">Abenezer Mesfin came to photography through Fine Art and filmmaking. Over more than seven years of weddings and events he built Zema Production, known for cinematic photography and film that stay true to the cultures and traditions of each celebration.</p>
<p class="lead">To run those weddings well, he built his own tools, starting with the Zema Planner that every couple now uses.</p></div>
</div></section>
<section class="sec tight"><div class="wrap statement">
<div class="rise"><p class="kick">Where it’s going</p><h2 style="margin-top:16px">Into the dining room</h2></div>
<div class="rise"><p class="lead">Zema Hospitality grew from the same idea: give people who look after guests a system that respects their time. It connects the owner, waiters, kitchen and guests of a restaurant in one place, with menus in English, Amharic and Tigrinya.</p></div>
</div></section>
<section aria-label="The two businesses"><div class="divs">
<a class="div rise" href="{up}production/">{img(up, 'na3a5005.jpg', 'A couple in traditional dress celebrating at night', '(max-width: 820px) 100vw, 50vw', 'bgimg')}<h2>Zema Production</h2><p>Weddings, events, commercial and film.</p><span class="go">Visit Production <span aria-hidden="true">→</span></span></a>
<a class="div hosp rise" href="{up}hospitality/"><img class="bgimg" src="{up}img/zema/app-floor.jpg" alt="Zema Hospitality floor plan" loading="lazy" decoding="async"><h2>Zema Hospitality</h2><p>The operating system for restaurants.</p><span class="go">Visit Hospitality <span aria-hidden="true">→</span></span></a>
</div></section>
<section class="sec"><div class="wrap"><div class="rise"><h2 style="font-size:clamp(32px,3.6vw,48px)">Talk to ZEMA</h2><div class="acts"><a class="btn solid" href="{up}zema/contact/">Contact</a><a class="btn" href="{up}about/">Abenezer’s story</a></div></div></div></section>
</main>'''
    return head(up, 'About ZEMA', 'ZEMA is the London home of Zema Production, photography and film, and Zema Hospitality, the operating system for restaurants, founded by Abenezer Mesfin.',
                '/zema/about/', ld=ORG) + header(up, 'about') + body + footer(up)

# ---------------------------------------------------------------- contact ZEMA
def contact():
    up = '../../'
    body = f'''
<main>
<section class="phead"><div class="wrap"><p class="kick">Contact ZEMA</p><h1>Choose the right door</h1>
<p class="lead">Each business answers its own messages, so you reach the right person first time.</p></div></section>
<section class="sec tight" style="padding-top:0"><div class="wrap">
<div class="routes" style="margin-top:0">
<div class="route rise"><p class="kick">Zema Production</p><h3>Weddings, events and commercial</h3><p>Check your date, ask about packages or start a commercial project. Your enquiry goes straight to our planning team.</p><div class="acts"><a class="btn solid" href="{up}contact/">Check your date</a><a class="btn" href="{up}production/commercial/">Commercial</a></div></div>
<div class="route hosp rise"><p class="kick">Zema Hospitality</p><h3>Restaurants</h3><p>Ask for a demo or tell us about your restaurant. We reply on WhatsApp.</p><div class="acts"><a class="btn gold" href="{WA_HOSP}" target="_blank" rel="noopener">Get in touch</a></div></div>
</div>
<div class="statement rise" style="margin-top:72px">
<div><h2 style="font-size:clamp(28px,3vw,40px)">Anything else</h2></div>
<div><p class="lead">Press, partnerships or a general question about ZEMA: message us on WhatsApp on <b style="font-weight:400;color:var(--ink)">+44 7449 727801</b> or on Instagram.</p>
<div class="acts"><a class="btn" href="{WA_ZEMA}" target="_blank" rel="noopener">WhatsApp</a><a class="btn" href="{IG}" target="_blank" rel="noopener">Instagram</a></div></div>
</div>
</div></section>
</main>'''
    return head(up, 'Contact ZEMA', 'Contact ZEMA: Zema Production for weddings, events and commercial work, or Zema Hospitality for restaurants.',
                '/zema/contact/') + header(up, 'contact') + body + footer(up)

if __name__ == '__main__':
    write('hospitality/index.html', hospitality())
