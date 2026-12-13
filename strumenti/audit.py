"""Diagnostica di Lessico in sola lettura. Passare --csv per scrivere il dettaglio su stdout."""
import argparse
import csv
import json
import re
import sqlite3
import sys
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from genera import key
from didattica import load_passages


def analyse(db):
    script = Path(__file__).resolve().parents[1] / 'analisi/prova-web.cjs'
    web = json.loads(subprocess.check_output(['node', str(script), '--audit']))
    primary = dict(db.execute('SELECT id,prima_it FROM voci'))
    entries = {}
    italian, latin = defaultdict(set), defaultdict(set)
    forms = defaultdict(dict)
    for k, lemma, gloss, freq, local, norm, raw in db.execute(
        'SELECT id,lemma,italiano,frequenza,glossa_locale,chiave,contenuto '
        'FROM voci JOIN schede ON voce=id ORDER BY id'
    ):
        entries[k] = (lemma, gloss, freq, local, norm, json.loads(raw))
    for language, word, kind, k, text in db.execute('SELECT * FROM indice ORDER BY lingua,chiave,tipo,voce'):
        if language == 'la' or kind == 0:
            (latin if language == 'la' else italian)[word].add(k)
        if language == 'la' and kind == 1:
            forms[k][word] = text

    spellings=defaultdict(set)
    for k,t in db.execute("SELECT voce,testo FROM indice WHERE lingua='it'"):
        spellings[k].add(t.lower().replace("’","'"))
    records = []
    def add(code, text, k, evidence):
        records.append((code, text, k, entries[k][0], entries[k][2], evidence))

    samples = {'examples': {}, 'grammar': {}}
    for k, (lemma, gloss, freq, local, norm, card) in entries.items():
        labels = defaultdict(list)
        for t in card['sections']:
            for row in t['rows']:
                for field, number in [('singular', 'sg.'), ('plural', 'pl.')]:
                    if row[field] != '—':
                        labels[key(row[field])].append(f"{t['title']} / {row['label']} {number}")
        if card.get('infinitive'):
            labels[key(card['infinitive'])].append('Infinito presente')
        for word, readings in card.get('additional', {}).items():
            labels[word].extend(readings)
        if norm in labels and len(labels[norm]) != web['analyses'].get(k, 0):
            add('R1' if len(labels[norm]) > 1 else 'R1s', lemma, k, ' | '.join(labels[norm]))
        for word, text in forms[k].items():
            if word not in labels:
                add('R2', text, k, 'Indice senza lettura strutturata')
        for area in samples:
            for item in card[area]:
                if item['latin']:
                    samples[area].setdefault(item['latin'], k)
        for example in card['examples']:
            if card['sections'] and key(example['focus']) not in labels:
                add('D1', example['focus'], k, example['latin'])
        expected = next((e for e in card['examples'] if key(e['focus']) == norm), None)
        if expected and norm in labels and web['firstExamples'].get(k) != expected['italian']:
            add('R1e', lemma, k, 'Esempio atteso in apertura · ' + expected['italian'])

    for k, passage in load_passages().items():
        candidates = latin[key(passage['focus'])]
        expected = sorted({entries[c][0] for c in candidates-{k}}) if not passage['direct'] else []
        if k not in candidates or entries[k][-1].get('passageAlternatives',[]) != expected:
            add('D2', passage['focus'], k, ' / '.join(sorted(candidates)) + ' | ' + passage['author'])

    # Le glosse esatte sono ordinate per provenienza, prima accezione, frequenza e ID.
    for term, ids in italian.items():
        if len(ids) < 2:
            continue
        def order(k):
            _, _, freq, local, _, _ = entries[k]
            return (term not in spellings[k], -local, primary[k] != term, -freq, k)
        native = sorted(ids, key=order)
        shown = web['order'].get(term, [])
        if native != shown:
            add('R3' if native[:1] != shown[:1] else 'R3s', term, native[0],
                'App ' + ', '.join(native) + ' | HTML ' + ', '.join(shown))

    for area, sentences in samples.items():
        for sentence, k in sentences.items():
            missing = sorted({w for w in re.findall(r'[^\W\d_]+', sentence) if key(w) not in latin})
            if missing:
                add('D3g' if area == 'grammar' else 'D3e', ', '.join(missing), k, sentence)

    records.sort(key=lambda r: (r[0], -r[4], r[2], r[1]))
    return records, samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', action='store_true')
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1] / 'dati/dizionario.sqlite'
    db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
    try:
        records, samples = analyse(db)
    finally:
        db.close()
    if args.csv:
        writer = csv.writer(sys.stdout, lineterminator='\n')
        writer.writerow(['codice', 'ricerca_o_parole', 'id', 'lemma', 'frequenza_lemma', 'evidenza'])
        writer.writerows(records)
    else:
        for code, n in sorted(Counter(r[0] for r in records).items()):
            print(code, n, 'righe', len({r[2] for r in records if r[0] == code}), 'ID distinti')
        print('Frasi distinte per sezione', {k: len(v) for k, v in samples.items()})
        print('Righe di verifica, con sovrapposizioni', len(records))


if __name__ == '__main__':
    main()
