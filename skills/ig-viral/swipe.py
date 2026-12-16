#!/usr/bin/env python3
"""
swipe.py - ordina i reel che hai raccolto in base a quanto hanno battuto il
proprio account, dà un nome al formato di hook usato e scrive lo swipe file.

Lo scopo dello script è una correzione sola: le visualizzazioni da sole non
sono una prova. Un account da 2.000.000 di follower che fa 400.000
visualizzazioni ha avuto una giornata tranquilla. Uno da 4.000 follower che fa
400.000 visualizzazioni ha trovato qualcosa. Qui si ordina sul multiplo rispetto
al riferimento dell'account stesso, che è l'unica versione di "è diventato
virale" da cui si impara qualcosa da copiare.

L'input è un file separato da tabulazioni che riempi mentre guardi, un reel per
riga, con una riga di intestazione che nomina le colonne (in inglese o in
italiano: views/visualizzazioni, median/mediana, followers/follower):

    account      followers   median   views    hook
    @unbarbiere  4800        1100     41200    nessuno te lo dice ma la sfumatura dura tre settimane

`median` è il numero tipico di visualizzazioni recenti di quell'account ed è il
riferimento migliore. Se hai solo `followers`, togli median e lo script lo dice.
`hook` è la prima frase del reel, detta o a schermo, con le loro parole.

I formati sono quelli di ig-reel/hooks.json, con regex costruite sull'italiano
parlato: gli hook in inglese di solito restano "non classificato".

Uso
  python3 swipe.py raccolti.tsv
  python3 swipe.py raccolti.tsv --out ~/.claude/instagram/swipe.md
  python3 swipe.py raccolti.tsv --json
"""

import argparse
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS = os.path.join(HERE, "..", "ig-reel", "hooks.json")
WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9€$%'’-]+")

try:                                              # facoltativo: valuta anche gli hook
    sys.path.insert(0, os.path.join(HERE, "..", "ig-reel"))
    from hookscore import run as score_hook       # noqa: E402
    from sillabe import count as count_syllables  # noqa: E402
except Exception:                                 # ig-viral copiata da sola
    score_hook = None
    count_syllables = None

# Le colonne si possono chiamare anche in italiano.
COLUMN_ALIASES = {"visualizzazioni": "views", "views": "views", "mediana": "median",
                  "median": "median", "follower": "followers", "followers": "followers",
                  "account": "account", "hook": "hook", "durata": "length",
                  "length": "length", "cta": "cta", "a schermo": "on-screen"}


def load_formulas(path):
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None
    by_id = {h["id"]: h for h in d["hooks"]}
    order = d.get("classify_order") or sorted(by_id)
    return [(by_id[i]["id"], by_id[i]["name"],
             re.compile(by_id[i]["match"], re.IGNORECASE)) for i in order if i in by_id]


def classify(hook, formulas):
    if not formulas:
        return None, "non classificato"
    for fid, name, pattern in formulas:
        if pattern.search(hook):
            return fid, name
    return None, "non classificato"


def read_rows(path):
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    lines = [l for l in raw.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    if not lines:
        return []
    head = [COLUMN_ALIASES.get(c.strip().lower(), c.strip().lower()) for c in lines[0].split("\t")]
    if "views" in head and "hook" in head:
        cols, body = head, lines[1:]
    else:
        cols, body = ["account", "followers", "views", "hook"], lines
    rows = []
    for line in body:
        cells = line.split("\t")
        if len(cells) < len(cols):
            cells += [""] * (len(cols) - len(cells))
        r = dict(zip(cols, [c.strip() for c in cells]))
        try:
            r["views"] = int(re.sub(r"[^\d]", "", r.get("views", "")) or 0)
        except ValueError:
            continue
        for k in ("followers", "median"):
            digits = re.sub(r"[^\d]", "", r.get(k, "") or "")
            r[k] = int(digits) if digits else None
        if r["views"] and r.get("hook"):
            rows.append(r)
    return rows


def analyse(rows, formulas):
    used_median = any(r.get("median") for r in rows)
    for r in rows:
        base = r.get("median") or r.get("followers") or 0
        r["baseline"] = base
        r["outlier"] = round(r["views"] / base, 2) if base else None
        r["formula_id"], r["formula"] = classify(r["hook"], formulas)
        r["words"] = len(WORD_RE.findall(r["hook"]))
        r["syllables"] = count_syllables(r["hook"]) if count_syllables else None
        if score_hook:
            _, overall, verdict, _ = score_hook(r["hook"])
            r["hook_score"], r["hook_verdict"] = round(overall, 1), verdict
        else:
            r["hook_score"], r["hook_verdict"] = None, None
    ranked = sorted(rows, key=lambda r: -(r["outlier"] or 0))
    third = max(1, len(ranked) // 3)
    top, bottom = ranked[:third], ranked[-third:]

    def med(items, key):
        vals = [i[key] for i in items if i.get(key) is not None]
        return round(statistics.median(vals), 1) if vals else None

    counts = {}
    for r in top:
        counts[r["formula"]] = counts.get(r["formula"], 0) + 1
    return {
        "baseline": "mediana dell'account" if used_median else "numero di follower",
        "n": len(ranked),
        "accounts": len({r.get("account", "") for r in ranked}),
        "reels": ranked,
        "top_formulas": sorted(counts.items(), key=lambda kv: -kv[1]),
        "top_hook_score": med(top, "hook_score"),
        "bottom_hook_score": med(bottom, "hook_score"),
        "top_words": med(top, "words"),
        "bottom_words": med(bottom, "words"),
        "top_syllables": med(top, "syllables"),
        "bottom_syllables": med(bottom, "syllables"),
        "unclassified": sum(1 for r in ranked if r["formula"] == "non classificato"),
    }


def render(a, out=sys.stdout):
    head = (f"SWIPE FILE  ·  {a['n']} reel  ·  {a['accounts']} account  ·  "
            f"riferimento: {a['baseline']}")
    print("\n" + head, file=out)
    print("=" * max(len(head), 78), file=out)
    for r in a["reels"]:
        mult = f"{r['outlier']:.1f}x" if r["outlier"] else "   ?"
        score = f"{r['hook_score']:.0f}" if r["hook_score"] is not None else " -"
        fid = f"#{r['formula_id']:<2}" if r["formula_id"] else "-  "
        print(f"  {mult:>7}  hook {score:>3}  {fid} {r['formula'][:22]:<22} "
              f"{r.get('account', '')[:16]:<16} {format(r['views'], ',').replace(',', '.'):>9}", file=out)
        print(f"           \"{r['hook'][:96]}\"", file=out)
    print("-" * max(len(head), 78), file=out)
    print("COSA FUNZIONA IN QUESTO GRUPPO", file=out)
    if a["top_formulas"]:
        print("  terzo più alto per outlier:  "
              + ", ".join(f"{n} x{c}" for n, c in a["top_formulas"][:4]), file=out)
    if a["top_hook_score"] is not None:
        print(f"  punteggio hook mediano:      alto {a['top_hook_score']:.0f}  "
              f"contro basso {a['bottom_hook_score']:.0f}", file=out)
    if a.get("top_syllables") is not None:
        print(f"  durata hook mediana:         alto {a['top_syllables']} sillabe  "
              f"contro basso {a['bottom_syllables']} sillabe", file=out)
    else:
        print(f"  durata hook mediana:         alto {a['top_words']} parole  "
              f"contro basso {a['bottom_words']} parole", file=out)
    print(f"  non classificati:            {a['unclassified']} su {a['n']}. Leggili a mano: "
          "è lì che si nasconde un formato che ancora non hai.", file=out)
    print("\n  Un gruppo raccolto a mano è un indizio, non una prova. Dodici reel non dicono "
          "niente;\n  quaranta su sei account dicono qualcosa. Raccogline altri prima di "
          "crederci.\n", file=out)


def to_markdown(a):
    lines = ["# Swipe file", "",
             f"{a['n']} reel da {a['accounts']} account. "
             f"Ordinati per multiplo sulla {a['baseline']}.", ""]
    for r in a["reels"]:
        mult = f"{r['outlier']:.1f}x" if r["outlier"] else "?"
        lines += [f"## {mult}  {r['formula']}  ({r.get('account', '')})",
                  f"- visualizzazioni: {r['views']:,}  riferimento: {r['baseline']:,}".replace(",", "."),
                  f"- punteggio hook: {r['hook_score']}  parole: {r['words']}  sillabe: {r['syllables']}",
                  f"- hook: \"{r['hook']}\"", ""]
    return "\n".join(lines) + "\n"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Ordina i reel raccolti per multiplo di outlier.")
    ap.add_argument("input", nargs="?", default="-", help="file TSV, oppure - per stdin")
    ap.add_argument("--hooks", default=HOOKS, help="percorso di ig-reel/hooks.json")
    ap.add_argument("--out", help="scrive anche lo swipe file in markdown qui")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    rows = read_rows(args.input)
    if not rows:
        print("nessuna riga utilizzabile. Serve un file separato da tabulazioni con almeno visualizzazioni (views) e hook.",
              file=sys.stderr)
        sys.exit(2)
    formulas = load_formulas(args.hooks)
    a = analyse(rows, formulas)
    if not formulas:
        print("nota: hooks.json non trovato, formati senza nome. Passa --hooks.", file=sys.stderr)
    if score_hook is None:
        print("nota: hookscore.py non importabile, punteggi degli hook saltati.", file=sys.stderr)

    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a)
    if args.out:
        path = os.path.expanduser(args.out)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(to_markdown(a))
        print(f"scritto {path}", file=sys.stderr)


if __name__ == "__main__":
    main()
