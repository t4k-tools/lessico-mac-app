# Fase 3 · Riconoscimento delle forme latine

13 dicembre 2026 · [Guida a Lessico](../../README.md) · [Fase precedente](../primi-mille/README.md)

## Cosa provare

Nella ricerca **Latino → IT**, apri la voce e leggi «Possibili letture» prima di scegliere la traduzione.

| Ricerca | Lemma | Come leggere la forma |
|---|---|---|
| *sedentem* | *sedeo* | Participio presente, accusativo singolare maschile o femminile. Cerca il nome con cui concorda. |
| *fertur*, *afferri*, *attulisset* | *fero*, *adfero*, *adfero* | Il primo è un presente passivo, il secondo un infinito passivo, il terzo un congiuntivo piuccheperfetto. |
| *abessent*, *abisse* | *absum*, *abeo* | «Fossero assenti» e «essere andati via» appartengono a due famiglie diverse. |
| *proficiscere* | *proficiscor* | L’imperativo deponente al singolare può tradursi «parti». |
| *legendum* | *lego* | In *ad legendum* il gerundio esprime lo scopo, «per leggere». In *librum legendum* il gerundivo concorda con *librum*, «un libro da leggere». |
| *amaverit* | *amo* | La forma può essere futuro anteriore indicativo oppure perfetto congiuntivo. Decide la costruzione della frase. |
| *amanti* | *amans*, *amo* | La ricerca mantiene entrambe le voci. Il rinvio nella scheda di *amans* segnala anche il verbo. |

## Risultati sullo stesso campione

Il confronto riguarda 23.952 occorrenze, comprese le ripetizioni. Un esito positivo significa che almeno un risultato esatto ha la grafia normalizzata del lemma annotato. Il conteggio prescinde dall’ordine dei risultati, dalla correttezza dell’accezione e dalla scelta della funzione grammaticale.

| Gruppo | Occorrenze | Lemma atteso prima | Lemma atteso dopo | Forma assente prima | Forma assente dopo |
|---|---:|---:|---:|---:|---:|
| Tutte le categorie | 23.952 | 19.111 | 20.983 | 3.418 | 1.692 |
| Verbi, categoria VERB | 5.776 | 3.261 | 5.088 | 2.059 | 410 |
| Di cui forme finite | 3.776 | 2.477 | 3.465 | 1.181 | 186 |
| Di cui participi | 1.273 | 215 | 963 | 734 | 173 |
| Di cui infiniti | 726 | 569 | 659 | 144 | 51 |

Tra i verbi, 4.463 occorrenze restituiscono soltanto la grafia attesa e 625 la restituiscono insieme ad altre. In 278 casi compaiono solo grafie diverse e in 410 manca una corrispondenza esatta. Una sola grafia può a sua volta comprendere più omografi. Una sola occorrenza verbale ha l’etichetta aggiuntiva *Conv*. Le 369 occorrenze classificate AUX rientrano nel totale generale.

Scarica il confronto [prima](copertura-ud-prima.csv) e [dopo](copertura-ud-dopo.csv) per categoria oppure il dettaglio dei verbi [prima](copertura-verbi-prima.csv) e [dopo](copertura-verbi-dopo.csv).

## Come funziona

Il [generatore](../../strumenti/genera.py) usa [regole di flessione](../../strumenti/flessione.py), paradigmi locali e temi di Collatinus e WORDS. I due programmi leggono le stesse analisi offline. Le frasi di esempio, le citazioni e il campione UD restano separati dalla costruzione delle forme.

- Le chiavi latine supplementari passano da 83.380 a 307.645. I lemmi distinti rimangono 10.000. Una chiave può coincidere con un lemma e rimandare a più voci.
- Il participio presente è disponibile per 2.896 voci e il gerundio per 2.894. Il passivo personale richiede un’indicazione di transitività di WORDS o una scelta esplicita, con gestione separata degli irregolari. Le letture dei deponenti e dei semideponenti distinguono il valore del participio perfetto.
- Per contenere le varianti, i participi futuri e le contrazioni del perfetto sono selettivi. Il generatore privilegia i verbi con frequenza Collatinus almeno 100, il gruppo scolastico, i transitivi selezionati, i deponenti e gli irregolari. Quando il tema non è disponibile la copertura può essere parziale. Per *cubo*, *persono* e *praesto* il perfetto segue il tema fornito dalla fonte.
- Dei 2.563 rinvii indiretti, [349 hanno più candidati](../../dati/passi-ambigui.tsv). Le schede mostrano le alternative. La generazione si ferma se cambiano il riferimento, la forma evidenziata o gli identificativi in un rinvio ambiguo. Il registro documenta le ambiguità da esaminare, senza certificare l’attribuzione del passo.

Rimangono fuori dalla verifica la disambiguazione nel contesto, la ricostruzione delle forme composte da più parole e la validazione filologica di tutte le forme generate. Il campione è stato consultato durante lo sviluppo e serve a misurare la copertura su quei testi.

## Fonti e riproducibilità

Per i modelli sono stati consultati Allen e Greenough su Dickinson College Commentaries, in particolare [participi](https://dcc.dickinson.edu/grammar/latin/forms-participle), [gerundio e gerundivo](https://dcc.dickinson.edu/grammar/latin/gerund-and-gerundive), [deponenti](https://dcc.dickinson.edu/grammar/latin/deponent-verbs) e [contrazioni e imperativi](https://dcc.dickinson.edu/grammar/latin/peculiarities). Per gli irregolari si vedano [composti di sum](https://dcc.dickinson.edu/grammar/latin/irregular-verbs-compounds-sum), [fero ed edo](https://dcc.dickinson.edu/grammar/latin/irregular-verbs-fer%C5%8D-and-ed%C5%8D), [fio](https://dcc.dickinson.edu/grammar/latin/irregular-verbs-f%C4%AB%C5%8D) e [volo, nolo, malo](https://dcc.dickinson.edu/grammar/latin/irregular-verbs-vol%C5%8D-n%C5%8Dl%C5%8D-m%C4%81l%C5%8D).

Il [controllo](../integrazione/controllo.py) verifica le impronte dei file *train* e *test* di [UD Latin Perseus](https://github.com/UniversalDependencies/UD_Latin-Perseus). I conteggi derivati dalle annotazioni di Giuseppe G. A. Celano e degli [altri autori](https://github.com/UniversalDependencies/UD_Latin-Perseus#readme) rimangono separati dai dati distribuiti con l’app e sono disponibili sotto [CC BY-NC-SA 2.5](https://creativecommons.org/licenses/by-nc-sa/2.5/).

Per ripetere la misura sulla versione installata, usa la cartella contenente i due file originali indicati nella [procedura di confronto](../integrazione/README.md).

```sh
python3 -B analisi/integrazione/controllo.py /private/tmp/lessico-verifica --ud /percorso/cartella
```

## Verifiche dell’app

[Anteprima di *legendum* in tema chiaro](scheda-legendum.png) · [Tema scuro](scheda-legendum-scura.png)

Su macOS il test nativo ha letto 10.076 schede latine, comprese le 317.088 associazioni tra forme supplementari e voci. Una prova separata ha aperto 7.659 titoli italiani. I test Swift e JavaScript includono 14 nuove ricerche verbali, letture multiple e avvisi sui passi. Il confronto delle 36 ricerche di integrazione è riuscito. WebKit ha superato 56 prove con sette ricerche, quattro larghezze e due temi. Il progetto Xcode supera il controllo sintattico. Manca l’SDK del simulatore per verificare l’esecuzione su iOS.

### Tempi di lettura

In HTML la ricerca condivide con il glossario un indice delle forme esatte. Su Mac il generatore salva le statistiche SQLite con `ANALYZE indice` per permettere al motore di scegliere l’indice `per_voce` quando apre una scheda.

Il [test dei tempi](Tempi.swift) legge una scheda ogni 50 fra le prime 10.000 e controlla ogni analisi. Sono state confrontate due copie dello stesso archivio finale, una delle quali priva delle sole statistiche sull’indice. Il tempo mediano di tre esecuzioni per 200 schede e 5.889 forme è sceso da 4,86 a 0,11 secondi. La misura locale esclude il disegno dell’interfaccia. I tempi dipendono da dispositivo, carico e cache.

```sh
swiftc -O -swift-version 5 -parse-as-library App/Lessico.swift analisi/forme/Tempi.swift -o /private/tmp/lessico-tempi
/private/tmp/lessico-tempi
```
