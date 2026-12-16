#!/usr/bin/env python3
"""
Test di ig-caption (caption.py) sulle call to action italiane.

  - ogni caption del corpus: le richieste trovate sono esattamente quelle
    attese (né una in più né una in meno) e la parola chiave è quella giusta;
  - le parole chiave di --keywords vengono trovate o no come previsto
    (accenti, desinenze e parolette in mezzo);
  - casi singoli per ogni tipo di CTA.

Uso:  python tests/test_caption.py
"""
import sys

from _util import Checker, load_corpus, load_skill_module

cp = load_skill_module("ig-caption", "caption")


def main():
    c = Checker("ig-caption: call to action e parole chiave")
    data = load_corpus("caption.json")["caption"]
    exact = 0
    for t in data:
        asks, kw = cp.find_asks(t["testo"])
        ok = sorted(asks) == sorted(t["richieste"]) and kw == t["parola"]
        exact += ok
        c.check(ok, f"{t['id']}: trovate {asks} parola {kw!r}, attese {t['richieste']} parola {t['parola']!r}")
        for term, expected in t["keywords"].items():
            got = cp.find_keyword(term, t["testo"]) is not None
            c.check(got == expected, f"{t['id']}: parola chiave {term!r} trovata={got}, attesa={expected}")
    print(f"  caption con richieste e parola chiave esatte: {exact}/{len(data)}")

    singles = [
        ("Commenta ZAINO e ti mando la lista.", "commenta una parola", "ZAINO"),
        ("Commentate TAGLIO qui sotto.", "commenta una parola", "TAGLIO"),
        ("Scrivimi PIEGA in direct.", "parola chiave in privato", "PIEGA"),
        ("Salvatelo per dopo.", "salva", None),
        ("Salva questo post prima di andare dal barbiere.", "salva", None),
        ("Scrivimi su WhatsApp.", "scrivimi in privato", None),
        ("Mandami un messaggio e ti dico il prezzo.", "scrivimi in privato", None),
        ("Condividilo con tuo fratello.", "condividi o tagga", None),
        ("Prenota adesso, mancano due posti.", "prenota", None),
        ("Prenotazioni aperte per dicembre.", "prenota", None),
        ("Trovi il listino al link in bio.", "link in bio", None),
        ("Chiamaci allo 0871 000000.", "chiama", None),
        ("Passa in salone per una prova ciocca.", "vieni in negozio", None),
        ("Quale scegli, la uno o la due?", "rispondi a una domanda", None),
    ]
    for text, name, kw in singles:
        asks, got_kw = cp.find_asks(text)
        c.check(asks == [name] and got_kw == kw, f"{text!r}: {asks} {got_kw!r}")
    for text in ["Chi prenota entro domenica paga meno.", "Ti mando la lista in privato.",
                 "Il taglio costa 15 euro.", "Ho salvato la barba di mio padre."]:
        c.check(cp.find_asks(text)[0] == [], f"richiesta trovata dove non c'è: {text!r} {cp.find_asks(text)[0]}")

    # Verdetti di insieme su due casi tipici.
    a = cp.analyse(data[0]["testo"])
    c.check(a["verdict"] == "PRONTA", f"zaini: verdetto {a['verdict']}")
    a = cp.analyse(data[-1]["testo"])
    checks = {x["check"]: x["status"] for x in a["checks"]}
    c.check(checks["PRIMA RIGA"] == "AVVISO", "saluto in prima riga non segnalato")
    c.check(checks["HASHTAG"] == "ERRORE", "6 hashtag non segnalati")
    return c.summary()


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
