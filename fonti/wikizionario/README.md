# Dizionario italiano di Lessico

[estratto.json](estratto.json) contiene testi dei contributori del [Wikizionario italiano](https://it.wiktionary.org/) adattati il 13 dicembre 2026. L’estratto e i testi adattati sono distribuiti con licenza [Creative Commons Attribuzione – Condividi allo stesso modo 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Ogni campo `url` rimanda alla pagina di origine, la cui cronologia identifica i contributori. Le pagine online possono essere cambiate dopo l’estrazione. [Condizioni del Wikizionario](https://it.wiktionary.org/wiki/Aiuto:Copyright).

La base è [italian-wiktionary-parser](https://github.com/snizio/italian-wiktionary-parser), estrazione di aprile 2024, file `it-dictionary.gz`, blob Git `a1bf3e913880c9a2f37a7f0c9214c4a76540cbcd`. Riferimento bibliografico di Cristiano Ciaccio, Alessio Miaschi e Felice Dell’Orletta, [Evaluating Lexical Proficiency in Neural Language Models](https://aclanthology.org/2025.acl-long.64/), ACL 2025.

Per le lacune è stata usata anche l’estrazione del Wikizionario italiano di [Kaikki e Wiktextract](https://kaikki.org/itwiktionary/index.html), settembre 2026, [archivio Lexema](https://github.com/povlabs/lexema-data/tree/main/source), file `it-78385b62.jsonl.gz`. Le impronte attese di entrambi gli archivi sono in [italiano.py](../../strumenti/italiano.py).

Sono state selezionate le parole collegate alle traduzioni, espanse le sigle delle categorie grammaticali, rimossi marcatori e campi incompleti, mantenuto al massimo un esempio per accezione e ordinate le definizioni delle forme flesse dopo gli altri significati. Le note etimologiche possono includere più origini per gli omografi. La selezione automatica richiede revisione.

La normale compilazione usa il file incluso. Per ripetere l’estrazione, con il database latino già generato e i due archivi disponibili, eseguire dalla radice del progetto

```sh
python3 -B strumenti/italiano.py /percorso/it-dictionary.gz /percorso/it-78385b62.jsonl.gz
python3 -B strumenti/genera.py
python3 -B strumenti/verifica.py
```

La scheda di *nessuno* è redatta separatamente in [italiano.json](../../dati/italiano.json) con rimandi al [Nuovo De Mauro](https://dizionario.internazionale.it/parola/nessuno) e al [Vocabolario Treccani](https://www.treccani.it/vocabolario/nessuno/). Gli esempi sono originali di Lessico.

## Integrazioni per i primi mille lemmi

[integrazioni.json](integrazioni.json) è un secondo estratto selettivo dei due archivi descritti sopra. Contiene le schede italiane aggiuntive e le note di origine recuperate per le forme derivate. Il campo URL della scheda e il collegamento accanto all’origine identificano le pagine dei contributori del [Wikizionario italiano](https://it.wiktionary.org/). Per il testo adattato valgono i crediti e la [licenza CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Le integrazioni conservano una selezione congelata e si caricano anche senza gli archivi compressi originali. Il comando di estrazione precedente rigenera solo il primo estratto.

Il file [integrazioni-it.txt](../../dati/integrazioni-it.txt) contiene le definizioni redazionali. Ogni riga riporta titolo, codice della parte del discorso e spiegazione, poi origine ed esempio facoltativi. Le barre verticali separano i campi. I codici sono s per sostantivo, a per aggettivo, v per verbo, l per locuzione, p per nome proprio, i per interiezione e r per avverbio. Il collegamento a Treccani è un approfondimento esterno.

[origini.txt](../../dati/origini.txt) applica le correzioni redazionali per ultime. Ogni riga associa il titolo esatto e una nota separati da una barra verticale. Per un participio o una voce derivata la nota può documentare il rapporto con la base. Per gli etimi incerti sono state conservate le cautele, come per [lastra](https://www.treccani.it/vocabolario/lastra/), [tonto](https://www.treccani.it/vocabolario/tonto/) e [sperperare](https://www.treccani.it/vocabolario/sperperare/). Il dato di copertura misura la presenza di una spiegazione, senza certificare tutte le derivazioni.
