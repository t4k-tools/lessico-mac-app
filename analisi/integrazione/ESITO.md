# Lessico · Correzioni dopo l’integrazione dell’italiano

> Verifica storica precedente al completamento delle 569 lacune. Consulta i [risultati aggiornati](../primi-mille/README.md).

13 dicembre 2026 · [Rapporto iniziale](README.md) · [Guida](../../README.md)

L’archivio conserva 10.000 lemmi latini distinti e gli stessi 10.076 identificativi di scheda. Il confronto con la versione iniziale ha rilevato nove glosse modificate e nessuna variazione delle coppie identificativo e lemma. Le preferenze esistenti continuano a usare gli stessi riferimenti.

## Prove da ripetere sull’app e sul web

| Operazione | Risultato atteso |
|---|---|
| In latino apri *se* e tocca «si». Poi apri *si* e tocca «se». | Nel primo caso compare il pronome, nel secondo la congiunzione. Il nome della nota musicale e il pronome «se» hanno una spiegazione etimologica distinta, con una fonte propria. |
| Cerca in italiano *se*, *sé*, *si*, *sì*. | Le prime voci latine sono rispettivamente *si*, *se*, *se*, *ita*. L’ultima scheda italiana spiega il contesto della risposta affermativa. |
| Cerca *questore* e apri il collegamento italiano. | La ricerca trova *quaestor*. La scheda distingue il magistrato romano dall’uso moderno. Nessuna corrispondenza per «questeur». |
| Cerca *acero* o *bicchiere* in modalità italiana. | Il titolo si apre anche in assenza di una traduzione latina indicizzata. Un titolo presente solo in una locuzione non diventa un equivalente latino. |
| Cerca *citta*, *è*, *poiché*, *un po’* e *non  vult*. | Si trovano rispettivamente *urbs*, *sum*, *quoniam*, *aliquantum*, *nolo*. La ricerca ammette spazi ripetuti e non separabili. |
| Cerca *fac*, *fer*, *ait*, *aiunt*, *dicentem*, *affero* e *sese* in latino. | Si leggono le analisi in *facio*, *fero*, *aio*, *aio*, *dico* «dire», *adfero* e *se*. La lettura di *senatusque* è esplicita, senza tagliare automaticamente le parole che terminano in *-que*. |
| Sul web cerca *a*, mostra altre voci, apri la 41ª e torna dai preferiti. | Restano le 60 voci, la scheda aperta e la posizione di scorrimento. Rimuovendo un preferito viene aggiornato anche il segnalibro nella ricerca. |

Per gli omografi sono state consultate le voci Treccani [si pronome](https://www.treccani.it/vocabolario/si1/), [si nota musicale](https://www.treccani.it/vocabolario/si2/), [sì](https://www.treccani.it/vocabolario/si/), [se congiunzione](https://www.treccani.it/vocabolario/se2/), [se pronome](https://www.treccani.it/vocabolario/se3/) e [sé](https://www.treccani.it/vocabolario/se/). Per il latino si vedano [le risposte alle domande](https://dcc.dickinson.edu/grammar/latin/questions), [gli imperativi](https://dcc.dickinson.edu/tr/grammar/latin/peculiarities) e [i verbi difettivi](https://dcc.dickinson.edu/el/grammar/latin/defective-verbs). Ogni scheda redazionale conserva il proprio collegamento di approfondimento.

## Dati e verifiche

- La prova Swift sul database incluso in Lessico.app ha letto 10.076 schede, verificato le 37 ricerche di base, le prove mirate, le letture delle forme, i preferiti e la cronologia. Anche la prova ottimizzata sul database di progetto è terminata con successo. Il controllo della firma locale e della sintassi del progetto Xcode è riuscito.
- Il motore nativo ha trovato e aperto tutti i 7.177 titoli italiani. La prova web ha verificato la reperibilità degli stessi titoli. Di questi, 528 non avrebbero avuto alcun risultato cercando solo nelle traduzioni latine, altri 399 avrebbero dato solo prefissi. I titoli restano separati dai risultati latini.
- Le 36 ricerche di confronto hanno dato gli stessi primi quattro risultati e le stesse priorità su Swift e JavaScript. Le prove WebKit hanno coperto cinque ricerche, quattro larghezze e due temi, con controlli aggiuntivi sul titolo *bicchiere* e sul ritorno alla scheda aperta.
- La generazione rifiuta i passi malformati e duplicati. In lettura tre prove su file temporanei hanno mantenuto i testi validi di *careo*, *fero* e *nemo*, segnalando le omissioni. Anche un duplicato strutturalmente valido lascia intatto il primo passo.
- La ricompilazione Mac sostituisce il database a copia conclusa. Durante la prova una connessione in lettura aperta prima della sostituzione ha completato la transazione e il controllo di integrità. Il database incluso corrisponde a quello del progetto.

### Copertura del campione latino

Il [controllo](controllo.py) è stato ripetuto sugli stessi due file di UD Latin Perseus del rapporto iniziale. Il conteggio considera 23.952 occorrenze e comprende anche le ripetizioni.

| Risultato | Prima | Dopo |
|---|---:|---:|
| Forma con grafia del lemma annotato | 19.022 | 19.101 |
| Forma con altra grafia del lemma | 1.416 | 1.429 |
| Forma assente | 3.514 | 3.422 |
| Di cui verbi assenti | 2.120 | 2.063 |

Le 92 occorrenze recuperate misurano la reperibilità delle forme. L’interpretazione della frase richiede ancora una verifica del senso e della funzione grammaticale.

## Limiti

Per 569 traduzioni distinte manca ancora una scheda locale, per 3.064 sono disponibili i singoli componenti. L’ordine delle accezioni usa la categoria grammaticale quando il collegamento è diretto e non ci sono origini distinte da preservare. Una categoria compatibile può comunque includere significati estranei al contesto. Restano da verificare la copertura linguistica completa, VoiceOver e il comportamento su iPhone. L’ambiente di prova non dispone dell’SDK del simulatore iOS.
