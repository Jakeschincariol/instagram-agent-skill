#!/usr/bin/env python3
"""
beats.py - trasforma lo script di un Reel in una scaletta con i tempi, prima
di registrarlo.

Stima quanto ci vuole a dire ogni riga, le mette in fila con i timecode e
segnala le quattro cose che uccidono un Reel al montaggio: un hook che va
oltre i tre secondi, una battuta abbastanza lunga da far andare via chi
guarda, una serie di righe senza niente di concreto, e una durata totale che
non corrisponde a quella che volevi.

Come stima la durata (versione italiana): a SILLABE, non a parole.
L'originale inglese usava 165 parole al minuto, ma le parole italiane sono
più lunghe (circa 2 sillabe l'una) e i numeri si dicono in lettere: "200"
è una parola scritta e quattro sillabe dette. Il default di 6,0 sillabe al
secondo viene da tests/calibra_durata.py: 26 frasi inglesi dell'originale
con la loro traduzione, assumendo che la stessa frase duri uguale nelle due
lingue. È una conversione, non una misura di voci vere.

Misura la tua: registrati mentre leggi uno script, cronometra, poi
  python3 beats.py script.txt --calibra 42
ti dice le tue sillabe al secondo, da passare poi con --sps.

Uso
  python3 beats.py script.txt
  python3 beats.py script.txt --target 30
  python3 beats.py script.txt --sps 6.5 --target 45
  python3 beats.py - < script.txt
  python3 beats.py script.txt --json
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sillabe  # noqa: E402

DEFAULT_SPS = 6.0        # sillabe al secondo, vedi tests/calibra_durata.py
WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9€$%'’-]+")
SENT_RE = re.compile(r"[^.!?]+[.!?]*")
CONCRETE_RE = re.compile(
    r"[€$]\s?\d|\b\d[\d,.:]*\b|\beuro\b|(?<!^)\b[A-ZÀ-Ý][a-zà-ÿ]{2,}\b"
    r"|\b(?:due|tre|quattro|cinque|sette|otto|nove|dieci|venti|trenta|cento|mille|mila"
    r"|lunedì|martedì|mercoledì|giovedì|venerdì|sabato|domenica)\b",
    re.MULTILINE | re.IGNORECASE)
STOPWORDS = {
    "il", "lo", "la", "i", "gli", "le", "un", "uno", "una", "e", "ed", "o", "ma",
    "se", "di", "a", "da", "in", "con", "su", "per", "tra", "fra", "che", "chi",
    "questo", "questa", "quello", "quella", "è", "sono", "era", "ho", "hai", "ha",
    "abbiamo", "non", "no", "si", "sì", "mi", "ti", "ci", "vi", "ne", "io", "tu",
    "noi", "voi", "lui", "lei", "loro", "del", "della", "dei", "delle", "al",
    "alla", "ai", "alle", "nel", "nella", "più", "poi", "così", "come", "anche",
    "tutto", "tutti", "fa", "fai", "fare", "c'è", "l'ho", "po'",
}

HOOK_WINDOW = 3.0        # secondi. Oltre, il pollice ha già deciso.
MAX_BEAT = 4.0           # secondi sulla stessa idea senza che cambi niente a schermo.
ABSTRACT_RUN = 3         # battute di fila senza niente di verificabile.


def words(text):
    return WORD_RE.findall(re.sub(r"(?<=\d)[.,](?=\d{3}\b)", "", text))


def seconds(text, sps):
    return sillabe.count(text) / sps


def tc(secs):
    m, s = divmod(secs, 60)
    return f"{int(m)}:{s:04.1f}"


def split_beats(raw, sps):
    """Una riga è una battuta, a meno che non sia troppo lunga per esserlo."""
    beats = []
    for line in [l.strip() for l in raw.splitlines()]:
        if not line:
            continue
        if seconds(line, sps) <= MAX_BEAT * 1.5:
            beats.append(line)
            continue
        # Paragrafo lungo: lo spezza a fine frase, così i tempi hanno senso.
        parts = [p.strip() for p in SENT_RE.findall(line) if p.strip()]
        buf = ""
        for part in parts:
            candidate = (buf + " " + part).strip()
            if buf and seconds(candidate, sps) > MAX_BEAT:
                beats.append(buf)
                buf = part
            else:
                buf = candidate
        if buf:
            beats.append(buf)
    return beats


def analyse(raw, sps=DEFAULT_SPS, target=None):
    beats = split_beats(raw, sps)
    if not beats:
        return None

    rows, clock = [], 0.0
    for i, text in enumerate(beats):
        syl = sillabe.count(text)
        dur = syl / sps
        rows.append({
            "n": i + 1,
            "start": round(clock, 2),
            "dur": round(dur, 2),
            "words": len(words(text)),
            "syllables": syl,
            "text": text,
            "concrete": len(CONCRETE_RE.findall(text)),
            "label": "",
            "flags": [],
        })
        clock += dur
    total = clock

    # Le posizioni su cui si costruisce davvero un Reel.
    for r in rows:
        if r["n"] == 1 or r["start"] + r["dur"] <= HOOK_WINDOW:
            r["label"] = "HOOK"
    rows[-1]["label"] = "CTA" if rows[-1]["label"] != "HOOK" else "HOOK/CTA"
    half = total / 2
    for r in rows:
        if not r["label"] and r["start"] <= half < r["start"] + r["dur"]:
            r["label"] = "META'"

    notes = []
    if rows[0]["dur"] > HOOK_WINDOW:
        rows[0]["flags"].append(f"l'hook dura {rows[0]['dur']:.1f}s, oltre i {HOOK_WINDOW:.0f}s")
        notes.append(f"La battuta 1 richiede {rows[0]['dur']:.1f}s ({rows[0]['syllables']} sillabe). "
                     f"Portala a {int(HOOK_WINDOW * sps)} sillabe o meno, altrimenti l'hook "
                     "arriva quando la decisione è già presa.")
    if rows[0]["concrete"] == 0:
        notes.append("La battuta 1 non ha un numero né un nome. Gli hook senza niente di "
                     "verificabile sono quelli che vengono scrollati.")

    for r in rows:
        if r["dur"] > MAX_BEAT:
            r["flags"].append(f"{r['dur']:.1f}s su una sola battuta")
    long_beats = [r["n"] for r in rows if r["dur"] > MAX_BEAT]
    if long_beats:
        notes.append(f"Battute {', '.join(map(str, long_beats))} oltre i {MAX_BEAT:.0f}s. "
                     "Spezza la riga o cambia qualcosa a schermo nel mezzo. "
                     "Un'inquadratura ferma è il punto in cui la gente se ne va.")

    run, start = 0, None
    for r in rows:
        if r["concrete"] == 0:
            run += 1
            start = start if start is not None else r["n"]
            if run == ABSTRACT_RUN:
                notes.append(f"Le battute {start}-{r['n']} non hanno niente di concreto. "
                             "Metti un numero, un nome o un prezzo in una di queste.")
        else:
            run, start = 0, None

    # L'ultima riga riporta alla prima?
    # In italiano la stessa parola cambia desinenza (appuntamenti/appuntamento):
    # si confrontano le radici, cioè le prime lettere senza la vocale finale.
    def stem(w):
        return w[:max(4, len(w) - 2)] if len(w) > 5 else w
    first = {stem(w.lower()): w for w in words(rows[0]["text"]) if w.lower() not in STOPWORDS}
    last = {stem(w.lower()) for w in words(rows[-1]["text"]) if w.lower() not in STOPWORDS}
    loop = sorted(first[k] for k in first.keys() & last)
    if loop:
        notes.append(f"Loop: l'ultima battuta ripete \"{', '.join(loop[:3])}\" dall'hook. "
                     "Le seconde visualizzazioni sono copertura gratis.")
    else:
        notes.append("Niente loop. L'ultima battuta non ha parole in comune con l'hook, quindi "
                     "il video finisce piatto. Riprendere una parola della battuta 1 è il "
                     "replay più economico che ci sia.")

    if target:
        delta = total - target
        if abs(delta) <= target * 0.1:
            notes.append(f"Durata in linea ({total:.1f}s su {target:.0f}s).")
        elif delta > 0:
            notes.append(f"{delta:.1f}s oltre l'obiettivo. Taglia circa {int(delta * sps)} sillabe "
                         f"(~{int(delta * sps / 2)} parole).")
        else:
            notes.append(f"{-delta:.1f}s sotto l'obiettivo. Aggiungi circa {int(-delta * sps / 2)} "
                         "parole oppure giralo corto. Di solito corto è meglio.")

    return {
        "sps": sps, "target": target,
        "total_seconds": round(total, 2),
        "total_words": sum(r["words"] for r in rows),
        "total_syllables": sum(r["syllables"] for r in rows),
        "beats": rows,
        "notes": notes,
    }


def render(a, out=sys.stdout):
    head = (f"SCALETTA  ·  {a['total_words']} parole, {a['total_syllables']} sillabe  ·  "
            f"~{a['total_seconds']:.1f}s a {a['sps']:g} sillabe/s"
            + (f"  ·  obiettivo {a['target']:.0f}s" if a["target"] else ""))
    print("\n" + head, file=out)
    print("=" * max(len(head), 72), file=out)
    for r in a["beats"]:
        label = f"{r['label']:<8}" if r["label"] else " " * 8
        print(f"  {tc(r['start'])}  {r['dur']:4.1f}s  {label}{r['text']}", file=out)
        for f in r["flags"]:
            print(f"  {'':>6}  {'':>5}  {'':<8}^ {f}", file=out)
    print("-" * max(len(head), 72), file=out)
    for n in a["notes"]:
        print(f"  - {n}", file=out)
    print("", file=out)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Trasforma lo script di un Reel in una scaletta con i tempi.")
    ap.add_argument("input", nargs="?", default="-", help="file dello script, oppure - per stdin")
    ap.add_argument("--sps", type=float, default=DEFAULT_SPS,
                    help=f"sillabe al secondo (default {DEFAULT_SPS})")
    ap.add_argument("--target", type=float, help="durata obiettivo in secondi")
    ap.add_argument("--calibra", type=float, metavar="SECONDI",
                    help="hai cronometrato questo script: calcola le tue sillabe al secondo")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
    if args.calibra:
        syl = sillabe.count(raw)
        mine = syl / args.calibra
        print(f"{syl} sillabe in {args.calibra:g}s = {mine:.2f} sillabe al secondo.\n"
              f"Da ora usa:  python3 beats.py script.txt --sps {mine:.1f}")
        sys.exit(0)
    a = analyse(raw, sps=args.sps, target=args.target)
    if not a:
        print("script vuoto", file=sys.stderr)
        sys.exit(2)
    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a)
    sys.exit(0)


if __name__ == "__main__":
    main()
