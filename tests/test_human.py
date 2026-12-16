#!/usr/bin/env python3
"""
Test di ig-human (humanize.py + detect.py) sul corpus italiano.

  (1) il lessico intercetta i casi che la versione inglese mancava;
  (2) humanize.py toglie le frasi fatte senza rompere il testo;
  (3) su ogni testo "da AI", humanize.py alza il punteggio di detect.py;
  (4) la riscrittura a mano prende più della versione solo ripulita
      (lo script toglie le parole, non scrive al posto tuo).

Uso:  python tests/test_human.py
"""
import statistics
import sys

from _util import Checker, load_corpus, load_skill_module

hz = load_skill_module("ig-human", "humanize")
dt = load_skill_module("ig-human", "detect")
LEX = hz.load_lexicon()


def score(text):
    return dt.run(text, LEX)[1]


def slop_hits(text):
    return int(dt.check_slop(text, LEX)[1].split()[0])


def structure_ids(text):
    return {f["id"] for f in hz.scan_structures(text, LEX)}


def main():
    c = Checker("ig-human: lessico e strutture")

    # (1) I casi verificati sulla versione originale.
    for phrase in ["In un mondo sempre più frenetico, il tempo vola.",
                   "Curare la pelle è fondamentale.",
                   "Seguimi per altri contenuti!",
                   "Tagga un amico che deve tagliarsi i capelli.",
                   "Un servizio a 360 gradi.",
                   "È il nostro valore aggiunto.",
                   "La cura fa la differenza.",
                   "Ciao ragazzi, oggi parliamo di barba.",
                   "In questo video vi mostro la sfumatura.",
                   "Salva questo post per dopo."]:
        c.check(slop_hits(phrase) > 0, f"lessico non vede: {phrase!r}")

    for text, sid in [
        ("Non solo taglio, ma anche barba e trattamenti.", "non-solo"),
        ("Non è solo un taglio, è un rito.", "non-e-x-e-y"),
        ("Non si tratta di capelli. Si tratta di te.", "non-e-x-e-y"),
        ("Il risultato? Clienti felici.", "domanda-retorica"),
        ("Abbiamo lavorato tanto.\nIl segreto?\nLa costanza.", "domanda-retorica"),
        ("Ciao ragazzi, oggi vi mostro la sfumatura.", "preambolo-video"),
        ("✂️ Taglio\n🧔 Barba\n💈 Shampoo", "elenco-emoji"),
        ("Siamo veloci, precisi e professionali.", "terna"),
        ("Tagga un amico che ne ha bisogno", "esca-follow"),
        ("Bel taglio. Che ne pensate?", "esca-commenti"),
        ("Non lasciarti sfuggire lo sconto!", "pressione-promo"),
        ("Il caffè è molto più di una semplice bevanda.", "piu-di-un-semplice"),
        ("#barbiere #chieti #barba #taglio #fade #uomo", "muro-hashtag"),
    ]:
        c.check(sid in structure_ids(text), f"struttura {sid} non vista in {text!r}")

    # Falsi positivi: frasi normali che non devono far scattare nulla.
    for text in ["Sabato apro alle 9 e chiudo alle 13.",
                 "Il taglio costa 15 euro, la barba 10.",
                 "Non è venuto nessuno, ma alle 11 è arrivato Marco.",
                 "Ho tagliato i capelli a mio padre."]:
        c.check(not structure_ids(text) and slop_hits(text) == 0,
                f"falso positivo su {text!r}: {structure_ids(text)}")

    # (2) humanize.py: cosa esce davvero.
    for src, must_not, must in [
        ("In un mondo sempre più frenetico, curarsi è fondamentale.", ["mondo", "fondamentale"], ["Oggi"]),
        ("Ciao ragazzi! Oggi parliamo di barba.", ["Ciao", "!"], ["Oggi parliamo di barba."]),
        ("Taglio fresco per Luca. Seguimi per altri contenuti come questo!", ["Seguimi", "come questo"], ["Taglio fresco per Luca."]),
        ("Se ti è piaciuto, tagga un amico che ha bisogno di un taglio. Ci vediamo sabato.", ["tagga", "piaciuto"], ["Ci vediamo sabato."]),
        ("In un mondo sempre più attento all’immagine, la barba conta.", ["mondo"], ["La barba conta."]),
        ("Un servizio a 360 gradi, dal taglio alla barba.", ["360"], ["Un servizio"]),
        ("Info su www.esempio.it/fondamentale", [], ["www.esempio.it/fondamentale"]),
        ("Prenota ora e non lasciarti sfuggire questa occasione!", ["sfuggire", " e"], ["Prenota ora!"]),
        ("Grazie alle tecniche all'avanguardia, garantiamo un bel taglio.", ["avanguardia"], ["tecniche, garantiamo"]),
        ("La nostra passione e dedizione fanno la differenza.", ["passione", "differenza"], ["La nostra cura e pazienza contano."]),
    ]:
        out = hz.humanize(src, LEX)[0].strip()
        ok = all(x not in out for x in must_not) and all(x in out for x in must)
        c.check(ok, f"humanize({src!r}) -> {out!r}")

    ok1 = c.summary()

    # (3)-(4) Il corpus.
    c2 = Checker("ig-human: corpus 10 testi da AI")
    data = load_corpus("testi_ai.json")["testi"]
    rows = []
    for t in data:
        before = score(t["ai"])
        cleaned = hz.humanize(t["ai"], LEX)[0]
        after = score(cleaned)
        hand = score(t["umano"])
        rows.append((t["id"], before, after, hand))
        c2.check(after > before, f"{t['id']}: humanize non alza il punteggio ({before:.1f} -> {after:.1f})")
        c2.check(hand > after, f"{t['id']}: la riscrittura a mano non batte la pulizia automatica "
                               f"({after:.1f} vs {hand:.1f})")
        voice_ai = dt.check_voice(t["ai"], LEX)[0]
        voice_hand = dt.check_voice(t["umano"], LEX)[0]
        c2.check(voice_hand > voice_ai, f"{t['id']}: VOICE non premia la versione umana "
                                        f"({voice_ai:.1f} vs {voice_hand:.1f})")

    print(f"\n  {'testo':<16}{'AI':>7}{'pulito':>9}{'a mano':>9}")
    for rid, b, a, h in rows:
        print(f"  {rid:<16}{b:7.1f}{a:9.1f}{h:9.1f}")
    mb, ma, mh = (statistics.mean(r[i] for r in rows) for i in (1, 2, 3))
    print(f"  {'media':<16}{mb:7.1f}{ma:9.1f}{mh:9.1f}")
    print(f"  verdetti a mano: " + ", ".join(dt.run(t['umano'], LEX)[2] for t in data))
    ok2 = c2.summary()
    return ok1 and ok2


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
