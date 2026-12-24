#!/usr/bin/env python3
"""
hookscore_tr.py - Turkish language knowledge for hookscore.py.

Same five checks, same thresholds and same combining formula as English. Only
what counts as a word, a number, a stake, an opener and an address differs.
The calibration figures in hookscore.py were measured on English hooks and say
nothing about Turkish.

Numbers are normalised before scoring, so "beş bin dolar", "5000 dolar",
"5.000 $" and "$5000" reach the checks as the same thing. Length is counted as
spoken ("5000" is two words, "beş bin"), characters as written in digits.
"""

import re
import unicodedata

LETTER = r"[^\W\d_]"
TOKEN_RE = re.compile(
    r"(?P<num>\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)"
    r"(?P<k>k(?!" + LETTER + r"))?(?:['’](?P<nsuf>" + LETTER + r"+))?"
    r"|(?P<word>" + LETTER + r"+(?:['’\-]" + LETTER + r"+)*)"
    r"|(?P<sym>[%$₺€£])(?:['’](?P<ssuf>" + LETTER + r"+))?")

UNITS = {"bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6,
         "yedi": 7, "sekiz": 8, "dokuz": 9}
TENS = {"on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "elli": 50,
        "altmış": 60, "yetmiş": 70, "seksen": 80, "doksan": 90}
MULTS = {"bin": 10**3, "milyon": 10**6, "milyar": 10**9}
STEMS = sorted([*UNITS, *TENS, *MULTS, "yüz", "sıfır", "buçuk", "yarım", "dörd"],
               key=len, reverse=True)
NUM_SUFFIX = re.compile(
    r"(?:l[ıiuü]k(?:y?[ae]|[ıiuü])?|y?[ae]|y?[ıiuü]|[dt][ae]n?|n?[ıiuü]n"
    r"|ş?[ae]r|s[ıiuü])?")

# Words that are numbers only when something countable follows:
# "yüz" is also face, "bin" get in, "altı" underside, "yedi" ate, "bir" a/an.
AMBIGUOUS = {"bir", "yüz", "bin", "altı", "yedi", "yarım"}
COUNTABLE = re.compile(
    r"(?:lira|tl|dolar|euro|avro|sterlin|kuruş|kişi|müşteri|gün|hafta|ay|yıl|sene"
    r"|saat|dakika|saniye|adet|tane|takipçi|video|satış|araç|işletme|kez|kere|defa"
    r"|kat)(?:l[ıiuü]k|l[ae]r[ıi]?|[dt][ae]n?|y?[ae]|[ıiuü]n?a?)?")

CUR_TAIL = (r"(?:l[ae]r)?(?:[ıiuü]?m[ıiuü]z|[ıiuü]?n[ıiuü]z|l[ıiuü]k|[ıiuü]?m"
            r"|[ıiuü]?n|s[ıiuü])?(?:y?l[ae]|n?[dt][ae]n?|n?[ıiuü]n|y?[ae]|y?[ıiuü])?")
CURRENCIES = [(name, re.compile(rf"(?:{stems})(?P<tail>{CUR_TAIL})")) for name, stems in (
    ("dolar", "dolar|usd"), ("lira", "lira|tl"), ("euro", "euro|avro|eur"),
    ("sterlin", "sterlin"), ("kuruş", "kuruş"))]
SYMBOLS = {"$": "dolar", "₺": "lira", "€": "euro", "£": "sterlin"}

MONEY_WORDS = re.compile(
    r"(?:maaş|ciro|kira|kâr)(?:l[ae]r)?(?:[ıi]?m[ıi]z|[ıi]?m|[ıi]n|s[ıi])?(?:y?[ae]|y?[ıi]|d[ae]n?)?"
    r"|gelir(?:i|im|in|imiz)|milyoner\w*|milyarder\w*")

STAKES = re.compile(
    r"hata(?:lar)?(?:m|mı|mız|n|nız|sı|ım|ın|lı|ı|ya|yı|dan|da|nı|na|sını|sına)*"
    r"|yanlış\w*|kaybe[dt]\w*|kayıp\w*|kayb[ıi]\w*|zarar\w*|asla|sakın"
    r"|değil\w*|yok(?:sa|tu|muş)?|ama|fakat|ancak|yerine|önce|rağmen|hâlâ|hala"
    r"|sadece|yalnızca|olmadan|ücretsiz|bedava|sorun(?:u|um|un|lar|ları|unu)?"
    r"|risk(?:i|li|ler|leri)?|tehlike\w*|uyarı\w*|pişman\w*|gizli|gerçek\w*"
    r"|sır(?:rı|lar|ları|rını)?|yalan\w*|dolandır\w*|israf\w*|kov(?:ul|du)\w*"
    r"|sil(?:di|dim|in|dik|indi|me|meyin)?|yasak\w*|nefret\w*|iflas\w*|ceza\w*"
    r"|batır\w*|battı\w*|kaçır\w*|durdur\w*|bırak\w*")
STAKE_PHRASES = re.compile(
    r"\b(?:mal ol\w*|pahalıya patla\w*|en kötü|yasa dışı|boşa (?:git|harca)\w*)")

WEAK_OPENERS = [
    "merhaba", "selam", "selamlar", "herkese", "arkadaşlar", "evet", "şimdi",
    "bugün", "aslında", "yani", "peki", "hey", "bak", "bakın", "dinleyin",
    "açıkçası", "tamam", "hoş geldin", "hoş geldiniz", "bu videoda", "bir şey",
    "size bir", "sana bir", "biliyor musun", "biliyor musunuz", "hiç düşündün",
    "hiç düşündünüz",
]

YOU = re.compile(
    r"sen(?:i|in|de|den|ce|inle)?|sana|siz(?:e|i|in|de|den|ce|inle)?"
    r"|kendin(?:e|i|iz|ize|izi)?"
    r"|\w{2,}(?:yorsun(?:uz)?|m[ae]l[ıi]s[ıi]n(?:[ıi]z)?|[ae]c[ae]ks[ıi]n(?:[ıi]z)?)"
    r"|m[ıiuü]s[ıiuü]n(?:[ıiuü]z)?")
ME = re.compile(
    r"ben|bana|beni|benim|bende|benden|biz|bize|bizi|bizim|bizde|bizden|kendim"
    r"|\w{3,}(?:yorum|yoruz|[ae]c[ae]ğ[ıi]m)"
    r"|(?:kaybettim|yaptım|öğrendim|harcadım|kazandım|denedim|aldım|sattım"
    r"|başladım|bıraktım|gördüm|kurdum|yazdım|ödedim)")
PAST_VERBS = re.compile(r"(?:kaybet|öğren|harca|kazan|dene|başla|gör|öde)"
                        r"(?:tim|tik|dim|dik|dım|dık|düm|dük)")
# Turkish is verb-final, so an imperative counts at either end of the line.
IMPERATIVES = {
    "dur", "durun", "sakın", "bırak", "bırakın", "kaydet", "kaydedin", "dene",
    "deneyin", "izle", "izleyin", "kopyala", "kopyalayın", "sil", "silin", "yap",
    "yapın", "yapma", "yapmayın", "kullan", "kullanın", "kullanma", "bak",
    "bakın", "oku", "okuyun", "gönder", "gönderin", "başla", "başlayın",
}

DEALBREAKERS = [
    (re.compile(r"^\s*(?:dur[,!.]?\s+)?(?:sakın\s+)?(?:kaydırmayı\s+(?:bırak|durdur|kes)"
                r"|kaydırma(?:yın)?\s*(?:[.!,;:]|$)|kaydırmadan\s+(?:önce|dur))"),
     "Opens with \"stop scrolling\". Asking for attention proves you have not earned it."),
    (re.compile(r"\bbu (?:videoda|reelde|reels['’]?(?:de|te))\b"
                r"|\b(?:size|sana)\b[^.!?]{0,40}\b(?:anlat|göster)(?:acağ|eceğ)[ıi][mz]\b"),
     "Video preamble. Delete it and open on the payoff."),
    (re.compile(r"^\s*(?:herkese\s+)?(?:merhaba\w*|selam(?:lar)?|hoş\s?geldin(?:iz)?"
                r"|günaydın|iyi (?:akşamlar|günler)|hey)\b"),
     "Greeting. Nobody came to the feed to be greeted."),
]

# Language detection. Numbers are ignored on purpose, so "%50" and "yüzde elli"
# cannot land in different languages. A Turkish name or letter alone must not
# switch an English sentence.
# Words that double as English names or words (ben, sen, sana, lira) stay out.
TR_HINTS = set(
    "bu bir için ve ile çok nasıl neden niye bana benim senin gibi değil yok "
    "sonra önce diye bunu böyle artık sadece sakın merhaba selam arkadaşlar hata "
    "yanlış asla herkes kimse zam kaydet bırak yeni maaş müşteri satış işletme "
    "şirket reklam teklif".split())
TR_VERB = re.compile(
    r"\w{2,}(?:[ıiuü]yor(?:um|sun|uz|lar)?|[dt]ı(?:m|k|n)|mış|[ae]c[ae]k)")
EN_HINTS = set(
    "the a an and of to is are was were you your my me i this that these it we our "
    "for with how why what when not don't stop never in cost lost from here if at "
    "be have do her his their he she they no so but will can just now new get make".split())


def lower(text):
    return text.replace("I", "ı").replace("İ", "i").lower()


def is_turkish(text):
    text = unicodedata.normalize("NFC", text)
    tokens, _ = parse(text)
    words = [t["key"] for t in tokens if t["kind"] == "word"]
    tr = sum(bool(w in TR_HINTS or TR_VERB.fullmatch(w) or PAST_VERBS.fullmatch(w))
             for w in words)
    # "İ".lower() leaves a combining dot that would read as the English "i".
    en = sum(w.replace("’", "'") in EN_HINTS
             for w in re.findall(r"[^\W\d_]+(?:['’]t)?", text.replace("İ", "x").lower()))
    marked = any(re.search(r"[çğış]", w) for w in words)
    return tr >= 1 and tr + marked > en


def spoken_length(value):
    """How many words it takes to say a number in Turkish."""
    whole = int(value)
    frac = round(value - whole, 6)
    for big in (10**9, 10**6):              # "iki buçuk milyon"
        if value >= big and value % big == big / 2:
            return spoken_length(int(value // big)) + 2
    if frac:
        digits = f"{frac:.6f}"[2:].rstrip("0")
        if digits == "5":
            return (spoken_length(whole) if whole else 0) + 1
        zeros = len(digits) - len(digits.lstrip("0"))
        return spoken_length(whole) + 1 + zeros + spoken_length(int(digits))
    if whole == 0:
        return 1
    count = 0
    for big in (10**9, 10**6, 10**3):
        q, whole = divmod(whole, big)
        if q:                               # "bin", never "bir bin"
            count += (0 if big == 1000 and q == 1 else spoken_length(q)) + 1
    hundreds, rest = divmod(whole, 100)
    if hundreds:
        count += 1 if hundreds == 1 else 2
    return count + bool(rest // 10) + bool(rest % 10)


def _digits(raw):
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", raw):
        raw = raw.replace(".", "")
    return float(raw.replace(",", "."))


def _number_word(key):
    key = key.replace("'", "").replace("’", "")
    if MONEY_WORDS.fullmatch(key):
        return None
    for stem in STEMS:
        if key.startswith(stem) and NUM_SUFFIX.fullmatch(key[len(stem):]):
            return ("dört" if stem == "dörd" else stem), key[len(stem):]
    return None


def _currency(key):
    key = key.replace("'", "").replace("’", "")
    for name, pattern in CURRENCIES:
        m = pattern.fullmatch(key)
        if m:
            return name, m.group("tail")
    return None


def _read_fraction(text, toks, i):
    """Digits said after "virgül": (string of digits, suffix, next index)."""
    digits, value, suffix, j = "", None, "", i
    while j < len(toks) and not suffix and toks[j].group("word"):
        if not text[toks[j - 1].end():toks[j].start()].isspace():
            break
        found = _number_word(lower(toks[j].group("word")))
        if not found:
            break
        atom, suffix = found
        if atom == "sıfır" and value is None:
            digits += "0"
        elif atom in TENS and value is None:
            value = TENS[atom]
        elif atom in UNITS and (value is None or value % 10 == 0):
            value = (value or 0) + UNITS[atom]
        else:
            suffix = ""
            break
        j += 1
    digits += "" if value is None else str(value)
    return digits, suffix, j


def _read_number(text, toks, i, percent=False):
    """Longest grammatical number phrase starting at toks[i], or None."""
    total, group, parts, top = 0.0, 0.0, set(), float("inf")
    atoms, suffix, j = [], "", i
    while j < len(toks) and not suffix:
        m = toks[j]
        if j > i and not text[toks[j - 1].end():m.start()].isspace():
            break
        if m.group("num"):
            if parts:
                break
            group = _digits(m.group("num")) * (1000 if m.group("k") else 1)
            parts, atom, suffix = {"digits"}, "digits", lower(m.group("nsuf") or "")
        elif m.group("word") and lower(m.group("word")) == "virgül":
            digits, tail, end = _read_fraction(text, toks, j + 1)
            if not (atoms and group == int(group) and digits):
                break
            group += float("0." + digits)
            parts, suffix, j = {"half"}, tail, end
            atoms.append("virgül")
            continue
        elif m.group("word"):
            found = _number_word(lower(m.group("word")))
            if not found:
                break
            atom, suffix = found
            if atom in UNITS:
                if parts & {"unit", "digits", "half"}:
                    break
                group += UNITS[atom]
                parts.add("unit")
            elif atom in TENS:
                if parts & {"unit", "tens", "digits", "half"}:
                    break
                group += TENS[atom]
                parts.add("tens")
            elif atom == "yüz":
                if parts & {"tens", "hundred", "half"} or (parts and not 1 < group < 10):
                    break
                group = (group or 1) * 100
                parts = {"hundred"}
            elif atom in MULTS:
                size = MULTS[atom]
                if size >= top or (size == 1000 and atoms and atoms[-1] == "bir"
                                   and group == 1):
                    break
                total += (group or 1) * size
                group, parts, top = 0.0, set(), size
            elif atom in ("buçuk", "yarım"):
                if "half" in parts or (atom == "yarım" and atoms) or (
                        atom == "buçuk" and not group):
                    break
                group += 0.5
                parts.add("half")
            elif atom == "sıfır":
                if atoms:
                    break
                parts.add("unit")
        else:
            break
        atoms.append(atom)
        j += 1
    if not atoms:
        return None
    if len(atoms) == 1 and atoms[0] != "digits":
        word = atoms[0]
        after = lower(toks[j].group("word") or toks[j].group("sym") or "") if j < len(toks) else ""
        if word in AMBIGUOUS and not percent:
            pattern = _currency(after) if word == "bir" else COUNTABLE.fullmatch(after)
            if suffix or not (pattern or after in SYMBOLS):
                return None
        if suffix and (word == "on" or (word == "sıfır" and suffix == "dan")):
            return None
    return total + group, suffix, j


def parse(text):
    """Return (tokens, normalised text). A token is a dict with kind/key/words."""
    text = unicodedata.normalize("NFC", text)
    toks = list(TOKEN_RE.finditer(text))
    out, pieces, done, i = [], [], 0, 0

    def fmt(v):
        return str(int(v)) if v == int(v) else str(v).replace(".", ",")

    def emit(start, end, items):
        nonlocal done
        pieces.append(text[done:start])
        pieces.append(" ".join(t["text"] for t in items))
        done = end
        out.extend({**t, "start": start} for t in items)

    def item(kind, shown, words=1):
        return {"kind": kind, "text": shown, "key": lower(shown), "words": words}

    while i < len(toks):
        m = toks[i]
        word = lower(m.group("word") or "")
        sym = m.group("sym")
        # "GPT-4", "B2B": a digit glued to letters belongs to the word.
        if m.group("num") and re.search(LETTER + r"-?$", text[:m.start()]):
            pieces.append(text[done:m.end()])
            done, i = m.end(), i + 1
            continue
        percent = word == "yüzde" or sym == "%"
        lead = SYMBOLS.get(sym) if sym else None
        start = i + 1 if percent or lead else i
        found = _read_number(text, toks, start, percent) if start < len(toks) else None
        if found:
            value, suffix, j = found
            after = toks[j] if j < len(toks) else None
            if after is not None and after.group("sym") == "%" and not percent:
                percent, suffix, j = True, lower(after.group("ssuf") or suffix), j + 1
                after = toks[j] if j < len(toks) else None
            if not lead and after is not None and after.group("sym") in SYMBOLS:
                lead, j = SYMBOLS[after.group("sym")], j + 1
                tail = lower(after.group("ssuf") or "")
            else:
                tail = ""
            shown = ("%" if percent else "") + fmt(value)
            items = [item("number", shown + ("" if lead else suffix),
                          spoken_length(value) + percent)]
            if lead:
                items.append(item("currency", lead + suffix + tail))
            emit(m.start(), toks[j - 1].end(), items)
            i = j
            continue
        if sym:
            if lead:
                emit(m.start(), m.end(), [item("currency", lead)])
        else:
            money = _currency(word)
            nxt = lower(toks[i + 1].group("word") or "") if i + 1 < len(toks) else ""
            if word == "türk" and (_currency(nxt) or ("", ""))[0] == "lira":
                emit(m.start(), toks[i + 1].start(), [])
            elif money:
                name, tail = money
                if word.startswith("tl"):       # "TL'lik" is said "liralık"
                    tail = tail.translate(str.maketrans("eiü", "aıu"))
                emit(m.start(), m.end(), [item("currency", name + tail)])
            else:
                emit(m.start(), m.end(), [item("word", m.group("word") or m.group(0))])
        i += 1
    pieces.append(text[done:])
    return out, "".join(pieces).strip()


def analyse(text):
    """Everything the five checks need to know about a Turkish line."""
    text = unicodedata.normalize("NFC", text)
    tokens, shown = parse(text)
    keys = [t["key"].replace("'", "").replace("’", "") for t in tokens]
    low = lower(shown)

    stakes, stake_at = [], set()
    for i, (t, key) in enumerate(zip(tokens, keys)):
        if t["kind"] == "word" and STAKES.fullmatch(key):
            stakes.append(key)
            stake_at.add(i)
    for m in STAKE_PHRASES.finditer(low):
        stakes.append(m.group(0))
        first = m.group(0).split()[0]
        stake_at.update(i for i, k in enumerate(keys) if k == first)

    markers, marker_at = [], set()
    for i, (t, key) in enumerate(zip(tokens, keys)):
        base = re.split(r"['’]", t["text"])[0]
        sentence_start = i == 0 or re.search(r"[.!?:]\W*$", text[:t["start"]])
        if t["kind"] in ("number", "currency") or MONEY_WORDS.fullmatch(key):
            markers.append(t["text"])
            marker_at.add(i)
        elif (not sentence_start and re.fullmatch(r"[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}", base)):
            if base not in markers:
                markers.append(base)
            marker_at.add(i)

    opener = next((w for w in WEAK_OPENERS
                   if keys[:len(w.split())] == w.split()), None)
    payload = min(stake_at | marker_at, default=None)

    if any(YOU.fullmatch(k) for k in keys):
        address = (100.0, "speaks to the viewer")
    elif keys and (keys[0] in IMPERATIVES or keys[-1] in IMPERATIVES):
        verb = keys[0] if keys[0] in IMPERATIVES else keys[-1]
        address = (90.0, f"imperative (\"{verb}\")")
    elif any(ME.fullmatch(k) and k != "yorum" for k in keys):
        address = (70.0, "first person, no viewer named")
    else:
        address = (35.0, "third person, nobody in the room")

    return {
        "words": sum(t["words"] for t in tokens),
        "chars": len(shown),
        "markers": markers,
        "stakes": sorted(set(stakes)),
        "opener": opener,
        "payload": payload,
        "address": address,
        "flags": [msg for pattern, msg in DEALBREAKERS if pattern.search(low)],
    }
