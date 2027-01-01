"""Build the static site. python _tools/build.py PATH_TO_GAME [--preview] (requires beautifulsoup4)."""
import json
import re
import shutil
import sys
import unicodedata
from html import escape as e
from pathlib import Path
from bs4 import BeautifulSoup

TOOLS = Path(__file__).resolve().parent
SITE = TOOLS.parent
GAME = Path(sys.argv[1]).resolve()
BASE = 'https://herofall.net'
LANG = ['fr', 'en', 'es', 'de', 'it', 'id', 'tr', 'pl']
VIDEOS = dict(zip(LANG, ['l-sIUiL-JU8','GUpARBZVnY4','4DsXtuT1DXM','SjGQYaVDAPo']))
PLAY = 'https://play.google.com/store/apps/details?id=fr.ixelia.herofall'
CAP = dict(heroes='index', start='summon', team='team', seals='portal', boss='battle', events='arena', builds='battle', codes='guild_ranking', press='boss_fight')
LEGAL = ['privacy', 'terms', 'legal', 'delete-account']


def read(file):
    return file.read_text(encoding='utf-8-sig')


def save(path, text):
    dest = SITE / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text.rstrip() + '\n', encoding='utf-8', newline='\n')


def parts(file):
    blocks = {}
    for line in read(TOOLS / file).splitlines():
        if line.startswith('# '):
            block = blocks[line[2:]] = []
        elif line:
            columns = line.format_map(COUNTS).split('|')
            assert len(columns) == (3 if file == 'pages.txt' else 1 if line.startswith('@') else len(LANG))
            block.append(columns)
    return blocks


SOURCE = read(GAME/'scripts/data/hero_db.gd')


def data(key, source=SOURCE):
    start = source.split('const '+key+' := ', 1)[1]
    end = {'[':']', '{':'}'}[start[0]]
    block = start.split('\n'+end, 1)[0] + end
    # Ignore GDScript comments, including trailing comments, without touching strings.
    block = re.sub(r'"(?:\\.|[^"\\])*"|#[^\n]*', lambda m: '' if m[0].startswith('#') else m[0], block)
    block = re.sub(r'Color\([0-9., ]+\)', 'null', block)
    return json.loads(re.sub(r',\s*([\]}])', r'\1', block))


HEROES = data('HEROES')
SKILLS = data('SKILLS')
BONDS = data('BONDS', read(GAME/'scripts/data/bond_db.gd'))
FACTIONS = data('FACTIONS')
FACTION = {i:f['name'] for f in FACTIONS for i in f['heroes']}
if (not HEROES or HEROES.keys() != FACTION.keys()
        or len(FACTION) != sum(len(f['heroes']) for f in FACTIONS)):
    raise ValueError('Chaque héros doit appartenir à une et une seule faction.')


def constant(file, key):
    source = read(GAME / 'scripts/data' / file)
    value = re.search(rf'(?m)^const\s+{key}\s*:=\s*(.+)$', source)
    if not value:
        raise ValueError(f'{key} introuvable dans {file}')
    return json.JSONDecoder().raw_decode(value[1])[0]


# Same rule as HeroDB.is_exclusive(), including StoryDB.FINAL_HERO even
# if the story reward has no explicit "exclusive" flag.
FINAL = constant('story_db.gd', 'FINAL_HERO')
KNIGHTS = constant('guild_db.gd', 'KNIGHTS')['ids']
EXCLUSIVE = [i for i,h in HEROES.items() if h.get('exclusive', False) or i == FINAL]
if FINAL and FINAL not in HEROES:
    raise ValueError('Récompense du Fil rouge absente du catalogue')
COUNTS = dict(total=len(HEROES), summonable=len(HEROES)-len(EXCLUSIVE), exclusive=len(EXCLUSIVE),
              factions=len(FACTIONS), elements=len({h['element'] for h in HEROES.values()}),
              languages=len(LANG))
PAGES = parts('pages.txt')
GUIDES = parts('guides.txt')
HOME = json.loads(read(TOOLS/'home.json'))
TEMPLATE = read(TOOLS/'home.tpl')
print('Catalogue', COUNTS)

portrait_dir = SITE/'img/portraits'
portrait_dir.mkdir(exist_ok=True)
for hero in HEROES:
    assert re.fullmatch('[a-z0-9_]+',hero)
    source=GAME/f'assets/heroes_small/{hero}.webp'
    dest=portrait_dir/f'{hero}.webp'
    if not dest.exists() or dest.read_bytes()!=source.read_bytes():
        shutil.copyfile(source, dest)


def route(key, lang):
    prefix = '/' if lang=='fr' else f'/{lang}/'
    slug = PAGES[key][LANG.index(lang)][0]
    return prefix + (slug+'/' if slug else '')


def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))


class Edition:
    def __init__(self, lang):
        self.lang = lang
        self.n = LANG.index(lang)
        self.video = 'https://www.youtube.com/watch?v='+VIDEOS.get(lang, VIDEOS['en'])
        self.play = PLAY+'&hl='+lang
        self.po = {}
        if lang!='fr':
            text = read(GAME / f'i18n/{lang}.po')
            self.po = {json.loads(a):json.loads(b) for a,b in re.findall(r'^msgid (".*")\nmsgstr (".*")',text,re.M)}
        self.names = {i:self.tr(h['name']) for i,h in HEROES.items()}
        self.wiki = self.url('heroes')
        self.guides = self.pick('Guides|Guides|Guías|Ratgeber|Guide|Panduan|Rehberler|Poradniki')
        self.trailer = self.pick('Bande-annonce|Watch trailer|Ver tráiler|Trailer ansehen|Trailer in inglese|Cuplikan bahasa Inggris|İngilizce fragman|Zwiastun po angielsku')

    def tr(self, term):
        return self.po.get(term) or term

    def pick(self, line):
        return line.split('|')[self.n]

    def url(self, key):
        return route(key, self.lang)

    def title(self, key):
        return PAGES[key][self.n][1]

    def head(self, key):
        _, title, desc = PAGES[key][self.n]
        if key!='home':
            title += ' | Herofall: Legends'
        link = BASE + self.url(key)
        pic = BASE + '/img/keyart.jpg'
        alternates = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{route(key,l)}">' for l in LANG)
        if key=='boss':
            pic=BASE+'/img/world-boss.jpg'
        elif key not in ('home','press'):
            pic=BASE+f'/img/cap/{self.lang}/{CAP[key]}.jpg'
        schema = {'@context':'https://schema.org','@type':'CollectionPage' if key=='heroes' else 'WebPage',
                  'url':link,'name':title,'image':pic,'description':desc,'inLanguage':self.lang,
                  'isPartOf':{'@type':'WebSite','url':BASE+'/','name':'Herofall: Legends'}}
        if key=='home':
            schema['mainEntity'] = {'@type':'VideoGame','name':'Herofall: Legends','gamePlatform':'Android',
                                   'inLanguage':LANG,'image':pic,'url':link,'installUrl':self.play,
                                   'publisher':{'@type':'Organization','name':'IXELIA'},
                                   'trailer':{'@type':'VideoObject','name':self.trailer+' – Herofall: Legends',
                                              'url':self.video,'thumbnailUrl':BASE+f'/img/cap/{self.lang}/battle.jpg',
                                              'uploadDate':'2027-01-01','duration':'PT30S','inLanguage':self.lang if self.lang in VIDEOS else 'en'}}
        return f'''<!doctype html>
<html lang="{self.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{link}">
{alternates}
<link rel="alternate" hreflang="x-default" href="{BASE}{route(key,'fr')}">
<meta name="theme-color" content="#070b18">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Herofall: Legends">
<meta property="og:locale" content="{self.pick('fr_FR|en_US|es_ES|de_DE|it_IT|id_ID|tr_TR|pl_PL')}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{pic}">
<meta property="og:url" content="{link}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.png">
<link rel="stylesheet" href="/style.css">
<link rel="stylesheet" href="/guides.css">
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script>
<script defer src="/guides.js"></script>
<script defer src="/audience.js"></script>
</head>
<body>'''

    def base(self, key):
        soup = BeautifulSoup(TEMPLATE.format_map(COUNTS),'html.parser')
        for tag in soup.select('[data-t]'):
            token = tag.attrs.pop('data-t')
            if self.lang!='fr':
                tag.string = HOME[self.lang][token].format_map(COUNTS)
            if token=='e2':
                tag.string = self.pick('Aucune publicité en jeu|No in-game ads|Sin anuncios en el juego|Keine Werbung im Spiel|Nessuna pubblicità in gioco|Tanpa iklan dalam gim|Oyunda reklam yok|Gra bez reklam')
        for tag in soup.select('img'):
            tag['src'] = '/' + tag['src'].replace('/fr/',f'/{self.lang}/')
        soup.select_one('#grande')['alt'] = soup.select_one('#legende').string = soup.select_one('[data-voir="summon"] span').text
        soup.select_one('#grande')['loading']='lazy'
        for a in soup.select('a.bouton'):
            a['href']=self.play
        soup.select_one('.marque')['href']=self.url('home')
        for a in soup.select('.pied nav a'):
            a['href']='/'+a['href']+'?lang='+self.lang
        soup.select_one('.pied nav')['aria-label']=self.pick('Informations légales|Legal information|Información legal|Rechtliche Hinweise|Informazioni legali|Informasi hukum|Yasal bilgiler|Informacje prawne')
        nav = soup.select_one('.menu')
        nav['aria-label']=self.pick('Navigation|Navigation|Navegación|Navigation|Navigazione|Navigasi|Gezinme|Nawigacja')
        for a in nav.select('a'):
            a['href']=self.wiki if a['href']=='#heros' else self.url('home')+a['href']
        nav.append(soup.new_tag('a',href=self.url('home')+'#guides'))
        nav.find_all('a')[-1].string=self.guides
        mobile=soup.new_tag('a',href=self.url('home')+'#guides')
        mobile['class']='mobile-guides'
        mobile.string=self.guides
        nav.insert_after(mobile)
        langs=soup.select_one('.langues')
        langs.clear()
        langs['aria-label'] = self.tr('Langue')
        for lang in LANG:
            tag=soup.new_tag('a',href=route(key,lang),hreflang=lang,lang=lang)
            tag.string=lang.upper()
            if lang==self.lang:
                tag['aria-current']='page'
            langs.append(tag)
        return soup

    def tiles(self, current):
        label=self.pick('Guides de jeu|Game guides|Guías de juego|Spielratgeber|Guide di gioco|Panduan bermain|Oyun rehberleri|Poradniki do gry')
        titles=self.pick('Explorer Herofall|Explore Herofall|Explora Herofall|Herofall entdecken|Esplora Herofall|Jelajahi Herofall|Herofall’u keşfet|Odkryj Herofall')
        blocks=[]
        for key,picture in CAP.items():
            if key==current:
                continue
            image=f'/img/cap/{self.lang}/mini/{picture}.jpg'
            if key=='press':
                image='/img/keyart.jpg'
            elif key=='boss':
                image='/img/world-boss.jpg'
            blocks.append(f'<a href="{self.url(key)}"><img loading="lazy" src="{image}" width="320" height="180" alt=""><span>{e(self.title(key))}</span></a>')
        return f'<section class="large explore" id="guides"><span class="surtitre">{label}</span><h2>{titles}</h2><div class="tiles">{"".join(blocks)}</div></section>'

    def render(self, key):
        soup=self.base(key)
        notice=''
        if '--preview' in sys.argv[2:] and key in ('home','heroes','seals','press'):
            message=self.pick(
                "Le catalogue inclut les nouveaux héros de la mise à jour. Leur disponibilité dépend de la version installée."
                "|This roster includes the new heroes from the update. Their availability depends on your installed game version."
                "|El catálogo incluye los nuevos héroes de la actualización. Su disponibilidad depende de la versión instalada."
                "|Diese Übersicht enthält die neuen Helden des Updates. Ihre Verfügbarkeit hängt von der installierten Spielversion ab.|Questo elenco include i nuovi eroi dell’aggiornamento, la cui disponibilità dipende dalla versione di gioco installata.|Daftar ini termasuk pahlawan baru dari pembaruan. Ketersediaan mereka tergantung pada versi permainan yang terpasang.|Bu liste güncellemeden gelen yeni kahramanları içerir. Bu kahramanların mevcutluğu oyun sürümüne bağlıdır.|Lista zawiera nowych bohaterów z aktualizacji, których dostępność zależy od zainstalowanej wersji gry.")
            notice=f'<p class="basis roster-note">{e(message)}</p>'
        if key=='home':
            if notice:
                soup.select_one('.chiffres').append(BeautifulSoup(notice,'html.parser'))
            soup.select_one('#jeu').insert_before(BeautifulSoup(self.tiles(key),'html.parser'))
            cta=f'<a class="trailer" href="{self.video}"><span aria-hidden="true">▶</span> {self.trailer}</a>'
            soup.select_one('.scene .boutons').append(BeautifulSoup(cta,'html.parser'))
            soup.select_one('#heros .chapo').append(BeautifulSoup(f' <a href="{self.wiki}">{self.title("heroes")}</a>','html.parser'))
            main=str(soup.main)
        else:
            intro=PAGES[key][self.n][2]
            back=self.pick('Accueil|Home|Inicio|Startseite|Home|Beranda|Ana sayfa|Start')
            nav=f'<nav class="crumb"><a href="{self.url("home")}">{back}</a> / <a href="{self.url("home")}#guides">{self.guides}</a></nav>'
            heading=f'<h1>{e(self.title(key))}</h1><p class="lead">{e(intro)}</p>'
            inner=self.codex() if key=='heroes' else self.article(key)
            main=f'<main><div class="large handbook">{nav}{heading}{notice}{inner}</div>{soup.select_one(".appel")}{self.tiles(key)}</main>'
        return f'{self.head(key)}\n{soup.header}\n{main}\n{soup.footer}\n</body>\n</html>'


    def hero_links(self, ids):
        return '<div class="squad">'+''.join(
            f'<a href="{self.wiki}#{i}"><img width="66" height="66" loading="lazy" src="/img/portraits/{i}.webp" alt="">{e(self.names[i])}</a>' for i in ids)+'</div>'

    def calendar(self):
        src=read(GAME/'scripts/data/event_db.gd')
        def number(k):
            return int(re.search('const '+k+r' := (\d+)',src)[1])
        period=number('PERIOD_DAYS')*86400
        start=number('START_DAY')*86400-number('DAY_OFFSET')
        labels={'arena':"Grand tournoi d'Arène",'summon':"Course à l'invocation",'tower':"Ascension de la Tour",'faction':"Guerre des factions",'boss':"Défi du Boss de clan"}
        names=[]
        for item in data('ROTATION',re.sub(r'(?m)[ ]+#.*$', '',src)):
            if item['kind']=='dungeon':
                name=self.tr('Tournoi de ')+['Nyxara','Kraal','Volkan','Sylvarah'][item['dungeon']]
            else:
                name=self.tr(labels[item['kind']])
            names.append(e(name))
        items=''.join(f'<li>{name}</li>' for name in names)
        return f'<div id="events" data-period="{period}" data-start="{start}" data-now="{self.pick("En cours|Now|En curso|Aktuell|Ora|Sekarang|Şimdi|Teraz")}"><ol>{items}</ol></div>'

    def article(self, key):
        p=self.pick
        pic=CAP[key]
        path='/img/world-boss.jpg' if key=='boss' else f'/img/cap/{self.lang}/{pic}.jpg'
        body=f'<article class="story"><img class="cover" width="1280" height="720" alt="{e(self.title(key))}" src="{path}">'
        if key=='events':
            body='<article class="story">'
        if key=='press':
            body+=f'<h2>Herofall: Legends</h2><p>'+p(
                "RPG de collection au tour par tour édité par IXELIA sur Android. Formez une équipe de quatre parmi {total} héros pour explorer la campagne et combattre dans l’arène. Gratuit avec achats facultatifs. Disponible en {languages} langues.|A turn-based hero collection RPG published by IXELIA for Android. Assemble four of {total} heroes to explore the campaign and enter the arena. Free with optional purchases. Available in {languages} languages.|RPG de colección por turnos publicado por IXELIA para Android. Elige a cuatro de los {total} héroes para la campaña y la arena. Gratis con compras opcionales. Disponible en {languages} idiomas.|Ein rundenbasiertes Sammel-RPG von IXELIA für Android. Wähle vier von {total} Helden für die Kampagne und die Arena. Kostenlos mit optionalen Käufen. Verfügbar in {languages} Sprachen.|GDR a turni di IXELIA per Android. Scegli quattro eroi su {total} per la campagna e l’arena. Gratis con acquisti facoltativi. Disponibile in {languages} lingue.|RPG berbasis giliran dari IXELIA untuk Android. Pilih empat dari {total} pahlawan untuk kampanye dan arena. Gratis dengan pembelian opsional. Tersedia dalam {languages} bahasa.|IXELIA tarafından Android için yayımlanan sıra tabanlı bir RPG. Sefer ve arena için {total} kahraman arasından dördünü seç. Oyun ücretsizdir ve isteğe bağlı satın alımlar içerir. {languages} dilde oynanabilir.|Turowe RPG wydane przez IXELIA na Androida. Wybierz czworo spośród {total} bohaterów do kampanii i walk na arenie. Gra bezpłatna z opcjonalnymi zakupami. Dostępna w {languages} językach.").format_map(COUNTS)+'</p>'
            files={'/img/logo-titre.png':'Logo (PNG)','/img/keyart.jpg':p('Illustration|Key art|Ilustración|Titelbild|Illustrazione|Ilustrasi utama|Ana görsel|Grafika główna')+' (JPG)','/img/icone.jpg':p('Icône|App icon|Icono|App-Symbol|Icona dell’app|Ikon aplikasi|Uygulama simgesi|Ikona aplikacji')+' (JPG)'}
            body+=f'<p><a href="{self.video}">▶ {self.trailer} · YouTube</a></p><div class="downloads">'
            body+=''.join(f'<a download href="{path}">{label} ↓</a>' for path,label in files.items())+'</div>'
            body+='<h2>'+p('Captures Android|Android screenshots|Capturas de Android|Android-Screenshots|Schermate Android|Tangkapan layar Android|Android ekran görüntüleri|Zrzuty ekranu z Androida')+'</h2><div class="tiles">'
            for b in self.base(key).select('[data-voir]'):
                body+=f'<a download href="/img/cap/{self.lang}/{b["data-voir"]}.jpg">{b.img}<span>{e(b.span.text)} ↓</span></a>'
            return body+'</div></article>'
        heading=True
        for line in GUIDES[key]:
            if len(line)>1:
                tag='h2' if heading else 'p'
                body+=f'<{tag}>{e(line[self.n])}</{tag}>'
                heading=not heading
            elif line[0]=='@calendar':
                body+=self.calendar()
            elif line[0]=='@exclusive':
                story = [FINAL] if FINAL else []
                guild = [i for i in KNIGHTS if i in EXCLUSIVE]
                other = [i for i in EXCLUSIVE if i not in story + guild]
                for label, group in [
                    (p('Fin du Fil rouge|Complete the Main Thread|Completa el Hilo conductor|Hauptquest abschließen|Completa la storia principale|Selesaikan kisah utama|Ana hikâyeyi tamamla|Ukończ główny wątek'), story),
                    (p('Marché de guilde|Guild Market|Mercado del gremio|Gildenmarkt|Mercato di gilda|Pasar guild|Lonca pazarı|Targ gildii'), guild),
                    (p('Autres héros exclusifs|Other exclusive heroes|Otros héroes exclusivos|Weitere exklusive Helden|Altri eroi esclusivi|Pahlawan eksklusif lain|Diğer özel kahramanlar|Inni unikatowi bohaterowie'), other),
                ]:
                    if group:
                        body+=f'<h3>{e(label)}</h3>'+self.hero_links(group)
            elif line[0]=='@rates':
                body+='<table><thead><tr><th>'+p('Sceau|Seal|Sello|Siegel|Sigillo|Segel|Mühür|Pieczęć')+'</th><th>3★</th><th>4★</th><th>5★</th></tr></thead><tbody>'
                for seal, rates in [('Sceau de jade',[100,0,0]),("Sceau d'azur",[90,9,1]),('Sceau écarlate',[0,96,4])]:
                    body+='<tr><th scope="row">'+e(self.tr(seal))+'</th>'+''.join(f'<td>{x}%</td>' for x in rates)+'</tr>'
                body+='</tbody></table>'
            elif line[0]=='@welcome':
                jade,azure,gem,book,purple,gold=p('Jade|Jade|Jade|Jade|Giada|Giok|Yeşim|Jadeit'),p('Azur|Azure|Azur|Azur|Azzurro|Biru|Mavi|Lazur'),p('Gemmes|Gems|Gemas|Edelsteine|Gemme|Permata|Mücevher|Klejnoty'),p('Livre bleu|Blue book|Libro azul|Blaues Buch|Libro blu|Buku biru|Mavi kitap|Niebieska księga'),p('Livre violet|Purple book|Libro morado|Violettes Buch|Libro viola|Buku ungu|Mor kitap|Fioletowa księga'),p('Or|Gold|Oro|Gold|Oro|Emas|Altın|Złoto')
                items=[f'{jade} × 3',f'{gem} × 100',f'{azure} × 1 · {book}',f'{gold} × 10 000 · {jade} × 2',f'{azure} × 2',f'{gem} × 150 · {purple}',f'Séléné 4★ · {azure} × 2']
                body+='<ol class="days">'+''.join(f'<li>{item}</li>' for item in items)+'</ol>'
            else:
                body+=self.hero_links({'@fire':['pyra','ignis','ondine','sylve'],'@survive':['marea','sylve','ignis','selene'],'@selene':['selene','lyra'],'@starters':['brann','ondine','sylve','lyra']}[line[0]])
        assert heading
        related={'boss':'events','codes':'start','start':'codes','team':'builds','builds':'team','events':'boss','seals':'heroes'}[key]
        return body+f'<p><a href="{self.url(related)}">{e(self.title(related))} →</a></p></article>'

    def codex(self):
        p,t=self.pick,self.tr
        stats={'hp':'PV','atk':'ATQ','def':'DEF','spd':'VIT'}
        def bonus(k,v):
            name=stats.get(k.removesuffix('_pct'),'Taux CRIT')
            return f'{e(t(name))} +{v}'+('' if k=='spd' else '%')
        labels={'element':p('Élément|Element|Elemento|Element|Elemento|Elemen|Element|Żywioł'),'role':p('Rôle|Role|Rol|Rolle|Ruolo|Peran|Rol|Rola'),
                'faction':p('Faction|Faction|Facción|Fraktion|Fazione|Faksi|Grup|Frakcja'),'stars':p('Rareté|Rarity|Rareza|Seltenheit|Rarità|Kelangkaan|Nadirlik|Rzadkość')}
        values={k:set() for k in labels}
        cards=[]
        for i in sorted(HEROES,key=lambda x:fold(self.names[x])):
            h=HEROES[i]
            name=e(self.names[i])
            props={'element':t(h['element']),'role':t(h['role']),'faction':t(FACTION[i]),'stars':str(h['stars'])+'★'}
            for k,v in props.items():
                values[k].add(v)
            attrs=' '.join(f'data-{k}="{e(v)}"' for k,v in props.items())
            attrs+=' '+ ' '.join(f'data-{k}="{h[k]}"' for k in stats)
            aura=bonus(*next(iter(h['aura'].items())))
            details='<dl>'+''.join(f'<div><dt>{t(s)}</dt><dd>{h[k]}</dd></div>' for k,s in stats.items())+'</dl>'
            details+='<p>'+p('Aura du chef|Leader aura|Aura de líder|Anführeraura|Aura del capo|Aura pemimpin|Lider aurası|Aura lidera')+f' · <b>{aura}</b></p>'
            for sid in h['skills']:
                skill=SKILLS[sid]
                details+=f'<p><b>{e(t(skill["name"]))}</b> {e(t(skill["desc"]))}</p>'
            for b in BONDS:
                if i not in b['heroes']:
                    continue
                partners=', '.join(f'<a href="#{j}">{e(self.names[j])}</a>' for j in b['heroes'] if j!=i)
                effect=bonus(b['stat'],len(b['heroes'])*5) if b['stat'] else p('Serment de guilde|Guild oath|Juramento de gremio|Gildenschwur|Giuramento di gilda|Sumpah guild|Lonca yemini|Przysięga gildii')
                details+=f'<p><b>{e(t(b["name"]))} · {effect}</b><br>{partners}</p>'
            if i in EXCLUSIVE:
                details+=f'<p><a href="{self.url("seals")}">'+p('Héros exclusif|Exclusive hero|Héroe exclusivo|Exklusiver Held|Eroe esclusivo|Pahlawan eksklusif|Özel kahraman|Unikatowy bohater')+' →</a></p>'
            cards.append(f'''<details id="{i}" data-summonable="{int(i not in EXCLUSIVE)}" {attrs}><summary>
<img src="/img/portraits/{i}.webp" alt="" width="76" height="76" loading="lazy">
<span><strong>{name} <small>{props["stars"]}</small></strong>{e(props["element"])} · {e(props["role"])}<br>{e(props["faction"])}</span>
</summary><div class="sheet">{details}<a href="#{i}"># {name}</a></div></details>''')
        search=p('Nom ou compétence|Name or skill|Nombre o habilidad|Name oder Fähigkeit|Nome o abilità|Nama atau keahlian|Ad veya beceri|Imię lub umiejętność')
        form=f'<form hidden id="filters"><label>{search}<input type="search" placeholder="Brann" name="query"></label>'
        for k,label in labels.items():
            form+=f'<label>{label}<select name="{k}"><option value="">—</option>'+''.join(f'<option>{e(v)}</option>' for v in sorted(values[k]))+'</select></label>'
        form+='<label>'+p('Tri|Sort|Orden|Sortierung|Ordina|Urutkan|Sırala|Sortuj')+'<select name="sort"><option value="">A–Z</option>'+''.join(f'<option value="{k}">{t(s)} ↓</option>' for k,s in stats.items())+'</select></label>'
        group_label = p('Disponibilité|Availability|Disponibilidad|Verfügbarkeit|Disponibilità|Ketersediaan|Edinme|Dostępność')
        all_label = p('Tous|All|Todos|Alle|Tutti|Semua|Tümü|Wszystkie')
        portal = p('Invocables|Summonable|Invocables|Beschwörbar|Evocabili|Bisa dipanggil|Çağrılabilir|Do przywołania')
        unique = p('Exclusifs|Exclusive|Exclusivos|Exklusiv|Esclusivi|Eksklusif|Özel|Unikatowi')
        form+=f'''<fieldset class="pool"><legend class="cache">{group_label}</legend>
<label><input type="radio" name="summonable" value="" checked>{all_label} <b>{COUNTS['total']}</b></label>
<label><input type="radio" name="summonable" value="1">{portal} <b>{COUNTS['summonable']}</b></label>
<label><input type="radio" name="summonable" value="0">{unique} <b>{COUNTS['exclusive']}</b></label>
</fieldset>'''
        form+='<button type="reset">'+p('Effacer|Reset|Borrar|Zurücksetzen|Ripristina|Atur ulang|Sıfırla|Resetuj')+f'</button><output aria-live="polite">{len(HEROES)} / {len(HEROES)}</output></form>'
        info=p('Les statistiques de base sont indiquées sans équipement. Le tri par statistique ne tient pas compte des compétences ni des liens.|Base stats exclude equipment. Sorting by a stat ignores skills and bonds.|Las estadísticas base no incluyen equipo. El orden por estadística no tiene en cuenta habilidades ni vínculos.|Die Grundwerte gelten ohne Ausrüstung. Die Sortierung berücksichtigt weder Fähigkeiten noch Verbindungen.|Le statistiche di base escludono l’equipaggiamento. L’ordinamento non tiene conto di abilità e legami.|Statistik dasar tidak termasuk perlengkapan. Pengurutan mengabaikan keahlian dan ikatan.|Temel istatistiklere ekipman dâhil değildir. Sıralamada beceriler ve bağlar dikkate alınmaz.|Podstawowe statystyki nie obejmują sprzętu. Sortowanie pomija umiejętności i więzi.')
        return f'<p class="basis">{info}</p>'+form+'<div id="roster">'+'\n'.join(cards)+'</div>'


urls=[]
for lang in LANG:
    edition=Edition(lang)
    for page in PAGES:
        path=route(page,lang)
        save(path[1:]+'index.html',edition.render(page))
        urls.append(BASE+path)
urls.extend(f'{BASE}/{slug}/' for slug in LEGAL)
assert len(urls)==len(set(urls))
save('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
     ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>')
save('robots.txt',f'User-agent: *\nAllow: /\nDisallow: /_tools/\n\nSitemap: {BASE}/sitemap.xml')
print(len(urls),'URLs')
