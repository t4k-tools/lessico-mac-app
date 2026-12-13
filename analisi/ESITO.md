# Lessico · Verifica delle correzioni

13 dicembre 2026 · Codex · Mac Apple Silicon, Swift 6.4.2, Python 3.9.6, Node 24.22.1 e WebKit di sistema.

Il [rapporto del 12 dicembre](README.md) e il [CSV iniziale](riscontri.csv) conservano il punto di partenza. Le 6.023 osservazioni erano sovrapponibili. Il nuovo [controllo](../strumenti/audit.py) confronta le analisi SQLite con le letture effettivamente costruite dal JavaScript, considera anche le nuove letture supplementari e controlla la prima frase tradotta. Il risultato è di zero anomalie secondo questi criteri. Il dato riguarda le verifiche automatiche e lascia aperta la revisione linguistica.

## Verifica dell’ampliamento a 10.000 lemmi

Con le [4.973 aggiunte](../dati/estensione.txt) il database contiene 10.076 schede. Il confronto con l’archivio precedente ha conservato ogni riga originale di `voci`, `schede` e `indice`. I controlli Python confrontano CSV, HTML e SQLite, verificano i collegamenti e accertano che i passi privi di traduzione offrano almeno un’altra parola consultabile. La verifica Swift ha aperto tutte le 10.076 schede e ha superato 37 prove di ricerca, tra cui *bibliothecae*, *alleanza* e *nove*. La diagnosi automatica ha rilevato zero anomalie secondo i criteri descritti sopra.

Le prove di visualizzazione WebKit comprendono entrambi i temi e quattro larghezze. La verifica delle fonti conferma che i 4.973 nuovi estratti provengono dal testo di Lewis e Short. Il senso della citazione e la traduzione delle singole voci richiedono ancora una revisione editoriale.

## Che cosa cambia per chi traduce

| Prova | Risultato osservato |
|---|---|
| *Victis* | Apre *vinco* e mostra il participio perfetto passivo. La scheda *victus* «vitto» ha un proprio esempio. |
| *Puella*, *puellae*, *bellum*, *rex*, *se* | Rispettivamente 3, 4, 3, 2 e 4 letture. L’esempio con *bellum* ha precedenza su quello con *bello*. |
| *Mālum*, *mălum*, *dĭco*, *ŏs* | La quantità digitata orienta il primo risultato mantenendo disponibili gli omografi. |
| *Amabat*, *fuerant*, *inquit*, *mecum*, *oderam*, *memineram* | Ricerca esatta con analisi morfologica o spiegazione del composto. |
| «poiche» e «poiché», «percio» e «perciò» | L’app e la pagina propongono rispettivamente *quoniam* e *ideo* per entrambe le grafie. |
| «è», «sono», «ho» in Italiano → LA | Le prime due ricerche propongono *sum*, la terza *habeo*. La ricerca per prefisso ha un’etichetta distinta. |
| Due pagine web che salvano voci diverse | Una terza pagina ritrova entrambe le voci. Verificate anche rimozione e lettura dei vecchi preferiti con archivio simulato. |
| SQLite senza passi TSV | *Puella*, *sum* e *amo* conservano grammatica e contenuto locale. Compare un avviso dedicato ai passi. |

## Dati e controllo degli errori

- Il generatore esige un’analisi indipendente per la forma evidenziata in un esempio. La presenza di un termine nella frase non lo associa più automaticamente a un lemma.
- I testi di studio hanno 24 lemmi aggiuntivi. Tutte le parole dei 554 esempi e dei 105 blocchi latini distinti della grammatica sono reperibili in almeno una voce. La forma può avere più interpretazioni.
- Le tabelle di 66 verbi selezionati sono state ampliate. Per 27 sono presenti anche tempi passivi semplici. I tempi composti passivi e le forme dei verbi difettivi, deponenti e irregolari restano parziali.
- La verifica Swift controlla la direzione inversa su tutte le 45.148 associazioni supplementari tra chiave latina e voce. Una lettura può essere descrittiva, per esempio per una variante ortografica.
- Ho rimosso nove rinvii indiretti ambigui e aggiunto esempi tradotti per quelle voci. Fra questi c’era *imperatorum*, riferito ai comandanti nel [Pro Murena, § 83](https://www.attalus.org/cicero/murena2.html). La rigenerazione ora segnala un rinvio indiretto divenuto ambiguo. I passi d’autore rimasti sono 4.639.
- I segnalibri SwiftUI includono la glossa nell’etichetta accessibile. Lo stato di preferiti e cronologia è condiviso dall’applicazione. Resta da provare il comportamento con più finestre Mac reali e con VoiceOver.

## Prove eseguite

Prima dell’ampliamento, il database incluso coincideva con quello generato. Sono passati il controllo della firma locale, la compilazione Mac, il controllo sintattico del progetto Xcode e i test Python, JavaScript e Swift sulle 5.103 schede. WebKit ha superato le 40 combinazioni già previste. Con carattere radice al 200% su una pagina larga 320 px il campo di ricerca passa da 72 a 158 px. L’altezza del blocco di ricerca scende da 261 a 158 px. Questa misura simula un cambiamento del carattere nel foglio di stile.

Per ripetere i controlli dalla radice del progetto, eseguire le [prove di base](../README.md#riproduzione) e la simulazione di archivio incompleto.

```sh
work=$(mktemp -d)
swiftc -module-cache-path "$work/cache" -swift-version 5 -parse-as-library App/Lessico.swift analisi/ProvaNativa.swift -o "$work/prova"
"$work/prova"
```

Per iOS il comando `bash strumenti/verifica-ios.sh` segnala che manca l’SDK del simulatore. Restano da verificare la compilazione iPhone, la tastiera, la navigazione, Dynamic Type e VoiceOver sul dispositivo.
