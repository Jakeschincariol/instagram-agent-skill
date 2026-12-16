#!/usr/bin/env python3
"""
caption.py - controlla una caption di Instagram e mostra esattamente cosa si
vede nel feed prima del "... altro".

Instagram mostra circa 125 caratteri di caption nel feed e nasconde il resto
dietro un tocco. Quasi tutte le caption che non funzionano si perdono lì:
l'hook è alla terza frase, la prima riga è un saluto, oppure si apre con un
hashtag. Lo script stampa la finestra visibile in un riquadro, così la leggi
come la legge uno sconosciuto che scorre, poi fa i controlli che vale la pena
fare.

Il taglio a 125 caratteri è un'approssimazione: cambia con il telefono, la
dimensione del carattere e gli a capo. Meglio tenersi un margine. Si cambia
con --truncate.

Versione italiana: riconosce le call to action italiane (commenta PAROLA,
salva, scrivimi, condividi/tagga, prenota, link in bio, chiama, passa in
negozio, segui, rispondi a una domanda), tira fuori la parola chiave da
"Commenta ZAINO", e con --keywords cerca le parole chiave ignorando accenti,
apostrofi, desinenze e parolette in mezzo ("barbiere chieti" trova
"barbiere a Chieti").

Uso
  python3 caption.py caption.txt
  python3 caption.py caption.txt --keywords "barbiere chieti,taglio uomo"
  python3 caption.py - < caption.txt
  python3 caption.py caption.txt --json
"""

import argparse
import json
import re
import sys
import textwrap
import unicodedata

LIMIT = 2200             # limite massimo di Instagram per una caption.
TRUNCATE = 125           # più o meno dove il feed taglia con "... altro".
HASHTAG_LIMIT = 5        # tetto di Instagram per post o reel dal 18 dicembre 2025
                         # (prima era 30), annunciato dall'account @Creators:
                         # "using fewer (up to 5) more targeted hashtags,
                         # rather than many generic ones, can improve both your
                         # content's performance and people's experience".

HASHTAG_RE = re.compile(r"(?:^|\s)(#\w+)")
MENTION_RE = re.compile(r"(?:^|\s)(@[\w.]+)")
LINK_RE = re.compile(r"https?://\S+|\bwww\.\S+|\b[a-z0-9-]+\.(?:com|co|io|net|org|ai|app|it|eu)(?:/\S*)?\b",
                     re.IGNORECASE)
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27bf\u2190-\u21ff\ufe0f]")
CONCRETE_RE = re.compile(
    r"[€$]\s?\d|\b\d[\d,.:]*\b|(?<!^)(?<![.!?]\s)\b[A-ZÀ-Ý][a-zà-ÿ]{2,}\b"
    r"|(?i:\b(?:lunedì|martedì|mercoledì|giovedì|venerdì|sabato|domenica|gennaio|febbraio|marzo|"
    r"aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre|euro)\b)",
    re.MULTILINE)
GREETING_RE = re.compile(r"(?i)^\s*(?:ciao|salve|buongiorno|buonasera|ehi|hey|eccoci|bentornat[io]|benvenut[io])\b")

A = "['’]"
# Parola chiave: tutta maiuscola (ZAINO, TAGLIO) oppure tra virgolette.
KEYWORD = r"(?:[\"“«']\s*(?P<kwq>[\wÀ-ÿ]{2,})\s*[\"”»']|(?P<kw>(?-i:[A-ZÀ-Ý0-9]{3,}))\b)"
KEYWORD_ASK = re.compile(
    r"(?i)\b(?:commenta|commentate|scrivi|scrivete|scrivimi|scriveteci|scrivici|mandami|mandaci|lascia|lasciate)"
    r"(?:\s+(?:qui\s+)?(?:sotto|nei commenti|in dm|in direct|in privato|un commento con|la parola|anche solo))*"
    r"\s+" + KEYWORD)
DM_CONTEXT = re.compile(r"(?i)\b(?:dm|direct|privato|messaggio|whatsapp)\b")

ASKS = [
    (KEYWORD_ASK, "commenta una parola"),
    (re.compile(r"(?i)\b(?:scrivimi|scriveteci|scrivici|scrivetemi|contattami|contattaci|"
                r"manda(?:mi|ci) un (?:messaggio|dm|direct|vocale))\b"),
     "scrivimi in privato"),
    (re.compile(r"(?i)\bsalva(?:lo|la|telo|tela|tevi|ti)\b|\bsalva (?:questo|questa|il post|il reel|per dopo)\b"
                r"|\btienilo (?:salvato|da parte)\b"), "salva"),
    (re.compile(r"(?i)\bcondividi(?:lo|la|telo)?\b|\bcondividete(?:lo|la)?\b|\b(?:manda|gira)(?:lo|la) a\b"
                r"|\btagga(?:te)?\b"), "condividi o tagga"),
    (re.compile(r"(?i)(?<!chi )\bprenota(?:te|ti|telo)?\b|\bprenotazioni (?:aperte|online|su|al|in)\b"
                r"|\b(?:fissa|prendi|fissate|prendete) (?:un |l" + A + r")?appuntamento\b"), "prenota"),
    (re.compile(r"(?i)\blink in bio\b|\blink nella (?:mia |nostra )?bio\b|\blink (?:è )?nel profilo\b"),
     "link in bio"),
    (re.compile(r"(?i)\bchiama(?:ci|mi|te(?:ci)?)?\b|\btelefona(?:ci|mi|te(?:ci)?)?\b"), "chiama"),
    (re.compile(r"(?i)\b(?:vieni|venite|passa|passate)\s+(?:a trovarci|in negozio|in salone|da noi|a provare|a provarl[oa]|a prenotare)\b"
                r"|\b(?:ti|vi) aspettiamo\b"), "vieni in negozio"),
    (re.compile(r"(?i)\bseguimi\b|\bseguici\b|\bseguite(?:mi|ci)\b"), "segui"),
    (re.compile(r"(?i)\b(?:dimmi|ditemi|fammi sapere|fatemi sapere)\b|\bquale (?:scegli|preferisci|scegliete|preferite)\b"
                r"|\b(?:e )?(?:tu|voi) (?:cosa|quale|come|che)\b[^?\n]*\?"), "rispondi a una domanda"),
    (re.compile(r"(?i)\b(?:scorri|scorrete|sfoglia|sfogliate)\b|\bswipe\b"), "scorri"),
]

FILLER_TAGS = {"#viral", "#fyp", "#explore", "#explorepage", "#foryou", "#foryoupage",
               "#trending", "#instagood", "#love", "#follow", "#like4like", "#reels",
               "#reelsinstagram", "#viralreels", "#instadaily",
               "#virale", "#perte", "#neiperte", "#italia", "#instaitalia", "#instagramitalia",
               "#seguimi", "#seguiteci", "#mipiace", "#like", "#followme", "#reelsitalia",
               "#bellezza", "#passione", "#qualità"}

STOP = {"a", "di", "da", "in", "con", "su", "per", "il", "lo", "la", "i", "gli", "le",
        "un", "una", "uno", "e", "del", "della", "dei", "al", "alla", "nel", "nella"}


def norm(text):
    """minuscole, senza accenti, apostrofo = spazio."""
    t = unicodedata.normalize("NFD", text.lower().replace("’", "'").replace("'", " "))
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def stem(w):
    return w[:-1] if len(w) > 4 else w


def find_keyword(term, text):
    """La parola chiave c'è? Stesso ordine, desinenze libere, al massimo 3
    parolette in mezzo. Ritorna la posizione in caratteri o None."""
    want = [stem(w) for w in re.findall(r"\w+", norm(term)) if w not in STOP]
    if not want:
        return None
    toks = [(m.start(), stem(m.group(0))) for m in re.finditer(r"\w+", norm(text))]
    for i, (pos, tok) in enumerate(toks):
        if tok != want[0]:
            continue
        j, k, gap = i + 1, 1, 0
        while k < len(want) and j < len(toks) and gap <= 3:
            if toks[j][1] == want[k]:
                k, gap = k + 1, 0
            else:
                gap += 1
            j += 1
        if k == len(want):
            return pos
    return None


def find_asks(text):
    """Le call to action, una per tipo. Una richiesta già presa come
    "commenta PAROLA" non conta una seconda volta come "scrivimi"."""
    found, spans, keyword = [], [], None
    for pattern, name in ASKS:
        for m in pattern.finditer(text):
            if any(m.start() < e and s < m.end() for s, e in spans):
                continue
            if name == "commenta una parola":
                keyword = m.group("kw") or m.group("kwq")
                sentence = re.split(r"[.!?\n]", text[m.start():])[0]
                if DM_CONTEXT.search(sentence):
                    name = "parola chiave in privato"
            spans.append((m.start(), m.end()))
            if name not in found:
                found.append(name)
    return found, keyword


def visible_window(text, cut):
    """Cosa mostra il feed. Instagram taglia anche a metà parola, e così fa questo."""
    flat = text.strip()
    return flat if len(flat) <= cut else flat[:cut]


def render_box(window, truncated, out=sys.stdout, width=52):
    print("\n  COSA SI VEDE NEL FEED", file=out)
    print("  +" + "-" * (width + 2) + "+", file=out)
    lines = []
    for raw in window.split("\n"):
        lines.extend(textwrap.wrap(raw, width) or [""])
    for line in lines[:8]:
        print(f"  | {line:<{width}} |", file=out)
    tail = "... altro" if truncated else "(la caption si vede tutta)"
    print("  +" + "-" * (width + 2 - len(tail) - 2) + f" {tail} " + "+", file=out)


def analyse(text, cut=TRUNCATE, keywords=None):
    text = text.rstrip()
    stripped = text.strip()
    chars = len(stripped)
    lines = [l for l in stripped.split("\n")]
    first_line = lines[0].strip() if lines else ""
    tags = HASHTAG_RE.findall(stripped)
    mentions = MENTION_RE.findall(stripped)
    links = LINK_RE.findall(stripped)
    emoji = EMOJI_RE.findall(stripped)
    window = visible_window(stripped, cut)
    truncated = chars > cut
    asks, keyword = find_asks(stripped)
    filler = [t for t in tags if t.lower() in FILLER_TAGS]
    keywords = [k.strip() for k in (keywords or []) if k.strip()]

    checks = []

    def add(name, status, detail):
        checks.append({"check": name, "status": status, "detail": detail})

    add("LUNGHEZZA", "ERRORE" if chars > LIMIT else "OK",
        f"{chars} / {LIMIT} caratteri" + (f", {chars - LIMIT} oltre il limite"
                                          if chars > LIMIT else ""))

    if not first_line:
        add("PRIMA RIGA", "ERRORE", "la caption inizia con una riga vuota")
    elif first_line.startswith("#") or first_line.startswith("@"):
        add("PRIMA RIGA", "ERRORE",
            "inizia con un hashtag o una menzione, cioè spreca l'unico posto che vale una frase")
    elif GREETING_RE.search(first_line):
        add("PRIMA RIGA", "AVVISO",
            "inizia con un saluto. Nel feed si vede solo l'inizio: mettici la cosa interessante")
    elif len(first_line) > cut:
        add("PRIMA RIGA", "AVVISO",
            f"{len(first_line)} caratteri, quindi viene tagliata a {cut} a metà pensiero. "
            "Va bene se il taglio lascia la curiosità, male se taglia una subordinata")
    else:
        add("PRIMA RIGA", "OK", f"{len(first_line)} caratteri, si vede intera")

    add("HOOK CONCRETO", "OK" if CONCRETE_RE.search(window) else "AVVISO",
        f"{len(CONCRETE_RE.findall(window))} numeri, nomi o giorni nella parte visibile"
        + ("" if CONCRETE_RE.search(window) else " - niente di verificabile prima del tocco"))

    if len(tags) > HASHTAG_LIMIT:
        add("HASHTAG", "ERRORE", f"{len(tags)} hashtag, oltre il tetto di {HASHTAG_LIMIT}. "
                                 "Quelli dopo il quinto non contano e il blocco sembra vecchio")
    elif len(tags) == HASHTAG_LIMIT and filler:
        add("HASHTAG", "AVVISO", f"{len(tags)} hashtag, al tetto, e "
                                 f"{len(filler)} generici. Usa i cinque per l'argomento o il posto")
    elif filler:
        add("HASHTAG", "AVVISO", f"{len(tags)} hashtag, {len(filler)} generici "
                                 f"({', '.join(filler[:3])}). Non descrivono niente")
    else:
        add("HASHTAG", "OK", f"{len(tags)} hashtag" + (f": {' '.join(tags)}" if tags else ""))

    if not tags:
        add("POSIZIONE TAG", "OK", "nessun hashtag da sistemare")
    elif any(re.search(r"(?:^|\s)" + re.escape(t) + r"\b", window) for t in tags):
        add("POSIZIONE TAG", "AVVISO", "c'è un hashtag nella parte visibile: "
                                       "spazio del feed speso per un'etichetta")
    else:
        add("POSIZIONE TAG", "OK", "gli hashtag sono sotto il taglio")

    add("LINK", "AVVISO" if links else "OK",
        f"{len(links)} link nella caption, e nelle caption non si possono cliccare. "
        f"Mettilo in bio o mandalo in privato" if links else "nessun link morto nel testo")

    kw = f" (parola chiave: {keyword})" if keyword else ""
    if len(asks) == 1:
        add("UNA RICHIESTA", "OK", f"una call to action: {asks[0]}{kw}")
    elif not asks:
        add("UNA RICHIESTA", "AVVISO", "nessuna call to action. Decidi a cosa serve questo post")
    else:
        add("UNA RICHIESTA", "AVVISO", f"{len(asks)} richieste ({', '.join(asks)}){kw}. "
                                       "Due richieste valgono quanto nessuna")

    density = len(emoji) * 100 / max(chars, 1)
    add("EMOJI", "AVVISO" if density > 4 else "OK",
        f"{len(emoji)} emoji, {density:.1f} ogni 100 caratteri"
        + (" - sembra decorazione" if density > 4 else ""))

    if keywords:
        hits = {k: find_keyword(k, stripped) for k in keywords}
        found = [k for k, pos in hits.items() if pos is not None]
        missing = [k for k, pos in hits.items() if pos is None]
        in_window = [k for k in found if find_keyword(k, window) is not None]
        status = "OK" if not missing else ("AVVISO" if found else "ERRORE")
        add("PAROLE CHIAVE", status,
            f"{len(found)}/{len(keywords)} presenti"
            + (f", {len(in_window)} nella parte visibile" if found else "")
            + (f". Mancano: {', '.join(missing)}" if missing else ""))

    fails = sum(1 for c in checks if c["status"] == "ERRORE")
    warns = sum(1 for c in checks if c["status"] == "AVVISO")
    verdict = "CORREGGI" if fails else ("RIVEDI" if warns else "PRONTA")

    return {
        "characters": chars, "limit": LIMIT, "truncate_at": cut,
        "visible": window, "truncated": truncated,
        "first_line_chars": len(first_line),
        "hashtags": tags, "mentions": mentions, "links": links,
        "emoji": len(emoji), "asks": asks, "keyword": keyword,
        "checks": checks, "verdict": verdict,
    }


def render(a, out=sys.stdout):
    head = (f"CONTROLLO CAPTION  ·  {a['characters']} / {a['limit']} caratteri  ·  "
            f"{len(a['hashtags'])} hashtag  ·  {len(a['asks'])} richiest" + ("a" if len(a['asks']) == 1 else "e"))
    print("\n" + head, file=out)
    print("=" * max(len(head), 62), file=out)
    render_box(a["visible"], a["truncated"], out=out)
    print("", file=out)
    for c in a["checks"]:
        print(f"  {c['status']:<7} {c['check']:<14} {c['detail']}", file=out)
    print("-" * max(len(head), 62), file=out)
    print(f"  VERDETTO  {a['verdict']}\n", file=out)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Controlla una caption di Instagram.")
    ap.add_argument("input", nargs="?", default="-", help="file della caption, oppure - per stdin")
    ap.add_argument("--truncate", type=int, default=TRUNCATE,
                    help=f"caratteri mostrati prima di '... altro' (default {TRUNCATE})")
    ap.add_argument("--keywords", default="", help="parole chiave per cui vuoi essere trovato, separate da virgola")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
    a = analyse(raw, cut=args.truncate, keywords=args.keywords.split(","))
    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a)
    sys.exit(0 if a["verdict"] == "PRONTA" else 1)


if __name__ == "__main__":
    main()
