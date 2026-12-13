# Lessico · Dizionario latino ↔ italiano

Lessico aiuta a tradurre un testo latino partendo dalla parola che si incontra nella frase. Digitando **tuli** si arriva a *fero*, si riconosce il perfetto e si possono confrontare *portare*, *sopportare* e *riferire*. Partendo da **nessuno** si può risalire a *nemo* oppure aprire la scheda italiana per approfondire significati ed etimologia.

**[Apri Lessico online](https://sl.t4k.it/)** · [Scarica per Mac Apple Silicon](https://github.com/t4k-tools/lessico-mac-app/raw/refs/heads/main/download/Lessico-macOS-arm64.zip) · [Scarica HTML offline](https://github.com/t4k-tools/lessico-mac-app/raw/refs/heads/main/download/Lessico-offline.zip) · [Progetto iPhone](#iphone) · [Web app](#web-app) · [Fonti](#provenienza-e-modifiche)

## Come iniziare

- **Mac Apple Silicon con macOS 14 o successivo** — Estrai lo ZIP da 12,8 MB e apri `Lessico.app`. La compilazione ha una firma locale ad hoc e non è notarizzata. Se macOS blocca la copia scaricata, puoi [compilarla dai sorgenti](#compilare-su-mac).
- **Browser** — Estrai lo ZIP da 5 MB e apri `Dizionario.html` con JavaScript attivo. Conserva la cartella `fonti` accanto al file per i crediti e le licenze. La consultazione funziona anche senza server.
- **iPhone** — Apri [sl.t4k.it](https://sl.t4k.it/) in Safari e [aggiungi Lessico alla schermata Home](#uso-su-iphone). Il progetto nativo SwiftUI è disponibile per il collaudo con Xcode.

Il dizionario si consulta senza account. Le ricerche vengono eseguite sul dispositivo. Preferiti e impostazioni restano separati tra app nativa e browser. Per controllare gli archivi nel repository, esegui `(cd download && shasum -a 256 -c SHA256SUMS)` e verifica i [valori SHA-256](download/SHA256SUMS).

## Contenuto del dizionario

| Dati al 13 dicembre 2026 | Quantità | Come interpretarli |
|---|---:|---|
| Grafie latine distinte | 10.025 | Una grafia può avere più significati e più schede. |
| Schede latine | 10.102 | Gli omografi hanno identificativi separati. |
| Forme e varianti indicizzate | 308.376 | Sono chiavi di ricerca aggiuntive, talvolta condivise tra voci. |
| Schede con tabelle | 9.234 | Comprendono tutti i 4.089 sostantivi, anche con flessioni parziali. |
| Note grammaticali | 10.574 | Per 545 voci ci sono spiegazioni mirate. Le altre usano modelli comuni. |
| Frasi didattiche tradotte e commentate | 944 | Coprono 1.456 schede, comprese tutte quelle delle prime mille grafie per frequenza. |
| Schede italiane | 7.675 | Includono note sull’origine e, quando disponibili, esempi d’uso. |

Il vocabolario può crescere oltre le 10.000 grafie. La soglia serve a individuare eventuali perdite di dati. **8.646 schede hanno un passo latino senza traduzione integrale.** Il glossario aiuta ad analizzarlo, ma la scelta del significato dipende dalla frase.

## Consultare una scheda

![Scheda di fero nella versione nativa di Lessico](Anteprima-fero.png)

Prova [*puellae*](Anteprima-puellae.png) per confrontare dativo e genitivo, [*tuli*](Anteprima-fero.png) per risalire al perfetto di *fero* e *in* per distinguere stato in luogo e direzione. La scheda mostra prima i significati e gli esempi. Per aprire o chiudere una sezione basta toccare la freccia, il titolo o lo spazio a destra sulla stessa riga. Puoi tenere aperte più sezioni per confrontarle. Nei passi latini, «Parola per parola» propone fino a due voci per ciascuna delle altre parole riconosciute. Nella versione nativa puoi aprirle. La funzione usa solo l’indice locale e può proporre omografi, saltare parole o suggerire un senso estraneo alla frase.

Aprendo una voce si possono vedere le tabelle disponibili e salvare il lemma. Il segnalibro distingue gli omografi. L’orologio mostra le ultime 60 voci aperte, con comando di cancellazione. Preferiti e cronologia sono locali al dispositivo. Le anteprime native di *fero* e *puellae* sono rendering SwiftUI statici prodotti su macOS con i dati caricati e senza i contenitori di scorrimento.

## Riconoscere una forma verbale

Cerca *sedentem* per risalire a *sedeo*, *attulisset* per trovare *adfero* o *proficiscere* per leggere l’imperativo di un deponente. Con *legendum* la scheda di *lego* mostra sia il gerundio sia il gerundivo. Le 308.376 chiavi latine supplementari comprendono forme e varianti, anche condivise fra più voci.

[Prove di ricerca e risultati sul campione latino](analisi/forme/README.md)

## Dalla parola latina al dizionario italiano

Cerca **nemo** e tocca **nessuno**. Nell’app apri prima la scheda latina. Sul web puoi toccare la traduzione già nell’elenco. La scheda italiana mostra l’origine della parola, le accezioni e gli esempi disponibili. **Chiudi** riporta alla stessa ricerca. In *fero* puoi scegliere separatamente *portare*, *sopportare* e *riferire*. L’espressione *voler bene* ha una scheda unica.

[Anteprima di nessuno](Anteprima-nessuno.png) · [Tema scuro](Anteprima-nessuno-scura.png) · [Fonti e condizioni del dizionario italiano](fonti/wikizionario/README.md)

Digita *acero* o *bicchiere* in modalità italiana o bilingue e apri il titolo sotto **Vocabolario italiano**. Le eventuali voci latine compaiono separatamente. La grafia esatta ha la precedenza fra le traduzioni italiane. Prova *se*, *sé*, *si*, *sì* e poi *citta* senza accento. Da *sum* e *possum* si leggono per primi gli usi verbali di *essere* e *potere*.

L’archivio contiene 7.675 schede italiane offline. Su 10.458 traduzioni distinte, 7.404 aprono una scheda diretta e 3.054 mostrano le singole parole riconosciute. Tutte le schede hanno una nota sull’origine, che può descrivere la formazione della parola, approfondire la base di una forma flessa o indicare un’etimologia incerta. Le schede ricavate automaticamente possono presentare accezioni estranee al contesto latino. Gli approfondimenti esterni richiedono una connessione.

Prova *praesto → fornire*, *nec → e non* e *tribunatus → tribunato*. In *consulo* confronta «Patrem consulo» e «familiae consulo» per vedere come il caso cambia la traduzione. [Correzioni delle 569 lacune ed esempi dei primi mille lemmi](analisi/primi-mille/README.md).

## Correzioni del 13 dicembre 2026

[Esito delle verifiche](analisi/ESITO.md) · [Analisi precedente](analisi/README.md)

La ricerca evidenzia anche le forme coincidenti con il lemma. Cerca *puella*, *bellum*, *victis*, *inquit*, *mecum*, *amabat* e *laudatur*. La quantità vocalica aiuta a ordinare alcune coppie, ad esempio *mālum* e *mălum*. In Italiano → LA prova «sono», «è», «ho» e «quante volte». Il dizionario accetta la punteggiatura esterna quando incolli una parola. L’etichetta «Inizia con» indica una corrispondenza per prefisso.

La nuova app legge il database rigenerato. Ricompila l’app dopo avere aggiornato i dati. I preferiti web precedenti restano leggibili e le modifiche successive usano una chiave per voce. Su Mac le finestre condividono la libreria. L’assenza del file dei passi lascia disponibile il resto della scheda.

## Grammatica

Apri una voce e tocca **Grammatica** sotto «Come tradurre». La sezione è inizialmente chiusa. Le [anteprime native](Anteprima-puellae-scura.png) la mostrano aperta. Regole, forme ed esempi si leggono offline. Solo i collegamenti alle fonti richiedono Internet.

- Cerca *puellae* per confrontare quattro frasi e distinguere genitivo e dativo singolare da nominativo e vocativo plurale.
- Cerca *tuli* per riconoscere il tema del perfetto di *fero* oppure *utor* per vedere perché si scrive *novo libro*.
- Confronta le due voci di *cum*. Per *ut*, prova a distinguere lo scopo dall’effetto di un’azione.

Le 10.102 voci contengono 10.574 note. Per 545 voci ci sono spiegazioni mirate a uno o più lemmi. Le altre note usano le forme delle tabelle o illustrano una regola comune alla categoria. In questo caso la frase può usare un’altra parola come modello. Le note richiedono ancora una revisione filologica. Le frasi di questa sezione sono conteggiate separatamente dagli esempi di «Come tradurre».

## Modalità chiara e scura

Tocca la lampadina per alternare i due temi. Nel browser è a destra della ricerca. Nell’app è in alto, anche accanto al segnalibro nella scheda della voce. Al primo avvio Lessico segue il dispositivo. La scelta manuale viene salvata separatamente nell’app e nel browser, se il browser consente il salvataggio locale.

Per tornare alla modalità automatica, scegli **Informazioni → Aspetto → Sistema** nell’app oppure **Segui il tema del dispositivo** in fondo alla pagina HTML. Nell’app puoi anche tenere premuta la lampadina o fare clic con il tasto destro e scegliere **Segui il sistema**.

[Scheda nativa chiara](Anteprima-puellae.png) · [Scheda nativa scura](Anteprima-puellae-scura.png)

## Grafica e verifiche
La formattazione segue la tipografia di [Vector 2022](https://raw.githubusercontent.com/wikimedia/mediawiki-skins-Vector/master/resources/skins.vector.styles/typography.less) e le [famiglie di caratteri di Wikimedia](https://doc.wikimedia.org/codex/latest/design-tokens/font.html). I titoli usano il primo carattere disponibile tra Linux Libertine, Georgia, Times e Source Serif 4. Il testo HTML usa il sans-serif predefinito del browser, le schede SwiftUI Helvetica con dimensioni adattive. I caratteri sono locali. I controlli dell’app restano nativi. Le tabelle lunghe scorrono orizzontalmente.

[Anteprima HTML chiara](Anteprima-web.png) · [Anteprima HTML scura](Anteprima-web-scura.png)

La ricerca in entrambe le lingue conserva l’analisi latina anche quando la parola coincide con una traduzione italiana, come *amare*. Nell’HTML il ritorno dai preferiti ripristina la ricerca, la direzione, le voci caricate, le schede aperte e la posizione di lettura. «Mostra altre voci» conserva le schede già aperte. Tra le glosse corrette figurano *tener*, *vivus*, *expers*, *fungor* e *insuper*.

## Compilare su Mac

Servono Python 3.9 o successivo e gli strumenti di sviluppo di Apple con Swift. Da Terminale, partendo dalla cartella in cui vuoi salvare i sorgenti, esegui questi comandi.

```sh
git clone https://github.com/t4k-tools/lessico-mac-app.git
cd lessico-mac-app
bash "Prepara Lessico.command"
open Lessico.app
```

Il comando usa `/usr/bin/python3`, rigenera gli indici e la pagina HTML, verifica i dati, compila l’app per l’architettura del Mac e controlla la firma locale. L’app usa SwiftUI e legge SQLite in sola lettura. Per ricreare gli ZIP e le impronte su un Mac Apple Silicon, esegui `bash strumenti/archivi.sh` dopo la compilazione.

## iPhone

Da una nuova copia del repository genera prima il database che Xcode inserirà nell’app. Per avviare il simulatore dalla radice del progetto usa questi comandi.

```sh
python3 -B strumenti/genera.py
bash "Avvia simulatore.command"
```

Apri [Lessico.xcodeproj](Lessico.xcodeproj) con Xcode completo, scegli lo schema Lessico e un simulatore iPhone con iOS 17 o successivo, quindi premi ⌘R. Per compilare da Terminale puoi eseguire `bash strumenti/verifica-ios.sh`. L’identificativo locale `local.gm.Lessico` è provvisorio. La firma per dispositivo fisico e la distribuzione restano da configurare.

## Web app

La web app è disponibile su **[sl.t4k.it](https://sl.t4k.it/)**. Il 13 dicembre 2026 la verifica HTTPS della versione `e3578b1fc3b5daaaa9d9` è riuscita. Tutti i 13 file controllati, inclusi il dizionario, il service worker e l’archivio dei sorgenti, corrispondevano alla copia locale. Il funzionamento offline su un iPhone reale resta da collaudare.

### Uso su iPhone

1. Apri il sito in Safari e seleziona **Condividi → Aggiungi alla schermata Home**. Se appare **Apri come app web**, attivalo. Vedi la [guida Apple](https://support.apple.com/it-it/guide/iphone/iphea86e5236/ios).
2. Avvia Lessico dalla nuova icona con la connessione attiva. Attendi **Disponibile offline su questo dispositivo** prima di disconnetterti.
3. Attiva la modalità aereo, chiudi e riapri Lessico. Cerca *tuli*, poi passa da *nemo* a *nessuno*. Riattiva la rete per i collegamenti esterni e per scaricare gli aggiornamenti.

Quando compare **Nuova versione pronta**, scegli **Ricarica**. Se il dispositivo elimina la copia locale per liberare spazio, riapri il sito online. La cancellazione dei dati del browser può eliminare anche i preferiti.

### Prova locale

Usa Python 3.9 o successivo e Node.js. Scegli una cartella di destinazione nuova a ogni generazione. Se `web/dist` esiste già, scegli un altro percorso anche per i due comandi successivi.

```sh
python3 -B strumenti/genera.py
python3 -B web/prepara.py web/dist
node web/verifica.cjs web/dist
python3 -m http.server 8080 --bind 127.0.0.1 --directory web/dist
```

Apri [la copia locale](http://127.0.0.1:8080/) sullo stesso computer. Interrompi il server con Ctrl+C. La pagina HTML autonoma e la web app usano gli stessi dati. [prepara.py](web/prepara.py) separa il codice e il dizionario dalla pagina, genera le copie gzip e crea `sorgenti.zip` con dati, licenze e istruzioni di ricostruzione.

Il [service worker](web/sw.js) salva 11 risorse per versione. Verifica l’integrità della pagina e del file principale. Se un download si interrompe durante l’installazione, rimane disponibile la versione precedente. Il [test Node](web/verifica.cjs) simula installazione, interruzione, attivazione e cache incompleta. Per il funzionamento nel browser vedi la [guida ai service worker](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API/Using_Service_Workers).

### Pubblicazione su sl.t4k.it

La pubblicazione è manuale e indipendente da GitHub. Richiede un server Linux con accesso SSH già verificato, permessi di scrittura in `/opt`, Docker Compose con supporto per `--wait`, `flock`, `sha256sum` e la rete Docker esterna `web`. Prima del trasferimento controlla che il DNS punti al server e che Traefik gestisca HTTPS su `websecure` con il resolver `letsencrypt`. Il controllo automatico cerca questi nomi nelle etichette di container attivi. Il reindirizzamento da HTTP a HTTPS dipende dalla configurazione del proxy.

Dopo aver rigenerato i dati, sostituisci i due segnaposto con l’alias configurato sul tuo Mac e il nome breve restituito da `hostname -s` sul server.

```sh
bash web/pubblica.sh ALIAS_SSH NOME_HOST_ATTESO
```

[pubblica.sh](web/pubblica.sh) verifica la destinazione, prepara i file e li trasferisce via SSH. [attiva.sh](web/attiva.sh) controlla le impronte, valida Nginx e avvia il progetto Docker `lessico-sl` senza esporre nuove porte pubbliche. Il [file Compose](web/compose.yaml) definisce le [regole di Traefik](https://doc.traefik.io/traefik/reference/routing-configuration/other-providers/docker/). Nginx serve i file statici e le [copie gzip](https://nginx.org/en/docs/http/ngx_http_gzip_static_module.html). Il comando verifica infine il certificato e confronta le principali risorse HTTPS con quelle locali.

Le versioni restano in `/opt/sl.t4k.it/releases/`. Se l’avvio fallisce, lo script tenta di riavviare la versione precedente, quando presente. Un errore nel controllo HTTPS finale richiede una verifica separata di DNS, Traefik e certificato. Per ripristinare manualmente una versione già verificata, esegui sul server i seguenti comandi dopo aver sostituito `VERSIONE` con il nome della cartella scelta.

```sh
cd /opt/sl.t4k.it/releases/VERSIONE &&
sha256sum --quiet -c SHA256SUMS &&
docker compose -p lessico-sl up -d --wait &&
ln -sfnT "$PWD" /opt/sl.t4k.it/current
```

## Stato del 13 dicembre 2026

Il lessico cresce in base alle esigenze di traduzione, senza un tetto numerico. I 10.000 lemmi raggiunti in precedenza restano la soglia di controllo contro perdite di dati. L’ultimo ampliamento aggiunge 25 grafie e una seconda scheda per *acer*, con una frase tradotta per ciascuna delle 26 voci. Sono disponibili 16 nuove schede italiane. Prova *intra* per distinguere la preposizione dall’imperativo di *intro*, oppure cerca *ăcer* (acero) e *ācer* (acuto). Gli identificativi precedenti restano invariati per mantenere i riferimenti dei preferiti e della cronologia. Prova *bibliothecae* per trovare *bibliotheca* oppure *alleanza* per trovare *foedus*.

Il [rapporto di ricerca](RICERCA.md) descrive fonti, licenze e limiti. L’archivio contiene 10.025 lemmi distinti, 10.102 voci, 4.653 glosse locali e 9.234 schede con tabelle. Tutte le voci hanno una guida, talvolta comune alla categoria, e almeno un esempio. Le 944 frasi didattiche tradotte e commentate coprono 1.456 voci, comprese tutte le 1.038 schede delle prime 1.000 grafie distinte per frequenza. I passi latini coprono 9.612 voci. Le due serie si sovrappongono per 966 voci. Restano 8.646 schede con un passo latino senza traduzione integrale. Per tutte queste schede il test Swift verifica che il glossario proponga almeno un’altra parola del passo. I 4.089 sostantivi hanno almeno una tabella, anche parziale. Un trattino indica una forma non proposta. La direzione italiana cerca anche nei titoli, oltre che nelle glosse e in un gruppo di forme verbali frequenti. Traduzioni, modelli flessivi e classificazioni richiedono revisione. Le tabelle mostrano forme selezionate, con possibili sovragenerazioni e omissioni.

[Correzioni e verifiche dopo l’integrazione del dizionario italiano](analisi/integrazione/ESITO.md)

Compilazione macOS effettuata con Swift 6.4.2, verifica della firma locale e test sul database incluso. Il test Swift legge tutte le schede e controlla che ogni forma delle tabelle sia indicizzata. Verifica inoltre 46 ricerche di base più prove mirate, ambiguità, preferiti, cronologia e serializzazione. Questi controlli non certificano la correttezza linguistica. Per il progetto iOS sono stati controllati sintassi del file di progetto e riferimenti alle risorse. Xcode e SDK del simulatore assenti durante la verifica. Restano da provare navigazione e accessibilità nell’app in esecuzione e prestazioni su iPhone.

## Riproduzione

Dalla cartella del progetto, con Python 3.9 o successivo, Node e gli strumenti da riga di comando di Apple, eseguire

```sh
python3 strumenti/genera.py
python3 -B strumenti/verifica.py
node strumenti/verifica.cjs
node analisi/prova-web.cjs
python3 -B strumenti/audit.py
bash strumenti/compila-mac.sh
swiftc -parse-as-library App/Lessico.swift strumenti/TestLessico.swift -o /private/tmp/test-lessico
/private/tmp/test-lessico Lessico.app/Contents/Resources/dizionario.sqlite
```

La generazione ricrea `dati/lemmi.csv`, `dati/dizionario.sqlite` e `Dizionario.html`. I tre file vengono prodotti localmente e sono esclusi da Git.

### Aggiungere o correggere un lemma

Per correggere una traduzione, modificare [glosse.txt](dati/glosse.txt) usando l’identificativo originale, uno spazio e i significati separati da virgola. Per esempio `liber2 libro`. La selezione di partenza è fissata in [indice-base.txt](dati/indice-base.txt), con integrazioni nel generatore e in [letture.py](strumenti/letture.py).

Per aggiungere altre voci usa [estensione.txt](dati/estensione.txt). Ogni riga contiene un identificativo Collatinus e, dopo uno spazio, una glossa facoltativa. Una riga con il solo identificativo usa la glossa di lemmes.it. Per una nuova scheda omografa anteponi + all’identificativo, come in `+acer2 acero`. Il segno resta nel file di selezione e l’identificativo della scheda è `acer2`. La generazione rifiuta i duplicati e le omografie non dichiarate. Aggiungi un esempio tradotto in [frasi.txt](dati/frasi.txt) o un passo documentato. Verifica anche le note grammaticali e i collegamenti alle voci italiane. Le correzioni in `editorial` prevalgono su glosse.txt. Per le voci già presenti in [revisioni.txt](dati/revisioni.txt) prevale questo ultimo file.

Le regole sono in [flessione.py](strumenti/flessione.py), [morfologia.py](strumenti/morfologia.py), [forme.py](strumenti/forme.py) e [didattica.py](strumenti/didattica.py). Le frasi di Lessico in [esempi.txt](dati/esempi.txt), [frasi.txt](dati/frasi.txt) e [mille.txt](dati/mille.txt) usano il formato `id=forma id2=forma2|titolo facoltativo|latino|italiano|spiegazione`. I file delle icone sono inclusi e si possono rigenerare con `swift strumenti/Icona.swift`.

### Controlli automatici

I controlli verificano integrità, conteggio, concordanza tra le tre uscite, ricerca diretta e inversa, normalizzazione, omografi e preferiti. La verifica JavaScript usa un DOM minimale simulato. La verifica grafica separata usa WebKit su macOS. Chromium non si è avviato in questo ambiente. Aspetto, accessibilità e prestazioni su iPhone restano da collaudare.

Il test grafico carica il file offline nel componente WebView di macOS, usa la lampadina per alternare i temi a scheda aperta e verifica sette ricerche a 320, 390, 768 e 1.280 pixel. Controlla la larghezza della pagina, la presenza delle tabelle, le celle spezzate, la paginazione e la cancellazione della ricerca. Il test verifica anche che le intestazioni espandibili siano alte almeno 48 pixel e rispondano a sinistra, al centro e a destra. Il parametro finale è un prefisso facoltativo per le immagini di anteprima.

```sh
clang -Wno-deprecated-declarations -fobjc-arc -framework AppKit -framework WebKit strumenti/VerificaLayout.m -o /private/tmp/lessico-layout
/private/tmp/lessico-layout /private/tmp/lessico-web
```

Le note di sintassi in [costrutti.txt](dati/costrutti.txt) hanno quattro campi separati dalla barra verticale. Riportano gli identificativi, il paragrafo della grammatica, il titolo e la spiegazione. Le integrazioni italiane sono documentate nelle [fonti](fonti/wikizionario/README.md).

Per aggiungere una nota a [grammatica.txt](dati/grammatica.txt), usa una riga nel formato `id separati da spazi|riferimento|titolo|regola|latino|italiano`. Il riferimento corrisponde a un paragrafo di Allen e Greenough, a `BO` per Bologna o a `LS` per la voce *insuper*. I due campi della frase possono essere entrambi vuoti. [grammatica.py](strumenti/grammatica.py) associa gli identificativi alle schede, genera le spiegazioni morfologiche e risolve i riferimenti. La colonna `grammatica` del CSV contiene i titoli. I testi completi sono in SQLite e nella pagina HTML.

## Struttura dei dati

- `voci` conserva identificativo Collatinus, lemma, categoria stimata dal modello, glossa italiana, frequenza, indicatore di glossa locale, chiave normalizzata, prima accezione italiana normalizzata e grafia con quantità quando disponibile. La normalizzazione può unire grafie distinte. I numeri finali nelle chiavi originali identificano omografi.
- `indice` associa lingua, chiave, tipo, identificativo e testo. In latino il tipo 0 indica il lemma e 1 una forma o variante. In italiano il tipo 0 indica un segmento di traduzione, anche senza articolo iniziale. Il tipo 2 conserva forme verbali italiane riconosciute soltanto per corrispondenza esatta. Le voci ottenute dalla stessa grafia devono poter coesistere.
- `schede` contiene un JSON per voce con guida, esempi tradotti, eventuale nota, paradigma, tabelle e un elenco `grammar` con titolo, spiegazione, eventuale esempio bilingue, fonte e URL. Il campo facoltativo `additional` raccoglie le letture extra per forma normalizzata. Le tabelle usano righe con etichetta, singolare e plurale.
- `metadati` contiene il totale dei lemmi, provenienza, stato, licenza e una guida ai casi con sei frasi aggiuntive. Esempio di interrogazione dopo la normalizzazione di *amāvī* in *amaui*.

```sql
SELECT v.lemma, v.categoria, v.italiano, i.testo
FROM indice AS i JOIN voci AS v ON v.id = i.voce
WHERE i.lingua = 'la' AND i.chiave = 'amaui'
ORDER BY i.tipo, v.glossa_locale DESC, v.frequenza DESC;
```

## Provenienza e modifiche

Originali di [Biblissima / Collatinus](https://github.com/biblissima/collatinus), © Yves Ouvrard 2011–2017, acquisiti tramite GitHub. I riferimenti sotto sono identificatori Git dei singoli file, verificati dal generatore.

| File incluso | Origine | SHA-1 del blob |
|---|---|---|
| [lemmes.la](fonti/collatinus/lemmes.la) | [bin/data/lemmes.la](https://github.com/biblissima/collatinus/blob/master/bin/data/lemmes.la) | `1983252c8764f941513b8cf5635d0ccc3d0eb3bd` |
| [lemmes.it](fonti/collatinus/lemmes.it) | [bin/data/lemmes.it](https://github.com/biblissima/collatinus/blob/master/bin/data/lemmes.it) | `2771d226e75e32d7ecc5a577d49a566bd1477fbc` |
| [LICENSE](fonti/collatinus/LICENSE) | [LICENSE](https://github.com/biblissima/collatinus/blob/master/LICENSE) | `9cecc1d4669ee8af2ca727a5d8cde10cd8b2d7cc` |

Le intestazioni dei due file dati consentono GNU GPL versione 2 o successiva. I dati adattati del 13 dicembre 2026 sono forniti sotto [GNU GPL versione 3](fonti/collatinus/LICENSE), senza garanzia. L’adattamento comprende selezione, normalizzazione, pulizia, integrazione di glosse, classificazione, forme sperimentali e indicizzazione. Sono incluse le fonti e le istruzioni per rigenerare il risultato. L’eventuale pubblicazione su App Store richiede una valutazione separata delle condizioni di distribuzione.


### Riscontri e passi latini

I [temi e codici grammaticali](fonti/words/temi.tsv) sono estratti da [WORDS di William Whitaker](https://github.com/mk270/whitakers-words/blob/master/DICTLINE.GEN), blob Git `2f56cb9363d1439693dc925676c28fc4265b8783`. La prima colonna contiene il numero di riga originale. [Licenza](fonti/words/LICENCE.txt) e [estrattore](strumenti/estrai-temi.cjs) sono inclusi.

I [passi](fonti/perseus/passi.tsv) sono selezioni da Charlton T. Lewis e Charles Short, *A Latin Dictionary*, Oxford, 1879, edizione della [Perseus Digital Library](http://www.perseus.tufts.edu/), Tufts University. [XML originale](https://github.com/PerseusDL/lexica/blob/master/CTS_XML_TEI/perseus/pdllex/lat/ls/lat.ls.perseus-eng2.xml), blob Git `622431c21e5d4f9296156f644998c21894ea9fc9`. Gli estratti sono offerti separatamente sotto [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Consultare [crediti e modifiche](fonti/perseus/Crediti.txt) e [intestazione originale](fonti/perseus/intestazione.txt). Le app native leggono il TSV accanto al database. L’HTML incorpora gli estratti in un oggetto separato.

Le colonne del TSV sono identificativo locale, identificativo XML, voce di provenienza, riferimento al passo, testo, parola in evidenza e indicatore di corrispondenza diretta. Per le aggiunte sono state confrontate le forme indicizzate con le singole parole dei passi. Si è data priorità alle citazioni sotto la stessa voce, richiedendo inizialmente una forma univoca per i rinvii indiretti e almeno un’altra parola già riconosciuta. Con le nuove flessioni, 350 rinvii hanno più candidati. Il [registro delle ambiguità](dati/passi-ambigui.tsv) conserva identificativo, riferimento XML, parola e insieme dei candidati. Le schede segnalano le alternative da verificare nel contesto. Una nuova selezione dei passi richiede di ricontrollare anche questo registro. Lo script seguente propone una selezione alternativa, limitata a 14 candidati per lemma. Si possono riesaminare i candidati con `node strumenti/estrai-passi.cjs FILE_XML fonti/collatinus/lemmes.la > /private/tmp/candidati.tsv`. Il comando `python3 -B strumenti/seleziona.py /private/tmp/candidati.tsv` sostituisce la selezione in base all’indice SQLite corrente. Va usato solo per una nuova selezione e può cambiare i passi se l’indice delle forme è cambiato. Per la normale rigenerazione basta il TSV incluso.
