# Lessico · Il primo migliaio e il dizionario italiano

13 dicembre 2026 · [Guida a Lessico](../../README.md) · [Situazione precedente](../integrazione/ESITO.md)

## Cosa provare

- Digita *consulo* in latino. In «Patrem consulo, familiae consulo» il passaggio dall’accusativo al dativo cambia il significato. L’esempio è accompagnato da una spiegazione nella scheda e da un approfondimento in **Grammatica**. Si veda [Allen e Greenough, dativo con verbi particolari](https://dcc.dickinson.edu/grammar/latin/dative-special-verbs).
- Cerca *desine* per risalire a *desino*, poi leggi «Flere desine!» e la traduzione «Smetti di piangere!». L’[infinito complementare](https://dcc.dickinson.edu/grammar/latin/complementary-infinitive) specifica l’azione da interrompere.
- Da *praesto* tocca *fornire*. Prova anche *nec → e non* e *tribunatus → tribunato*. Digita *bisognosi* per verificare la sostituzione del vecchio rinvio a se stesso.

## Verifica delle 569 traduzioni

[Apri l’elenco con la glossa iniziale e le voci aggiornate](traduzioni-569.csv). La prima colonna riproduce il dato precedente, compresi gli errori. Ogni riga riporta gli identificativi latini interessati e le traduzioni ora in uso.

| Esito sulla versione precedente | Numero |
|---|---:|
| La traduzione è rimasta e apre una definizione italiana diretta | 374 |
| La traduzione è stata riformulata nella voce latina | 195 |
| Traduzione conservata senza collegamento | 0 |

Il totale delle schede italiane passa da 7.177 a 7.659. Le 482 aggiunte includono anche i termini introdotti dalle correzioni. Su 10.444 traduzioni distinte, 7.387 hanno una scheda diretta. Altre 3.057 espressioni mostrano le parole riconosciute singolarmente. Questo secondo gruppo richiede ancora lavoro sulle locuzioni.

Le 157 origini vuote e i 1.030 rinvii iniziali che cominciavano con «vedi» sono stati trattati con spiegazioni redazionali o con le informazioni sulla parola di base. Tutte le schede hanno una nota sull’origine. Alcune descrivono soltanto come si forma una parola o indicano che l’etimo è incerto. Le fonti e le modalità di attribuzione sono indicate nella [documentazione dell’italiano](../../fonti/wikizionario/README.md).

## Esempi e reggenze

[Consulta le 1.038 schede in ordine di frequenza](esempi.csv). La posizione viene assegnata alla prima occorrenza della grafia normalizzata ordinando le schede per frequenza decrescente, poi per identificativo. Per le prime 1.000 grafie si includono tutti gli omografi presenti, anche quando il singolo omografo è meno frequente. Il CSV riporta il primo esempio di ogni scheda con la forma latina, la resa italiana, il commento e i titoli degli approfondimenti.

Tutte le 1.038 schede comprendono una frase tradotta e commentata. Le 326 voci verbali del gruppo hanno almeno una nota mirata, talvolta condivisa con altri verbi che ammettono una costruzione analoga. Si possono confrontare [due accusativi](https://dcc.dickinson.edu/grammar/latin/double-accusatives), [dativo di separazione](https://dcc.dickinson.edu/grammar/latin/dative-separation) e [proposizioni di risultato](https://dcc.dickinson.edu/grammar/latin/substantive-clauses-result).

Nell’intero archivio le schede con esempi tradotti passano da 770 a 1.430. Le 918 frasi distinte possono servire più voci con parole evidenziate diverse. I nuovi testi sono esempi didattici di Lessico. Gli estratti d’autore con riferimento e glossario rimangono separati.

## Limiti

La corrispondenza tra le forme, l’indice e i testi è verificata automaticamente. La scelta del senso adatto al contesto e l’etimologia dei singoli omografi richiedono ancora revisione linguistica. Restano 8.646 schede latine con un passo e un glossario senza traduzione integrale. L’SDK del simulatore iOS è assente, quindi le prove native sono state svolte su macOS.

## Esito delle prove

La verifica Python ha controllato le relazioni e la corrispondenza tra SQLite, CSV e pagina web. I test JavaScript sono passati, compresi i nuovi percorsi *praesto*, *nec*, *consulo* e *desine*. Il confronto fra Swift e JavaScript ha dato lo stesso esito sulle 36 ricerche mirate. WebKit ha superato 40 combinazioni di ricerca, larghezza e tema.

Una prova nativa intermedia ha segnalato un errore di lettura dell’archivio mentre era in corso una nuova compilazione. Sulla versione finale il test Swift ha letto le 10.076 schede latine e verificato le 37 ricerche di base, i preferiti e la cronologia. Una verifica separata ha aperto i 7.659 titoli italiani. I controlli di integrità, corrispondenza del database con quello incluso nell’app e firma locale sono riusciti. Per utilizzare i nuovi dati è consigliato chiudere e riaprire l’app se era già avviata.
