#!/usr/bin/env python3
"""
Calibrazione della velocità di lettura italiana per beats.py.

L'originale stima la durata a parole: 165 parole al minuto, in inglese.
Per l'italiano quella stima non regge: le parole sono più lunghe. Qui si
ricava una velocità in SILLABE al secondo così:

  1. si prendono i 26 esempi inglesi di hooks.json e la loro traduzione
     fedele (tests/corpus/calibrazione_durata.json);
  2. la durata di ogni frase inglese si calcola come la calcolava
     l'originale (parole / 165 al minuto);
  3. ipotesi: la stessa frase detta in italiano dura lo stesso tempo;
  4. sillabe italiane totali / secondi totali = sillabe al secondo.

Il risultato è il valore di default di beats.py (arrotondato). Non è una
misura di voci vere: è la conversione dell'ipotesi dell'originale.
Ognuno può misurare la propria con  beats.py script.txt --calibra SECONDI.

Uso:  python tests/calibra_durata.py
"""
import re
import statistics

from _util import load_corpus, load_skill_module

sil = load_skill_module("ig-reel", "sillabe")
EN_WORD = re.compile(r"[A-Za-z0-9$%'’-]+")


def en_words(text):
    return EN_WORD.findall(re.sub(r"(?<=\d),(?=\d)", "", text))


def main():
    pairs = load_corpus("calibrazione_durata.json")["coppie"]
    en_secs = [len(en_words(p["en"])) / (165 / 60) for p in pairs]
    it_syll = [sil.count(p["it"]) for p in pairs]
    it_words = [len(sil.tokens(p["it"])) for p in pairs]
    sps = sum(it_syll) / sum(en_secs)
    per_pair = [s / t for s, t in zip(it_syll, en_secs)]
    naive = [w / (165 / 60) for w in it_words]

    print("Calibrazione durata (26 coppie inglese/italiano)")
    print("=" * 48)
    print(f"  parole inglesi totali        {sum(len(en_words(p['en'])) for p in pairs)}")
    print(f"  parole italiane totali       {sum(it_words)}  (numeri scritti in lettere)")
    print(f"  sillabe italiane totali      {sum(it_syll)}")
    print(f"  sillabe per parola (it)      {sum(it_syll) / sum(it_words):.2f}")
    print(f"  secondi stimati (en, 165 wpm) {sum(en_secs):.1f}")
    print(f"  -> sillabe al secondo        {sps:.2f}")
    print(f"     per frase: mediana {statistics.median(per_pair):.2f}, "
          f"min {min(per_pair):.2f}, max {max(per_pair):.2f}")
    print(f"  equivalente in parole/minuto {sum(it_words) / sum(en_secs) * 60:.0f} (sul set)")
    err = statistics.mean(abs(n - t) / t for n, t in zip(naive, en_secs)) * 100
    print(f"  errore medio se si usassero 165 parole/min sull'italiano: {err:.0f}%")
    return sps


if __name__ == "__main__":
    main()
