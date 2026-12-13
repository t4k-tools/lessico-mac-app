# Lessico 0.1 · Analisi del software

> **Rapporto storico precedente alle correzioni.** Per lo stato del 13 dicembre consultare [esito e limiti](ESITO.md). Le 6.023 righe del CSV documentano la versione iniziale. I riferimenti di riga e le modalità di verifica sotto riportati si riferiscono a quella versione. Gli script correnti eseguono le prove sul dizionario aggiornato.

Verifica di Codex del 12 dicembre 2026 sul progetto locale. Il dizionario contiene 5.003 lemmi normalizzati, 5.079 voci e 5.214 note grammaticali. La revisione ha riguardato il codice, la generazione dei dati e il comportamento delle ricerche. Il software distribuito e i dati originali sono rimasti invariati.

**Valutazione.** La ricerca locale è veloce e la compilazione Mac riesce. Il rischio principale per uno studente è ricevere una risposta plausibile ma sbagliata, soprattutto davanti a omografi e forme flesse. Prima di ampliare il vocabolario conviene correggere le associazioni e rendere visibili le analisi già disponibili. Un secondo rischio riguarda la perdita di preferiti fra finestre.

[Elenco filtrabile delle verifiche](riscontri.csv) · [Controllo dei dati](../strumenti/audit.py) · [Prova web](prova-web.cjs) · [Prova Swift](ProvaNativa.swift)

## Interventi consigliati in ordine di priorità

| Priorità | Problema | Prova di accettazione |
|---|---|---|
| Alta | Esempi e passi assegnati alla voce sbagliata | Cercando *victis* si arriva a *vinco*. Il passo di Cicerone sui comandanti non illustra *imperatum*. |
| Alta | Letture nascoste quando la forma coincide con il lemma | *Puella* e *bellum* mostrano tre letture ciascuno, *puellae* ne conserva quattro. |
| Alta | Preferiti sovrascritti da due pagine web | Due salvataggi da pagine già aperte sopravvivono al caricamento di una terza pagina. |
| Alta | Glosse fuorvianti e ordine dei risultati | *Nonne* spiega la domanda, *quotiens* si ritrova con «quante volte», *poiche* e *poiché* restituiscono lo stesso primo risultato sulle due piattaforme. |
| Media | Forme citate ma assenti o prive di analisi | *Inquit* porta a *inquam*, *amabat* indica persona, numero, modo e tempo. |
| Media | Una risorsa mancante blocca tutte le schede native | Con il solo SQLite si leggono ancora traduzione, esempi locali e grammatica. |
| Media | Accessibilità e leggibilità | Con caratteri grandi rimane spazio per scrivere. I segnalibri dei due *liber* sono distinguibili a voce. |
| Prima del rilascio iOS | Mancano prove sul dispositivo e sul simulatore | Completare compilazione, navigazione, tastiera, VoiceOver e riapertura su iOS. |

## Risultati verificati

### 1. La presenza di una parola in una frase non garantisce il lemma corretto

**D1 · Il caso di *victis*.** In Latino → IT, *victis* propone soltanto *victus* con il significato «cibo». La stessa scheda mostra «Dux victis parcit» e traduce «Il comandante risparmia i vinti». La spiegazione identifica correttamente un participio. L’identificativo scelto è quello del sostantivo di IV declinazione. Si vedano [*victus* participio di *vinco*](https://www.dizionario-latino.com/dizionario-latino-italiano.php?lemma=VICTUS200) e [*victus* sostantivo](https://www.dizionario-latino.com/dizionario-latino-italiano.php?lemma=VICTUS100).

La riga 58 di [esempi.txt](../dati/esempi.txt#L58) associa `victus=victis`. [didattica.py](../strumenti/didattica.py#L51) controlla che la parola compaia nella frase. [genera.py](../strumenti/genera.py#L170) poi la inserisce nell’indice sotto l’ID indicato. Un controllo basato sullo stesso indice può quindi convalidare l’errore.

**Correzione proposta.** Associare la frase a `parco` e `vinco`, registrare *victis* come participio e mantenere una frase pertinente per il sostantivo. Aggiungere una prova negativa che escluda *victus* «cibo» da *victis*. Il CSV segnala sette esempi con forma focale assente dalle tabelle e dall’infinito di una voce con tabelle. Fra questi ci sono anche varianti legittime come *diis*. Serve un controllo linguistico dei singoli casi.

**D2 · *Imperatorum*.** La [riga 2013 dei passi](../fonti/perseus/passi.tsv#L2013) assegna un passo del *Pro Murena* a *imperatum*, «ordine». Nel contesto Cicerone parla della disponibilità di comandanti, genitivo plurale di *imperator*. Verifica sul [testo latino, § 83](https://www.latin.it/autore/cicerone/orationes/pro_murena/83.lat) e sulla [traduzione del discorso](https://www.attalus.org/cicero/murena2.html). L’avviso «associato automaticamente» è presente, ma *imperatum* resta senza un esempio pertinente.

Con l’indice attuale, tre dei 679 passi indiretti hanno una forma focale riconducibile a più voci. Gli altri due sono *alias* e *utrum*. La condizione di [seleziona.py](../strumenti/seleziona.py#L25) oggi escluderebbe questi abbinamenti indiretti. La generazione ordinaria riusa il TSV preesistente. Occorre rivalidarlo quando mutano le forme, conservare le decisioni manuali e sostituire i passi scartati senza lasciare schede vuote.

### 2. Una ricerca esatta può nascondere la grammatica disponibile

**R1 · Riproduzione su Swift e HTML.** Selezionare Latino → IT, cercare il termine, aprire la voce indicata e confrontare la sezione delle letture con la tabella.

| Ricerca | Voce | Letture disponibili | Letture mostrate per la ricerca |
|---|---|---:|---:|
| *puella* | puella | 3 | 0 |
| *puellae* | puella | 4 | 4 |
| *bellum* | bellum, guerra | 3 | 0 |
| *bellum* | bellus, bello | 4 | 4 |
| *rex* | rex | 2 | 0 |
| *se* | se | 4 | 0 |

Il conteggio riguarda le forme scritte senza quantità vocaliche, secondo le tabelle attuali. In WebKit ho verificato anche zero celle evidenziate per *puella* e quattro per *puellae* a tutte le larghezze provate.

**Origine.** [genera.py](../strumenti/genera.py#L175) esclude il lemma dall’elenco delle forme aggiuntive. Swift [calcola il flag di forma](../App/Lessico.swift#L174) e [lo usa per abilitare le letture](../App/LessicoApp.swift#L333). L’[HTML](../strumenti/modello.html#L300) richiede l’appartenenza a `v.ff`. Entrambi ignorano l’uguaglianza con il lemma in questa fase.

**Impatto.** Il controllo strutturale individua 4.517 schede con almeno una lettura disponibile per la grafia del lemma, di cui **1.986 con più letture**. In sette schede l’esempio pertinente resta dietro a un altro. Per *bellum* appare prima *bello*. La stima misura le condizioni nel database. Le prove grafiche hanno riguardato un campione.

**Correzione proposta.** Separare la priorità in elenco dalla selezione della forma da analizzare. Abilitare la seconda per una corrispondenza latina esatta, sia lemma sia forma, escludendo prefissi, ricerche soltanto italiane e apertura senza ricerca. Usare lo stesso criterio per letture, evidenziazione e ordine degli esempi.

### 3. La ricerca trova una voce senza poterne spiegare la forma

**R2.** Su 40.934 associazioni supplementari tra chiave latina e voce, 1.372 non hanno una riga di tabella né un infinito corrispondente. Coinvolgono 1.314 voci e 1.359 grafie normalizzate distinte. Alcune sono varianti, supini o forme già commentate nella prosa. Il conteggio misura la mancanza di analisi strutturata.

- *Amabat* trova *amo*, *fuerant* trova *sum* e *domi* trova *domus*. Il motore restituisce zero letture per ciascuna. La guida di *domus* spiega comunque il locativo.
- *Amavissent* e *sunt* mostrano la lettura prevista. Il comportamento dipende dalla presenza in tabella.
- [genera.py](../strumenti/genera.py#L75) aggiunge numerose forme come stringhe. [Card.readings](../App/Lessico.swift#L54) e [readings in HTML](../strumenti/modello.html#L220) interrogano tabelle e infinito.

**Correzione proposta.** Associare ogni forma a una o più analisi con origine, categoria e tratti grammaticali. Generare indice e tabelle dagli stessi record. Separare le varianti ortografiche dalle forme flesse. Durante la migrazione indicare «Forma riconosciuta, analisi parziale» nei casi senza lettura.

**D3.** In 41 dei 99 blocchi latini distinti della sezione Grammatica e in 63 delle 534 frasi distinte degli esempi almeno una parola non ha una corrispondenza latina esatta. Sono compresi nomi propri, forme rare e parole estranee alla selezione. Conviene partire dalle forme che le schede usano proprio per spiegare una regola.

- [Le note su *memini* e *odi*](../dati/grammatica.txt#L37) insegnano *memineram* e *oderam*. La ricerca latina di entrambe è vuota.
- [La nota su *inquam*](../dati/grammatica.txt#L39) spiega *inquit*, anch’esso assente. *Inquam* è classificato «invariabile», pur essendo un verbo difettivo. Si vedano [Allen e Greenough, §§ 205–206](https://dcc.dickinson.edu/grammar/latin/defective-verbs).
- [La nota su *cum*](../dati/grammatica.txt#L45) impiega *mecum*, *tecum*, *nobiscum* e *secum*. Nessuna delle quattro forme è ricercabile. Per questi composti occorre spiegare sia il pronome sia la preposizione.

### 4. Accenti, omografi e ricerca italiana

**R3 · Ordine diverso per la stessa ricerca.** In Italiano → LA l’app confronta la prima glossa con il testo minuscolo originale, mentre la pagina usa la glossa normalizzata. La chiave di accesso invece è normalizzata in entrambi i motori. Per 13 chiavi italiane normalizzate il modello dei due ordinamenti produce sequenze diverse tra i risultati esatti. Per dieci cambia il primo. Esempi eseguiti sui due motori:

| Ricerca | Primo risultato Swift | Primo risultato HTML |
|---|---|---|
| poiche | cum congiunzione | quoniam |
| poiché | quoniam | quoniam |
| percio | ergo | ideo |
| perciò | ideo | ideo |
| diversita | varietas | diversitas |
| diversità | diversitas | diversitas |

Il confronto è in [Lessico.swift](../App/Lessico.swift#L175) e [modello.html](../strumenti/modello.html#L331). Registrare in fase di generazione la posizione della glossa da cui deriva ciascuna chiave e condividere i criteri di ordinamento. Aggiungere prove sui primi risultati in entrambe le versioni.

**Segni distintivi.** Il sistema elimina accenti e quantità vocaliche prima di ordinare. In latino *mālum* presenta prima «male» e poi «mela». *Dĭco* mostra prima «dire», anche se la [nota interna](../strumenti/morfologia.py#L51) distingue *dĭco* da *dīco*. Conservare la ricerca tollerante e dare precedenza alla grafia esplicitamente marcata quando i dati lo consentono. Ci sono 76 gruppi di grafie latine con due voci, non tutti distinguibili tramite quantità.

**Limite della direzione italiana.** La ricerca italiana indicizza glosse e loro prefissi. In entrambe le versioni «è» mostra *et*, *atque*, *ac* ai primi tre posti. «Sono» restituisce soltanto *canorus* perché la glossa inizia con «sonoro». Queste risposte possono sembrare traduzioni esatte. Distinguere graficamente «Corrispondenze esatte» e «Inizia con», quindi introdurre forme italiane curate per *essere*, *avere* e altri verbi frequenti. Conservare il testo accentato per distinguere per esempio «è» da «e».

**Testo incollato.** *Puellae.* e *rex,* non danno risultati. Rimuovere la punteggiatura esterna quando il testo incollato contiene una sola parola, preservando apostrofi e trattini interni.

### 5. Alcune traduzioni si degradano nell’importazione

- *Nonne* mostra «è ciò che. non». La fonte locale ha già questo difetto. È utile spiegare che introduce spesso una domanda che si aspetta una risposta affermativa, per esempio «non è forse…?». Si veda [Allen e Greenough, Questions](https://dcc.dickinson.edu/grammar/latin/questions).
- *Quotiens* mostra «spesso con... totiens». La [riga 7826 della fonte](../fonti/collatinus/lemmes.it#L7826) contiene anche «tutte le volte che». Il [filtro di pulizia](../strumenti/genera.py#L46) scarta i segmenti che terminano in «che» e conserva il frammento di nota. Ripristinare gli usi interrogativo e relativo, verificabili nel [Dizionario Olivetti](https://www.dizionario-latino.com/dizionario-latino-italiano.php?lemma=QUOTIENS100).
- *Totiens* mostra «tanta volta» e *averto* contiene «qqf.». Servono una revisione delle glosse e un controllo dei frammenti di note prima di inserirli nell’indice italiano.

**Proposta.** Correggere le glosse locali per ID, mantenere intatte le fonti e produrre in fase di importazione un elenco dei segmenti eliminati e di quelli sospetti. Le 910 glosse locali lasciano 4.169 voci con glossa automatica. Questa cifra descrive la provenienza e non misura gli errori.

### 6. Preferiti e persistenza

**Perdita riprodotta in due contesti web con archivio condiviso.** Aprire A e B prima di effettuare salvataggi. Salvare *puella* in A, poi *bellum* in B. Alla riapertura compare soltanto *bellum*. [Il JavaScript](../strumenti/modello.html#L178) carica un insieme all’avvio e successivamente riscrive l’intero elenco. La prova usa il codice distribuito con due contesti Node e una memoria simulata comune. Il caso riguarda le pagine che condividono la stessa memoria.

**Correzione proposta.** Conservare un valore per ID, sincronizzare le modifiche tra le pagine aperte e migrare l’elenco esistente. Provare aggiunta e rimozione alternate, ricaricamento e indisponibilità di memoria persistente.

**Rischio Mac da confermare nell’interfaccia.** [WindowGroup](../App/LessicoApp.swift#L8) può ospitare più finestre. Ciascuna mantiene la propria [copia di Library](../App/LessicoApp.swift#L92), caricata alla comparsa e [riscritta per intero](../App/LessicoApp.swift#L159) a ogni variazione. Un aggiornamento della cronologia potrebbe sovrascrivere preferiti più recenti di un’altra finestra. Provare due finestre, poi centralizzare la libreria nel livello applicazione e separare i due insiemi persistenti.

### 7. Un guasto nei passi d’autore rende inutilizzabili le schede native

**Prova di guasto controllata.** Ho aperto una copia temporanea del database senza *passi.tsv*. La ricerca di *puella* restituisce la voce. L’apertura di *puella*, *sum* e *amo* fallisce con errore file 260. Il pacchetto Mac esaminato contiene il TSV e supera i test ordinari.

[Lexicon.detail](../App/Lessico.swift#L231) decodifica prima la scheda, poi propaga il fallimento di [passage](../App/Lessico.swift#L198). Una riga TSV con un numero errato di campi provoca anch’essa un errore per l’intero caricamento, per ispezione del codice. L’interfaccia mostra «Dettagli grammaticali non disponibili» anche se le informazioni grammaticali in SQLite sono integre.

**Correzione proposta.** Isolare il caricamento dei passi e del glossario. Mostrare comunque la scheda e segnalare l’indisponibilità dei soli passi. Tenere un controllo rigoroso sui file nel processo di compilazione. In alternativa, importare i passi in una tabella indicizzata e leggerli per ID.

### 8. Grafica e accessibilità

- Le 40 combinazioni già previste da [VerificaLayout.m](../strumenti/VerificaLayout.m) sono passate in WebKit. Comprendono cinque ricerche, quattro larghezze e due temi. La lampadina conserva la scheda aperta. Non sono emersi sforamenti orizzontali della pagina nei casi provati.
- Ho ripetuto *amavissent* con area alta 860 px e dimensione del carattere radice al 100%, 150% e 200%. A 320 px di larghezza il campo passa da 141 a 106 e poi a 72 px, mentre il blocco di ricerca cresce da 107 a 164 e poi a 261 px. A 390 px e 200% il campo misura 142 px. Valutare un selettore compatto per la direzione e disattivare la barra fissa quando occupa troppo spazio. La simulazione CSS non copre Dynamic Type di iOS.
- In SwiftUI il [segnalibro](../App/LessicoApp.swift#L305) annuncia solo azione e lemma. Le due voci di *liber* producono la stessa etichetta. Aggiungere categoria o prima glossa, come nella versione web. L’osservazione riguarda il codice. L’ascolto con VoiceOver resta da verificare.
- Il totale «5.003 lemmi» è scritto a mano in [due punti Swift](../App/LessicoApp.swift#L243) e [nell’HTML](../strumenti/modello.html#L127). Oggi corrisponde al database. Ricavarlo dai metadati per evitare discrepanze alla prossima espansione.

## Verifiche svolte e limiti

Ambiente locale Apple Silicon, macOS 27.2, Swift 6.4.2 in modalità Swift 5, Python 3.9.6, Node 24.22.1 e WebKit di sistema. Le misure riguardano il Mac utilizzato.

| Verifica | Esito |
|---|---|
| Integrità SQLite, copertura, corrispondenza dati HTML e CSV | Superata con [verifica.py](../strumenti/verifica.py) |
| JavaScript e DOM minimo | Superata con [verifica.cjs](../strumenti/verifica.cjs) |
| App Mac, firma del pacchetto esistente e formato del progetto Xcode | Compilazione separata riuscita, firma e sintassi del progetto valide |
| Motore Swift sul database incluso nell’app | 25 ricerche e lettura delle 5.079 schede superate |
| Rigenerazione in cartella temporanea | HTML e CSV identici byte per byte. SQLite diverso come file, zero differenze nelle righe delle quattro tabelle in entrambi i versi |
| iOS | SDK del simulatore assente. Compilazione e comportamento su iPhone da verificare |
| Revisione linguistica | Controlli automatici sull’intera base e verifiche puntuali sulle fonti. Nessuna certificazione filologica completa |

Su 25 ripetizioni per termine a motore caldo, con massimo 41 risultati, le mediane del motore Swift sono state circa 0,07–0,08 ms per *bellum*, *puellae*, *amavissent* e «città», e 1,84 ms per il prefisso *a*. La misura esclude avvio, composizione grafica e tempi della tastiera. Prima di ottimizzare SQLite conviene misurare su iPhone il primo ingresso nella scheda e la lettura del TSV. Nella pagina web ogni digitazione ripercorre le 5.079 voci. Misurare il comportamento su Safari mobile prima di introdurre un indice ulteriore.

I test esistenti verificano bene la presenza dei dati. [TestLessico.swift](../strumenti/TestLessico.swift#L78) controlla che le forme tabellari siano reperibili, includendo il lemma nell’insieme ammesso. Rimangono scoperti il percorso inverso dalla ricerca alle letture visibili, la coerenza semantica delle collocazioni e le scritture da più finestre.

## Come ripetere l’analisi

Dalla radice del progetto. Le prove aggiuntive sono diagnostiche e stampano anche le anomalie. Un codice di uscita zero indica che la misurazione è terminata.

```sh
python3 -B strumenti/verifica.py
node strumenti/verifica.cjs
python3 -B strumenti/audit.py
node analisi/prova-web.cjs
work=$(mktemp -d)
python3 -B strumenti/audit.py --csv > "$work/riscontri.csv"
swiftc -module-cache-path "$work/cache" -swift-version 5 -parse-as-library App/Lessico.swift analisi/ProvaNativa.swift -o "$work/prova"
"$work/prova"
swiftc -module-cache-path "$work/cache" -swift-version 5 -parse-as-library App/Lessico.swift strumenti/TestLessico.swift -o "$work/test"
"$work/test" Lessico.app/Contents/Resources/dizionario.sqlite
clang -Wno-deprecated-declarations -fobjc-arc -framework AppKit -framework WebKit strumenti/VerificaLayout.m -o "$work/layout"
"$work/layout"
```

### Legenda del CSV

Le 6.023 righe sono osservazioni sovrapponibili. Una voce può ricorrere più volte. La frequenza è quella del lemma nel corpus di partenza. Usarla per ordinare la revisione all’interno di ogni gruppo.

| Codice | Righe | Interpretazione |
|---|---:|---|
| D1 | 7 | Esempi con una forma focale fuori dalle analisi della scheda dotata di tabelle |
| D2 | 3 | Passi indiretti con più candidati per la forma evidenziata |
| D3e / D3g | 63 / 41 | Esempi o blocchi grammaticali con parole prive di riscontro esatto. Per i testi ripetuti si riporta un solo ID rappresentativo |
| R1 / R1s | 1.986 / 2.531 | Grafia del lemma con più letture o una sola, esclusa dalle forme supplementari |
| R1e | 7 | Esempio coincidente con il lemma disponibile dopo il primo |
| R2 | 1.372 | Coppie forma–voce senza analisi tramite tabella o infinito |
| R3 / R3s | 10 / 3 | Divergenze previste nella prima posizione o solo nelle successive per le chiavi italiane esatte normalizzate |

Per controllare le correzioni, confrontare nuovamente i risultati delle due applicazioni. Alcuni indicatori strutturali del CSV possono restare invariati se si interviene soltanto nell’interfaccia.
