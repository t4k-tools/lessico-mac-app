# Lessico · Verifica del dizionario integrato

> Questo rapporto e i sette elenchi descrivono la versione precedente alle correzioni. Per lo stato attuale consulta [esito delle prove e problemi residui](ESITO.md).

13 dicembre 2026 · Mac Apple Silicon · Archivio di 10.000 lemmi latini, 10.076 schede latine e 7.162 schede italiane.

[Esplora i sette elenchi filtrabili](Revisione.html) · [Controlli precedenti](../ESITO.md) · [Guida a Lessico](../../README.md)

**Prima priorità.** Collegare la traduzione al significato italiano pertinente. La scheda più insidiosa è quella che si apre regolarmente e spiega la parola sbagliata. Conviene intervenire anche sulla ricerca per titolo e sulle forme verbali prima di ampliare il lemmario. Questa verifica lascia invariati applicazione, database e testi in uso.

## Problemi riprodotti

| Priorità | Prova e risultato attuale | Intervento e verifica di accettazione |
|---|---|---|
| Alta | Apri il pronome latino *se*, poi «si». La scheda parla solo della nota musicale e riporta l’origine di quel nome. Apri invece *si* latino e tocca «se». Il primo significato è condizionale, ma l’origine mostrata è quella del pronome. | Separare gli omografi italiani e associare l’etimologia a ciascuno. Nei due percorsi dare precedenza rispettivamente al pronome riflessivo e alla congiunzione. Lasciare gli altri significati accessibili. |
| Alta | Cerca *quaestor*. Compare «il questeur». In direzione italiana *questeur* trova la voce, *questore* non restituisce nulla. La scheda italiana di *questore* esiste già, raggiungibile da *quaestorius* tramite «relativo al questore». Anche *frigus* contiene «il froidure» e *vitreus* contiene «uitrea, orum». | Correggere le glosse nella fonte locale e rigenerare gli indici. Verificare che «questore» trovi *quaestor* e distingua il magistrato romano dall’uso moderno. Rivedere i frammenti prima di creare schede per le traduzioni mancanti. |
| Alta | In direzione italiana *sé* dà per primo *si*, la congiunzione. *Sì* dà il pronome latino *se*. I risultati di *se* e *sé* coincidono, come quelli di *si* e *sì*. | Dare priorità alla grafia italiana esatta, mantenendo i suggerimenti senza accento in seconda posizione. Per «sì» richiedere un equivalente pertinente al contesto o segnalare l’assenza di una corrispondenza esatta. Conservare *citta → città* e *è → sum*. |
| Alta | *Bicchiere* e *acero* sono schede presenti, ma digitandole in italiano si ottengono zero risultati. | Mostrare una sezione «Vocabolario italiano» basata sui titoli. Tenere separati gli equivalenti latini e i contesti in cui compare la parola. Per esempio *acernus* significa «di acero», quindi non va proposto automaticamente come sostantivo «acero». |
| Media | *Non vult* trova *nolo*. Con due spazi interni o con uno spazio non separabile la ricerca è vuota. Stesso comportamento con *essere  in grado di*. La ricerca di *un po’* elimina l’apostrofo e perde la corrispondenza esatta con *aliquantum*, già indicizzata. | Uniformare gli spazi interni. Togliere i segni di citazione in coppia senza eliminare l’apostrofo lessicale. Provare anche «un po’», *po'*, *puellae.* e *mālum*. |
| Media | Sul web cerca *a*, mostra altre voci e apri la 41ª. Entra nei preferiti e torna indietro. La ricerca torna a 30 voci e la scheda aperta scompare. | Conservare limite, ID delle schede aperte e posizione di lettura. Riprovare anche dopo una rimozione dai preferiti. La prova riguarda lo stato della pagina, non la perdita dei segnalibri. |
| Media, guasto simulato | Su una copia temporanea Mac, una riga di una sola colonna in fondo a `passi.tsv` rende indisponibili tutti i passi. Una seconda riga per *fero* con sette campi fittizi sostituisce il passo valido senza avviso. Il file distribuito supera i controlli. | Durante la generazione respingere record non validi o duplicati. In lettura conservare le righe valide e segnalare le omissioni. Verificare che una riga corrotta lasci consultabile il passo di *careo*. |

Per verificare le distinzioni linguistiche si vedano [si pronome](https://www.treccani.it/vocabolario/si1/), [se congiunzione](https://www.treccani.it/vocabolario/se2/), [se pronome](https://www.treccani.it/vocabolario/se3/), [sé](https://www.treccani.it/vocabolario/se/) e [questore](https://www.treccani.it/vocabolario/questore/) nel Vocabolario Treccani.

### Dove intervenire

- [italiano.py](../../strumenti/italiano.py), funzioni `resolve`, `convert` e `install`. Il collegamento dipende dalla traduzione testuale. Due voci con la stessa traduzione ricevono la stessa scheda, che ha una sola origine. Conservare un ID per omografo, un ID per accezione e, per ogni traduzione, la voce latina di partenza. Usare prima le corrispondenze revisionate. Dove mancano, indicare il suggerimento automatico.
- [Lessico.swift](../../App/Lessico.swift), righe 20–23, 178–229 e 247–263. La normalizzazione opera prima del confronto, l’ordinamento esatto delle glosse usa chiavi senza accenti e la ricerca legge l’indice delle voci latine. La lettura dei passi popola un’unica cache. In [LessicoApp.swift](../../App/LessicoApp.swift) verificare anche la selezione della traduzione e la presentazione della prima accezione.
- [modello.html](../../strumenti/modello.html), funzioni `searchText`, `showItalian`, `render`, `refresh` e gestione di `#saved`. L’HTML memorizza la ricerca e la direzione, poi ricostruisce l’elenco iniziale. Applicare le modifiche al modello, rigenerando il file distribuito.
- [letture.py](../../strumenti/letture.py), funzioni `estendi` e `letture`. Verificare forme irregolari, participi e varianti in modo indipendente dagli esempi e dalle tabelle generate.

## Che cosa manca al vocabolario italiano

| Unità di misura | Risultato |
|---|---|
| 10.576 traduzioni distinte | 6.932 con scheda diretta, 3.072 spiegate tramite singole parole e [572 senza scheda locale](traduzioni-scoperte.csv). |
| 10.076 schede latine | 6.558 hanno una scheda diretta per ogni traduzione. Per 1.900 manca una scheda diretta per tutte le traduzioni. Fra queste, 336 non hanno nemmeno un collegamento per componenti. |
| 7.162 titoli italiani | 6.245 corrispondono a una chiave o variante italiana esatta. Dei [917 titoli restanti](titoli-italiani.csv), 395 hanno risposte solo per prefisso e 522 non ne hanno. È una misura dell’indice. La ricerca apre comunque un elenco di voci latine. |
| Qualità delle schede italiane | 153 senza etimologia, 1.028 con origine che inizia per «vedi», 4.465 senza esempio nei campi delle accezioni e 937 con sole descrizioni di forme flesse. I gruppi possono sovrapporsi. |
| Ordine delle definizioni | In [468 collegamenti su 445 voci latine](ordine-significati.csv) una categoria uguale alla categoria latina compare dopo la prima. Da *sum*, «essere» presenta prima il sostantivo. Da *possum*, «potere» presenta il verbo al sesto posto. Sono casi da esaminare, poiché una traduzione può cambiare categoria. |

Il conteggio iniziale di 7.009 etimologie misura campi non vuoti. Conviene distinguere spiegazioni autonome, rinvii e campi mancanti. Un rimando come «vedi ala» dovrebbe aprire *ala* e conservare la via di ritorno. Per le locuzioni servono una definizione d’insieme e un esempio, come già avviene per *voler bene*. La frequenza usata negli elenchi proviene dal lemma latino e non misura le ricerche degli utenti.

## Prova indipendente sulle forme latine

Ho confrontato i due file annotati di [UD Latin Perseus](https://universaldependencies.org/treebanks/la_perseus/) con le chiavi latine esatte, inclusi i lemmi. Ho considerato parole alfabetiche con lemma alfabetico e identificativo intero, escludendo nomi propri, punteggiatura e categorie X o ignote. Le grafie sono normalizzate come in Lessico. Ogni occorrenza è contata, anche se ripetuta. I file train e test sono usati insieme per descrivere la copertura, senza addestrare modelli.

| Su 23.952 occorrenze | Numero | Quota |
|---|---:|---:|
| La grafia del lemma annotato compare tra i risultati esatti | 19.022 | 79,4% |
| Risultato esatto con altra grafia del lemma | 1.416 | 5,9% |
| Nessuna corrispondenza esatta | 3.514 | 14,7% |

Il primo gruppo non prova che l’app mostri l’omografo o il senso giusto per primo. Il secondo comprende convenzioni diverse, come *ab* e *a*, *sui* e *se*, *coepio* e *coepi*. Il terzo comprende abbreviazioni e segmenti come *-que* separati dal corpus. I risultati misurano il campione scelto e non la percentuale di traduzioni esatte.

**I verbi sono la priorità.** Su 5.776 occorrenze VERB mancano 2.120 forme esatte, il 36,7%. Rappresentano il 60,3% di tutte le assenze. Considerando ogni categoria, per 2.337 occorrenze mancanti il lemma normalizzato è già presente. Il confronto completo si trova in [copertura per categoria](copertura-ud.csv) e [forme assenti](forme-ud.csv).

- *Dic* e *duc* ricevono l’analisi di imperativo. *Fac* e *fer* mostrano soltanto lemmi che iniziano con quelle lettere. Inserire esplicitamente le quattro eccezioni e provare anche i composti. Si veda [Allen e Greenough, § 182](https://dcc.dickinson.edu/tr/grammar/latin/peculiarities).
- Cercare *ait* e *aiunt* dovrebbe recuperare *aio*, mentre *dicens*, *dicentem* e *dicentes* richiedono il participio di *dico* «dire». Il campione contiene rispettivamente 9, 9 e 8 occorrenze delle tre forme del participio. Verificare i paradigmi dei [verbi difettivi](https://dcc.dickinson.edu/el/grammar/latin/defective-verbs). Fra i 2.921 verbi di Lessico ci sono 883 schede prive del campo paradigma e 14 senza tabelle. Per i difettivi è preferibile documentare i limiti attestati.
- Aggiungere i rinvii *sese → se* e *affero → adfero*, conservando la grafia digitata. Verificare [i riflessivi](https://dcc.dickinson.edu/grammar/latin/reflexive-pronouns) e la [voce affero](https://dcc.dickinson.edu/latin-core/affero). Per *senatusque*, cercare prima la parola intera e soltanto dopo proporre *senatus + -que*. Proteggere le voci autonome come *atque* e *neque*.

## Arricchimento proposto

1. **Correggere prima i casi che insegnano una cosa sbagliata.** Usare *se*, *si*, *quaestor*, *frigus* e *vitreus* come prove iniziali. Rivedere le traduzioni prive di scheda partendo da quelle che interessano più voci, per esempio *fornire* e *sistemare*. Separare gli articoli grammaticali dalle traduzioni ed evitare di dividere le accezioni con una semplice virgola.
2. **Recuperare esempi già disponibili.** Le 554 frasi tradotte coprono 770 schede. Altre 9.306 mostrano un passo con glossario. Nelle [prime mille per frequenza](priorita-esempi.csv) mancano 649 esempi tradotti a livello di scheda. Ho trovato [185 possibili riusi](frasi-candidate.csv), di cui 114 nelle prime mille. Per ciascuna voce ho scelto una frase contenente una forma collegata a un solo ID nell’indice attuale. Verificare il significato in contesto e scrivere una spiegazione mirata prima di inserirla. Se tutte le 114 proposte fossero idonee resterebbero 535 schede prioritarie da completare.
3. **Organizzare una scheda per costruzioni.** Per *fero*, collegare l’esempio già presente *Puer auxilium fert* alla locuzione *auxilium ferre*, «prestare aiuto». Aggiungere *legem ferre*, «proporre una legge», con una frase distinta. In *Fortiter dolorem fert* il verbo significa «sopporta». La stessa frase può servire sotto *dolor* per spiegare che *dolorem* è l’oggetto in accusativo. Riscontri in [Sapere, fero](https://www.sapere.it/sapere/dizionari/traduzioni/latino-italiano/F/fero%2C-fers%2C-t%C5%ADli%2C-latum%2C-ferre.html) e [Corriere, soccorso](https://dizionari.corriere.it/dizionario_latino/Italiano/S/soccorso.shtml).
4. **Misurare il progresso.** Ripetere i controlli sullo stesso campione dopo le correzioni. Per ogni nuova lettura registrare lemma, forma, tratti grammaticali, fonte e stato di revisione. Ricontrollare i rinvii indiretti dei passi quando una nuova forma rende ambiguo un abbinamento.

## Verifiche svolte e limiti

I controlli esistenti su dati, HTML e Swift sono passati. La prova nativa ha letto tutte le 10.076 schede latine e verificato 37 ricerche. Il confronto del database Mac con quello del progetto, la firma locale e la sintassi del progetto Xcode hanno dato esito positivo. La verifica WebKit ha superato 40 combinazioni di schermata, tema e larghezza, più l’apertura e la chiusura di *nessuno*. Il controllo precedente in `audit.py` riporta zero anomalie secondo i propri criteri. Non tratta la pertinenza semantica dei rinvii.

Le nuove prove Swift e JavaScript restituiscono gli stessi primi quattro risultati e le stesse priorità su 36 ricerche mirate, compresi gli errori descritti. Il test JavaScript dei preferiti usa un DOM simulato. Il rapporto interattivo è stato provato in WebKit a 320, 390 e 1.024 pixel. Manca l’SDK del simulatore iOS. Non sono state verificate le interazioni su un iPhone reale, VoiceOver o la correttezza linguistica di ogni scheda.

### Riproduzione

Dalla radice del progetto si possono rieseguire le prove in una nuova cartella temporanea.

```sh
work=$(mktemp -d)
python3 -B analisi/integrazione/controllo.py "$work"
node analisi/integrazione/prova.cjs
swiftc -module-cache-path "$work/cache" -swift-version 5 -parse-as-library App/Lessico.swift analisi/integrazione/Prova.swift -o "$work/prova"
"$work/prova"
```

Per ripetere anche il confronto esterno, aggiungere al comando Python `--ud /percorso/cartella` con i file `la_perseus-ud-train.conllu` e `la_perseus-ud-test.conllu` di [Universal Dependencies](https://github.com/UniversalDependencies/UD_Latin-Perseus). Lo script controlla gli identificativi Git dei due file. [indice.py](indice.py) ricostruisce la pagina con i sette CSV presenti nella propria cartella. I CSV sono destinati alla revisione e non alimentano l’app.

I riepiloghi UD sono elaborazioni dei dati di UD Latin Perseus, annotati da Giuseppe G. A. Celano e dagli [altri autori elencati nel progetto](https://github.com/UniversalDependencies/UD_Latin-Perseus#readme). Il confronto è aggregato per forma e categoria. Questi dati di analisi restano separati dal lessico distribuito, con licenza [CC BY-NC-SA 2.5](https://creativecommons.org/licenses/by-nc-sa/2.5/). Le altre fonti sono documentate nelle [note di Lessico](../../README.md) e nei [crediti del Wikizionario](../../fonti/wikizionario/README.md).
