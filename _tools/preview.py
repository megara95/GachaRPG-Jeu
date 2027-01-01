"""Create a standalone offline preview in a new directory."""
from pathlib import Path
import re,sys,shutil,os
from urllib.parse import urljoin,urlparse
SITE=Path(__file__).resolve().parent.parent
DEST=Path(sys.argv[1]).resolve()
if SITE==DEST or SITE in DEST.parents or DEST in SITE.parents:
    raise ValueError('Choose a separate output directory')
DEST.mkdir(parents=True,exist_ok=False)
shutil.copytree(SITE/'img',DEST/'img')
for name in ['favicon.png','style.css','guides.css','guides.js','langue.js','audience.js']:
    shutil.copyfile(SITE/name,DEST/name)
script=DEST/'langue.js'
script.write_text(script.read_text(encoding='utf-8').replace('l === "fr" ? "/" : "/" + l + "/"','l === "fr" ? "../index.html" : "../" + l + "/index.html"'),encoding='utf-8')
for file in SITE.rglob('index.html'):
    relative=file.relative_to(SITE)
    dest=DEST/relative
    dest.parent.mkdir(parents=True,exist_ok=True)
    def replace(m):
        u=m[2]
        if u.startswith(('#','https:','mailto:','http:')):
            return m[0]
        path=urlparse(urljoin('/'+relative.as_posix(),u))
        target=DEST/path.path[1:]
        if path.path.endswith('/'):
            target=target/'index.html'
        ref=Path(os.path.relpath(target,dest.parent)).as_posix()
        return m[1]+'="'+ref+('?'+path.query if path.query else '')+('#'+path.fragment if path.fragment else '')+'"'
    html=re.sub(r'(href|src)="([^"]+)"',replace,file.read_text(encoding='utf-8'))
    dest.write_text(html,encoding='utf-8')
print(DEST/'index.html')
