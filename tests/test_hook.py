#!/usr/bin/env python3
"""
Test di ig-reel (hookscore.py, hooks.json, beats.py, sillabe.py).

  (a) hookscore.py: gli hook scarsi prendono meno di quelli buoni.
      Si riporta l'AUC come fa l'autore originale: la probabilità che un
      hook buono preso a caso batta uno scarso (0.50 = moneta, 1.00 = perfetto).
      Si confronta anche con lo script originale inglese sullo stesso corpus.
  (b) hooks.json: ogni esempio e ogni variante parlata viene riconosciuta
      come il suo formato, seguendo classify_order.
  (c) beats.py / sillabe.py: conteggio sillabe e durata.

Uso:  python tests/test_hook.py
"""
import json
import os
import re
import statistics
import subprocess
import sys

from _util import ROOT, Checker, auc, load_corpus, load_skill_module

hs = load_skill_module("ig-reel", "hookscore")
bt = load_skill_module("ig-reel", "beats")
sil = load_skill_module("ig-reel", "sillabe")


def original_scores(hooks):
    """Punteggi dello script originale inglese (dalla storia git), se c'è."""
    try:
        src = subprocess.run(["git", "show", "f408778:skills/ig-reel/hookscore.py"],
                             cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                             check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    ns = {"__name__": "hookscore_originale"}
    exec(compile(src, "hookscore_originale.py", "exec"), ns)
    return [ns["run"](h)[1] for h in hooks]


def main():
    data = load_corpus("hook.json")
    good, bad = data["buoni"], data["scarsi"]

    c = Checker("ig-reel: hookscore.py sul corpus (20 buoni, 10 scarsi)")
    gs = [hs.run(h)[1] for h in good]
    bs = [hs.run(h)[1] for h in bad]
    a = auc(gs, bs)
    med = statistics.median(gs)
    below = sum(1 for b in bs if b < med)
    print(f"  AUC buoni vs scarsi:            {a:.2f}")
    print(f"  scarsi sotto la mediana buoni:  {below}/{len(bs)}  (mediana buoni {med:.1f})")
    print(f"  media buoni {statistics.mean(gs):.1f}, media scarsi {statistics.mean(bs):.1f}")
    orig = original_scores(good + bad)
    if orig:
        oa = auc(orig[:len(good)], orig[len(good):])
        print(f"  stesso corpus, script originale inglese: AUC {oa:.2f}")
    c.check(a >= 0.80, f"AUC troppo bassa: {a:.2f}")
    c.check(statistics.mean(gs) > statistics.mean(bs), "la media dei buoni non supera quella degli scarsi")

    for h in ["Ciao ragazzi, oggi vi parlo di barba.", "Oggi vi parlo di prenotazioni.",
              "In questo video vi mostro la sfumatura."]:
        c.check(hs.run(h)[2] == "SCARTA", f"non scartato subito: {h!r}")
    ref = hs.run("Abbiamo venduto 200 zaini in 3 giorni senza fare pubblicità")
    print(f"  hook di riferimento (zaini): {ref[1]:.1f} {ref[2]}, STAKES {ref[0]['STAKES'][0]:.0f}")
    c.check(ref[1] >= 70, f"hook di riferimento sotto 70: {ref[1]:.1f}")

    print("\n  buoni più bassi / scarsi più alti:")
    for s, h in sorted(zip(gs, good))[:3]:
        print(f"    buono  {s:5.1f}  {h}")
    for s, h in sorted(zip(bs, bad), reverse=True)[:3]:
        print(f"    scarso {s:5.1f}  {h}")
    ok1 = c.summary()

    # (b) Formati.
    c2 = Checker("ig-reel: riconoscimento dei 26 formati (hooks.json)")
    hooks = json.load(open(os.path.join(ROOT, "skills", "ig-reel", "hooks.json"), encoding="utf-8"))
    by_id = {h["id"]: h for h in hooks["hooks"]}
    order = [(i, re.compile(by_id[i]["match"], re.IGNORECASE)) for i in hooks["classify_order"]]

    def classify(text):
        for i, rx in order:
            if rx.search(text):
                return i
        return None

    c2.check(len(by_id) == 26, f"i formati non sono 26: {len(by_id)}")
    for h in hooks["hooks"]:
        for field in ("template", "example", "on_screen", "best_for", "trap", "match"):
            c2.check(bool(h.get(field)), f"formato {h['id']}: manca {field}")
        c2.check(len(h["on_screen"].split()) <= 6, f"formato {h['id']}: testo a schermo oltre 6 parole")
        c2.check(classify(h["example"]) == h["id"],
                 f"formato {h['id']}: esempio classificato come {classify(h['example'])}")
    var = load_corpus("hook_formati.json")["varianti"]
    right = 0
    for v in var:
        got = classify(v["testo"])
        right += got == v["id"]
        c2.check(got == v["id"], f"variante del formato {v['id']} classificata come {got}: {v['testo']!r}")
    print(f"  varianti parlate riconosciute: {right}/{len(var)}")
    ok2 = c2.summary()

    # (c) Sillabe e durata.
    c3 = Checker("ig-reel: sillabe e durata (sillabe.py, beats.py)")
    for word, n in [("prenotazione", 5), ("barbiere", 3), ("sfumatura", 4), ("piede", 2),
                    ("paese", 3), ("figlio", 2), ("giorni", 2), ("scienza", 2), ("quando", 2),
                    ("aiuola", 3), ("ciao", 2)]:
        c3.check(sil.count(word) == n, f"{word}: {sil.count(word)} sillabe invece di {n}")
    for num, spelled in [("200", "duecento"), ("21", "ventuno"), ("38", "trentotto"),
                         ("2.000", "duemila"), ("1.500", "millecinquecento"), ("9:30", "nove e trenta")]:
        c3.check(sil.spell_number(num) == spelled, f"{num} -> {sil.spell_number(num)}")
    a1 = bt.analyse("Ho perso 600 euro a ottobre.\nEcco perché.", sps=6.0)
    c3.check(abs(a1["total_seconds"] - a1["total_syllables"] / 6.0) < 0.01, "durata != sillabe / sps")
    long_hook = bt.analyse("Volevo raccontarvi oggi la storia di come abbiamo deciso di rinnovare completamente il nostro salone.\nFine.")
    c3.check(any("oltre i 3s" in f for f in long_hook["beats"][0]["flags"]), "hook lungo non segnalato")
    loop = bt.analyse("Gli appuntamenti saltati mi costavano 600 euro.\nScrivimi APPUNTAMENTO.")
    c3.check(any(n.startswith("Loop") for n in loop["notes"]), "loop non riconosciuto tra singolare e plurale")
    ok3 = c3.summary()
    return ok1 and ok2 and ok3


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
