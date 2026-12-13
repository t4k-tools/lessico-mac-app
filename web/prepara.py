"""Confeziona la PWA di Lessico in una cartella nuova. Solo file esplicitamente selezionati."""
from pathlib import Path
import base64
import gzip
import hashlib
import json
import sys
import zipfile

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
ICONS = ['web/icone/lessico-%d.png'%size for size in (180,192,512)]
CREDITS = ['fonti/collatinus/LICENSE','fonti/words/LICENCE.txt','fonti/perseus/Crediti.txt']
SOURCES = CREDITS + ICONS + """
fonti/collatinus/lemmes.it fonti/collatinus/lemmes.la fonti/words/temi.tsv
fonti/perseus/passi.tsv fonti/perseus/intestazione.txt fonti/wikizionario/README.md
fonti/wikizionario/estratto.json fonti/wikizionario/integrazioni.json
dati/costrutti.txt dati/esempi.txt dati/estensione.txt dati/frasi.txt dati/glosse.txt
dati/grammatica.txt dati/indice-base.txt dati/integrazioni-it.txt dati/italiano.json
dati/mille.txt dati/origini.txt dati/passi-ambigui.tsv dati/revisioni.txt
strumenti/genera.py strumenti/forme.py strumenti/letture.py strumenti/italiano.py
strumenti/morfologia.py strumenti/flessione.py strumenti/grammatica.py
strumenti/didattica.py strumenti/modello.html strumenti/verifica.py
web/manifest.webmanifest web/sw.js web/offline.js web/prepara.py
""".split()

HOWTO = """Lessico · Sorgenti e dati della versione web

Dalla radice della cartella estratta, con Python 3.9 o successivo, esegui
python3 -B strumenti/genera.py
python3 -B strumenti/verifica.py
python3 -B web/prepara.py web/dist

Il primo comando ricrea anche Dizionario.html per l’uso locale. Per la web app
servi il contenuto di web/dist alla radice di un sito HTTPS.
Collatinus e dati adattati, GNU GPL v3, vedi fonti/collatinus/LICENSE e le
intestazioni dei lemmari. Selezione, correzioni, forme e indici di Lessico.
Le parti tratte da WORDS conservano la licenza in fonti/words/LICENCE.txt.
I passi latini e gli estratti del Wikizionario sono CC BY-SA 4.0, con attribuzioni
e modifiche in fonti/perseus/Crediti.txt e fonti/wikizionario/README.md.
"""

def digest(data):
    return hashlib.sha256(data).hexdigest()


def sri(data):
    return 'sha256-'+base64.b64encode(hashlib.sha256(data).digest()).decode()


def source_archive(path):
    with zipfile.ZipFile(path,'x') as archive:
        for name in ['LEGGIMI.txt',*SOURCES]:
            data = HOWTO.encode() if name=='LEGGIMI.txt' else (ROOT/name).read_bytes()
            archive.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)


def prepare(out):
    out.mkdir(parents=True,exist_ok=False)
    page=(ROOT/'Dizionario.html').read_text(encoding='utf-8')
    head,script=page.split('<script>\nconst data=')
    code,end=script.split('</script>')
    theme=head.split('<script id="theme-init">')[1].split('</script>')[0]
    head=head.replace('<script id="theme-init">'+theme+'</script>', '<script src="/tema.js"></script>')
    bundle=('const data='+code+'\ndocument.documentElement.dataset.lessico="pronto";\n').encode()
    js='/lessico-'+digest(bundle)[:20]+'.js'
    (out/js[1:]).write_bytes(bundle)
    (out/'tema.js').write_text(theme,encoding='utf-8')
    for name in [*CREDITS,*ICONS,'web/manifest.webmanifest','web/offline.js']:
        target=out/name.removeprefix('web/')
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((ROOT/name).read_bytes())
    source_archive(out/'sorgenti.zip')
    head=head.replace('<title>',"""<link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" sizes="180x180" href="/icone/lessico-180.png">
<link rel="icon" href="/icone/lessico-192.png">
<meta name="apple-mobile-web-app-title" content="Lessico">
<meta name="lessico-version" content="@@VERSION@@">
<title>""",1)
    head=head.replace('</style>',"""#offline-info{display:flex;flex-wrap:wrap;gap:.45rem;align-items:center;margin:.45rem 0;color:var(--dim);font-size:.875rem}
#offline-info button{font-weight:bold;padding:0 .4rem}
html:not([data-lessico]) .sticky,html:not([data-lessico]) #saved{display:none}
</style>""",1)
    head=head.replace('<div id="examples">','''<div id="offline-info"><span id="offline-status" role="status">Caricamento del dizionario…</span>
<button id="refresh-app" type="button" hidden>Ricarica</button></div>
<noscript>Per consultare Lessico attiva JavaScript.</noscript>
<div id="examples">''',1)
    head=head.replace('Anteprima offline · Traduzioni e forme da verificare.</p>',"""Traduzioni e forme in revisione.</p>
<details><summary>Installa Lessico</summary>
<p>Su iPhone apri il sito in Safari, tocca Condividi e scegli «Aggiungi alla schermata Home». Se compare «Apri come app web», attivalo.</p>
<p>Apri Lessico dall’icona con una connessione attiva e attendi «Disponibile offline». I preferiti restano in questo browser o nell’app installata. Se il dispositivo libera spazio, riapri Lessico online per ripristinare il dizionario.</p></details>""",1)
    head=head.replace('Originali e sorgenti nella cartella del progetto.', '<a href="/sorgenti.zip" download>Scarica sorgenti, dati e licenze (ZIP)</a>.')
    head=head.replace('</footer>', '''<p>Testi italiani adattati dai contributori del <a href="https://it.wiktionary.org/">Wikizionario</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Fonti nelle singole voci. I collegamenti esterni e il download ZIP richiedono la connessione.</p></footer>''',1)
    html=head+f'<script src="{js}" integrity="{sri(bundle)}"></script>\n<script src="/offline.js"></script>'+end
    worker=(WEB/'sw.js').read_text(encoding='utf-8')
    version=digest((html+worker+digest((out/'sorgenti.zip').read_bytes())).encode())[:20]
    index=html.replace('@@VERSION@@',version).encode()
    (out/'index.html').write_bytes(index)
    files=['/']+sorted('/'+p.relative_to(out).as_posix() for p in out.rglob('*')
                       if p.is_file() and p.name not in ('index.html','sorgenti.zip'))
    settings=dict(VERSION=version,FILES=files,BUNDLE=js,BUNDLE_SRI=sri(bundle),INDEX_SRI=sri(index))
    (out/'sw.js').write_text('const '+', '.join(k+'='+json.dumps(v) for k,v in settings.items())+';\n'+worker,encoding='utf-8')
    for file in [out/'index.html',out/js[1:]]:
        file.with_name(file.name+'.gz').write_bytes(gzip.compress(file.read_bytes(),compresslevel=7,mtime=0))
    print(version)


if __name__=='__main__':
    prepare(Path(sys.argv[1]) if len(sys.argv)>1 else WEB/'dist')
