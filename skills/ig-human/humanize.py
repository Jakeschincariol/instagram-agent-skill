#!/usr/bin/env python3
"""
humanize.py - toglie da una bozza italiana l'impronta della macchina.

Tre passaggi, in quest'ordine:

  1. INVISIBILI   cancella o normalizza i caratteri che una tastiera non
                  produce: zero-width joiner, word joiner, trattini morbidi,
                  BOM, caratteri tag Unicode, spazi indivisibili e stretti.
                  Sopravvivono al copia-incolla e sono la traccia più meccanica
                  di un testo generato.
  2. TIPOGRAFIA   trattino lungo -> virgola, trattino medio -> trattino,
                  virgolette curve -> dritte, puntini -> tre punti,
                  pallino -> trattino.
  3. LESSICO      sostituisce le frasi fatte di slop.json con parole semplici,
                  conservando le maiuscole e senza toccare gli URL. Le voci con
                  "scope": "sentence" cancellano la frase intera (per le esche
                  tipo "Seguimi per altri contenuti!"), quelle con
                  "scope": "clause" cancellano fino alla prima virgola.

Le strutture (terne, "non solo X ma anche Y", "Il risultato?", muri di
hashtag) vengono SEGNALATE, mai riscritte: cambiare la forma di una frase
richiede giudizio, quindi è lavoro del modello, non di una regex.

Uso
  python3 humanize.py bozza.txt
  python3 humanize.py bozza.txt --report
  python3 humanize.py - --report < bozza.txt
  python3 humanize.py bozza.txt --json
  python3 humanize.py bozza.txt -o pulito.txt
"""

import argparse
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
LEX = os.path.join(HERE, "slop.json")

URL_RE = re.compile(r"https?://\S+|www\.\S+|\S+@\S+\.\S+")
SENT_RE = re.compile(r"[^.!?\n]+[.!?]*")
LOWER = "a-zà-öø-ÿ"
UPPER = "A-ZÀ-ÖØ-Þ"


def load_lexicon(path=LEX):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def phrase_regex(entry):
    """Regex per una voce del lessico.

    - gli spazi diventano \\s+ (un a capo nel mezzo non salva la frase fatta);
    - l'apostrofo accetta sia ' sia ’;
    - il confine di parola \\b si mette solo dove la voce inizia o finisce con
      una lettera (\"cosa aspetti?\" finisce con un punto di domanda);
    - scope "sentence": cancella dalla voce alla fine della frase, più una
      secondaria con "se" subito prima ("Se ti è piaciuto, seguimi per...");
    - scope "clause": cancella dalla voce alla prima virgola, solo se c'è.
    """
    find = entry["find"]
    body = re.escape(find)
    body = re.sub(r"(?:\\ )+", r"\\s+", body)
    body = body.replace("'", "['’]")
    pre = r"\b" if find[0].isalnum() else ""
    post = r"\b" if find[-1].isalnum() else ""
    core = pre + body + post
    scope = entry.get("scope")
    if scope == "sentence":
        # lead: la congiunzione che la legava alla frase prima ("...appuntamento
        # e non lasciarti sfuggire..."); la toglie anche lei, se serve.
        core = (r"(?P<lead>[ \t]*[,;:]?[ \t]*\b(?:e|ed|ma|o|quindi|allora|poi)\s+)?"
                r"(?:\b(?:e\s+)?se\s+[^.!?\n,]{0,40},\s*)?" + core
                + r"[^.!?\n]*(?P<end>[.!?]*)(?P<ws>[ \t]*)")
    elif scope == "clause":
        core = core + r"[^,.!?\n]{0,60},[ \t]*"
    elif not entry.get("replace"):
        # Una cancellazione a inizio frase si porta via anche la punteggiatura
        # che la seguiva: "Ciao ragazzi! Oggi..." -> "Oggi...".
        core = core + r"(?P<tail>[ \t]*[,:;!]+)?"
    return re.compile(core, re.IGNORECASE)


def _cp(spec):
    """'U+200B' -> 0x200b;  'U+E0000-U+E007F' -> (inizio, fine)."""
    if "-" in spec:
        a, b = spec.split("-")
        return (int(a[2:], 16), int(b[2:], 16))
    return int(spec[2:], 16)


def protect_urls(text):
    """Sostituisce gli URL con segnaposto, così nessun passaggio li riscrive."""
    found = []

    def stash(m):
        found.append(m.group(0))
        return f"\x00URL{len(found) - 1}\x00"

    return URL_RE.sub(stash, text), found


def restore_urls(text, found):
    for i, url in enumerate(found):
        text = text.replace(f"\x00URL{i}\x00", url)
    return text


def pass_invisible(text, lex):
    """Cancella o trasforma in spazio i caratteri invisibili. Ritorna (testo, trovati)."""
    hits = []
    for entry in lex["invisible"]:
        cp = _cp(entry["cp"])
        if isinstance(cp, tuple):
            pattern = "[" + re.escape(chr(cp[0])) + "-" + re.escape(chr(cp[1])) + "]"
        else:
            pattern = re.escape(chr(cp))
        n = len(re.findall(pattern, text))
        if n:
            hits.append({"name": entry["cp"] + " " + entry["name"], "count": n,
                         "action": entry["action"]})
            text = re.sub(pattern, "" if entry["action"] == "delete" else " ", text)
    # Ogni altro carattere Cf (formato) è invisibile per definizione.
    stray = [c for c in text if unicodedata.category(c) == "Cf"]
    if stray:
        hits.append({"name": "altri caratteri di formato invisibili", "count": len(stray),
                     "action": "delete"})
        text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return text, hits


def pass_typographic(text, lex):
    hits = []
    for entry in lex["typographic"]:
        ch = entry["from"]
        n = text.count(ch)
        if not n:
            continue
        hits.append({"name": f"{ch} {entry['name']}", "count": n,
                     "to": entry["to"].strip() or "(spazio)"})
        if ch == "—":
            # " parola — parola " e "parola—parola" diventano virgola + spazio.
            text = re.sub(r"\s*—\s*", ", ", text)
        elif ch == "–":
            text = re.sub(r"\s*–\s*(?=\d)", "-", text)      # 5–10 -> 5-10
            text = re.sub(r"\s+–\s+", ", ", text)            # usato come lineetta
            text = text.replace("–", "-")
        else:
            text = text.replace(ch, entry["to"])
    # Una virgola inserita prima di altra punteggiatura si legge male.
    text = re.sub(r",\s*([,.;:!?])", r"\1", text)
    text = re.sub(r",\s*\n", "\n", text)
    return text, hits


def _match_case(src, repl):
    if not repl:
        return repl
    if src.isupper() and len(src) > 1:
        return repl.upper()
    if src[0].isupper():
        return repl[0].upper() + repl[1:]
    return repl


def _at_sentence_start(m):
    before = m.string[:m.start()].rstrip(" \t")
    return not before or before[-1] in ".!?\n"


def _replacement(m, entry):
    """Cosa mettere al posto di una voce trovata."""
    scope = entry.get("scope")
    if scope == "sentence":
        if _at_sentence_start(m):
            return entry["replace"]
        # Tolta la coda di una frase: chiudi quello che resta.
        return (m.group("end") or ".") + (" " if m.group("ws") else "")
    if scope == "clause":
        return entry["replace"]
    if not entry["replace"]:
        tail = m.group("tail") or ""
        return "" if _at_sentence_start(m) else tail.strip(" \t")
    return _match_case(m.group(0), entry["replace"])


def pass_lexical(text, lex):
    """Sostituisce parole e frasi fatte. Prima le più lunghe, così le frasi vincono."""
    hits = []
    entries = sorted(lex["phrases"] + lex["words"],
                     key=lambda e: len(e["find"]), reverse=True)
    for entry in entries:
        pattern = phrase_regex(entry)
        found = pattern.findall(text)
        if not found:
            continue
        hits.append({"find": entry["find"], "replace": entry["replace"] or "(cancellato)",
                     "count": len(found), "family": entry["family"],
                     "scope": entry.get("scope", "parola")})
        text = pattern.sub(lambda m, e=entry: _replacement(m, e), text)
    # Pulizia dopo le cancellazioni: togliere una frase intera lascia
    # punteggiatura orfana ("barba. ." o una riga che inizia con una virgola),
    # e si legge peggio dello slop.
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"(?m)^[ \t]*(?:[,.;:!]+[ \t]*)+", "", text)
    text = re.sub(r"(?m)^[ \t](?=\S)", "", text)       # uno spazio lasciato da una
                                                      # cancellazione. I rientri più
                                                      # profondi sono voluti.
    text = re.sub(r"[ \t]+([,.;:!?])", r"\1", text)
    text = re.sub(r",\s*([,.;:!?])", r"\1", text)
    text = text.replace("...", "\x00ELL\x00")          # protegge i veri puntini
    text = re.sub(r"\.\s*\.+", ".", text)
    text = re.sub(r"([!?])\s*\.", r"\1", text)
    text = text.replace("\x00ELL\x00", "...")
    text = re.sub(r"(?m)^[ \t]+$", "", text)
    text = re.sub(r"(?m)[ \t]+$", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Un trattino lungo diventato virgola, seguito da un connettivo, lascia una
    # frase incollata ("è importante, quindi, è la prova"). Meglio un punto.
    text = re.sub(r",\s*(quindi|però|così|comunque|alla fine)\s*,\s*",
                  lambda m: ". " + m.group(1)[0].upper() + m.group(1)[1:] + ", ", text)
    return text, hits


def scan_structures(text, lex):
    flags = []
    for s in lex["structures"]:
        try:
            pattern = re.compile(s["regex"], re.MULTILINE)
        except re.error:
            continue
        found = pattern.findall(text)
        if found:
            flags.append({"id": s["id"], "name": s["name"], "count": len(found), "fix": s["fix"]})
    # Anche la lunghezza uniforme delle frasi è una struttura.
    lens = [len(s.split()) for s in SENT_RE.findall(text) if len(s.split()) > 2]
    if len(lens) >= 4:
        mean = sum(lens) / len(lens)
        var = sum((n - mean) ** 2 for n in lens) / len(lens)
        cv = (var ** 0.5) / mean if mean else 0
        if cv < 0.35:
            flags.append({
                "id": "lunghezza-uniforme",
                "name": f"Frasi tutte della stessa lunghezza (variazione {cv:.2f})",
                "count": len(lens),
                "fix": "Spezza una frase a metà. Lasciane correre un'altra. Le macchine scrivono pari.",
            })
    return flags


def restore_capitals(original, text):
    """Cancellare un'apertura lascia la parola dopo in minuscolo.

    Si corregge solo per chi le frasi le inizia con la maiuscola: uno stile
    tutto minuscolo è una scelta, non un difetto, e sovrascriverlo sarebbe
    proprio il tipo di cosa che questo script deve evitare.
    """
    starts = re.findall(rf"(?:^|[.!?]\s+|\n)\s*([{UPPER}{LOWER}])", original)
    if not starts or sum(1 for c in starts if c.isupper()) * 2 < len(starts):
        return text
    return re.sub(rf"(?:^|(?<=[.!?] )|(?<=[.!?]\n)|(?<=\n))\s*([{LOWER}])",
                  lambda m: m.group(0)[:-1] + m.group(1).upper(), text)


def humanize(text, lex):
    raw_for_case = text
    text, urls = protect_urls(text)
    text, inv = pass_invisible(text, lex)
    text, typo = pass_typographic(text, lex)
    text, lexi = pass_lexical(text, lex)
    text = restore_capitals(raw_for_case, text)
    text = restore_urls(text, urls)
    return text.strip() + "\n", {
        "invisible": inv,
        "typographic": typo,
        "lexical": lexi,
        "structures": scan_structures(text, lex),
    }


def render_report(report, out=sys.stderr):
    def head(title):
        print(f"\n{title}\n" + "-" * len(title), file=out)

    total = sum(h["count"] for h in report["invisible"]) \
        + sum(h["count"] for h in report["typographic"]) \
        + sum(h["count"] for h in report["lexical"])

    head("REPORT HUMANIZE")
    print(f"{total} tracce della macchina rimosse, "
          f"{len(report['structures'])} strutture segnalate da riscrivere", file=out)

    if report["invisible"]:
        head("1. CARATTERI INVISIBILI")
        for h in report["invisible"]:
            print(f"  {h['count']:>3}x  {h['name']}  -> {h['action']}", file=out)
    if report["typographic"]:
        head("2. TIPOGRAFIA")
        for h in report["typographic"]:
            print(f"  {h['count']:>3}x  {h['name']}  -> {h['to']}", file=out)
    if report["lexical"]:
        head("3. LESSICO DA AI")
        for h in report["lexical"]:
            extra = "  (frase intera)" if h["scope"] == "sentence" else (
                "  (fino alla virgola)" if h["scope"] == "clause" else "")
            print(f"  {h['count']:>3}x  {h['find']}  -> {h['replace']}{extra}   [{h['family']}]",
                  file=out)
    if report["structures"]:
        head("4. STRUTTURE  (non corrette in automatico: riscrivile tu)")
        for h in report["structures"]:
            print(f"  {h['count']:>3}x  {h['name']}\n        {h['fix']}", file=out)
    if not any(report.values()):
        head("PULITO")
        print("  Niente da togliere.", file=out)
    print("", file=out)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Toglie da una bozza l'impronta della macchina.")
    ap.add_argument("input", nargs="?", default="-", help="file, oppure - per stdin")
    ap.add_argument("-o", "--out", help="scrive il testo pulito qui invece che su stdout")
    ap.add_argument("--report", action="store_true", help="stampa cosa è cambiato, su stderr")
    ap.add_argument("--json", action="store_true", help="emette {text, report} come JSON")
    ap.add_argument("--lexicon", default=LEX, help="percorso di slop.json")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
    lex = load_lexicon(args.lexicon)
    clean, report = humanize(raw, lex)

    if args.json:
        print(json.dumps({"text": clean, "report": report}, indent=2, ensure_ascii=False))
        return
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(clean)
        print(f"scritto {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(clean)
    if args.report:
        render_report(report)


if __name__ == "__main__":
    main()
