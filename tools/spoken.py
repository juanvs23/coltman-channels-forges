"""spoken — a line's text, spelled the way the voice must say it (Spanish).

The voice socket reads what it is given. Measured 2026-12-08 on the channel's
chosen voice engine, digits were misread in 7 of 9 cases (1610 said "2610", 1492
"142", 1.500 "500", "siglo XVI" "siglo XI", 9:30 "9 parientas") and the same
sentences with the numbers in words were all read correctly. So the digits are
spelled out here, before the voice, never inside the model.

`spoken(text)` is pure: same text, same words. It does not touch punctuation or
anything that is not a number. The original text stays in the segmented file for
captions and on-screen text; only the voice receives this one.

Bracket spans `[...]` are masked before any spelling and restored verbatim
afterwards: a voice-forge `[pause 500ms]` marker (or any other bracket note)
reaches the voice socket exactly as written, digits included, instead of being
spelled out or refused here.

What it spells: cardinals up to 999 999 999 (years are cardinals), thousands
separators (1.250), decimals (2,75 -> "dos con setenta y cinco"), percentages,
times (9:30), ranges (1914-1918), ordinals 1-20 (2.º, 3.ª, 1.er), Roman numerals
after "siglo" and after a capitalised name (Felipe II).

What it refuses instead of guessing (`Unresolved`): an ambiguous number such as
3.5, a number above 999 999 999, an ordinal above 20. The operator then writes
the words. A wrong word read confidently is worse than a refusal.

Gender is a heuristic: a number ending in 1 or a hundred (200-900) agrees with the
noun that follows ("doscientas personas", "veintiún hombres", "veintiuna mujeres").
The noun's gender is guessed from its ending, with a short list of exceptions
(día, mapa for the masculine ones in -a; mujer, noche, mano for the feminine ones that do not end in -a). A word that is not clearly a noun (an article, a preposition)
leaves the number masculine, which is what a year needs.
"""

from __future__ import annotations

import re


class Unresolved(ValueError):
    pass


_UNITS = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez",
          "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho",
          "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro", "veinticinco",
          "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
_TENS = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
_HUNDREDS = {2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos", 6: "seiscientos",
             7: "setecientos", 8: "ochocientos", 9: "novecientos"}
_ORDINALS = ["", "primer", "segund", "tercer", "cuart", "quint", "sext", "séptim", "octav", "noven", "décim",
             "undécim", "duodécim", "decimotercer", "decimocuart", "decimoquint", "decimosext",
             "decimoséptim", "decimoctav", "decimonoven", "vigésim"]
_APOCOPE = {1, 3}          # primer(o), tercer(o) before a masculine noun
_FUNCTION = set("""a al ante bajo con contra de del desde en entre hacia hasta para por según sin sobre tras
y e o u ni que pero se la las el los lo le les un una unos unas su sus mi mis ya no ha han fue era es son
más menos casi unas cada todo toda todos todas este esta estos estas ese esa esos esas aquel aquella""".split())
_MASC_A = set("""día días mapa mapas planeta planetas problema problemas tema temas sistema sistemas programa
programas idioma idiomas clima climas poeta poetas dilema dilemas esquema esquemas drama dramas diploma
diplomas cometa cometas tranvía tranvías""".split())
_FEM_WORDS = set("""mano manos foto fotos moto motos mujer mujeres noche noches calle calles madre madres flor flores
voz voces luz luces vez veces cruz cruces ley leyes tarde tardes parte partes clase clases fuente fuentes
nave naves llave llaves imagen imágenes sangre""".split())
_FEM_END = ("a", "as", "ión", "iones", "dad", "dades", "tud", "tudes", "umbre", "umbres")
_ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
_MAX = 999_999_999


def _feminine(word: str) -> bool:
    w = word.lower()
    if not w.isalpha() or w in _FUNCTION or w in _MASC_A:
        return False
    return w in _FEM_WORDS or w.endswith(_FEM_END)


def _noun(word: str) -> bool:
    return word.isalpha() and word.lower() not in _FUNCTION


def _below_thousand(n: int, fem: bool, noun: bool) -> str:
    """1..999 with agreement: hundreds in -as, a final one as un/una before a noun."""
    words: list[str] = []
    hundreds, rest = divmod(n, 100)
    if hundreds:
        if hundreds == 1:
            words.append("cien" if rest == 0 else "ciento")
        else:
            h = _HUNDREDS[hundreds]
            words.append(h[:-2] + "as" if fem else h)
    if rest:
        if rest < 30:
            w = _UNITS[rest]
            if rest in (1, 21) and noun:
                w = {1: "una" if fem else "un", 21: "veintiuna" if fem else "veintiún"}[rest]
            words.append(w)
        else:
            tens, unit = divmod(rest, 10)
            if unit == 0:
                words.append(_TENS[tens])
            else:
                u = _UNITS[unit]
                if unit == 1 and noun:
                    u = "una" if fem else "un"
                words.append(f"{_TENS[tens]} y {u}")
    return " ".join(words)


def cardinal(n: int, *, fem: bool = False, noun: bool = False) -> str:
    if n < 0 or n > _MAX:
        raise Unresolved(f"the number {n} is outside 0..{_MAX}")
    if n == 0:
        return "cero"
    parts: list[str] = []
    millions, rest = divmod(n, 1_000_000)
    thousands, units = divmod(rest, 1000)
    if millions:
        parts.append("un millón" if millions == 1 else f"{_below_thousand(millions, False, True)} millones")
    if thousands:
        parts.append("mil" if thousands == 1 else f"{_below_thousand(thousands, fem, True)} mil")
    if units:
        parts.append(_below_thousand(units, fem, noun))
    return " ".join(parts)


def _roman(token: str) -> int:
    total = 0
    for i, ch in enumerate(token):
        v = _ROMAN[ch]
        total += -v if i + 1 < len(token) and _ROMAN[token[i + 1]] > v else v
    return total


def _ordinal(n: int, fem: bool, before_masc_noun: bool) -> str:
    if not 1 <= n <= 20:
        raise Unresolved(f"the ordinal {n} is above 20")
    stem = _ORDINALS[n]
    if n in _APOCOPE and before_masc_noun and not fem:
        return stem
    return stem + ("a" if fem else "o")


_NUMBER = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?"
_LET = r"[^\W\d_]"
_TOKEN = re.compile(
    rf"(?P<time>(?<![\d:])(?P<hh>\d{{1,2}}):(?P<mm>\d{{2}})(?![\d:]))"
    rf"|(?P<ord>(?<![\d.,])(?P<on>\d{{1,2}})\s?\.?\s?(?P<ok>º|ª|\.º|\.ª|\.er|er)(?!\w))"
    rf"|(?P<bad>(?<!{_LET})\d+\.(?!\d{{3}}(?!\d))\d+)"
    rf"|(?<!{_LET})(?P<num>{_NUMBER})(?!{_LET})(?P<pct>\s?%)?"
)
_RANGE = re.compile(r"(?<![\d\-–])(?P<a>\d+)\s?[-–]\s?(?P<b>\d+)(?![\d,.\-–])")
_VALID_ROMAN = re.compile(r"^(?:XL|L)?X{0,3}(?:IX|IV|V?I{0,3})$")
_SIGLO = re.compile(r"\b(?P<w>[Ss]iglos?)\s+(?P<r>[IVXLC]+)\b")
_REIGN = re.compile(r"\b(?P<n>[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)\s+(?P<r>[IVXLC]{1,6})\b(?![.\w])")


def _next_word(text: str, end: int) -> str:
    m = re.match(r"\s+([^\W\d_]+)", text[end:])
    return m.group(1) if m else ""


def _decimal(frac: str) -> str:
    zeros = len(frac) - len(frac.lstrip("0"))
    body = frac.lstrip("0")
    return " ".join(["cero"] * zeros + ([cardinal(int(body))] if body else []))


def _time(hh: int, mm: int) -> str:
    if not (0 <= hh <= 23 and 0 <= mm <= 59):
        raise Unresolved(f"{hh}:{mm:02d} is not a time")
    h12 = hh % 12 or 12
    h = "una" if h12 == 1 else cardinal(h12)
    if mm == 0:
        return f"{h} en punto"
    return f"{h} y " + {15: "cuarto", 30: "media"}.get(mm, cardinal(mm))


_BRACKET = re.compile(r"\[[^\]]*\]")
_PLACEHOLDER_BASE = 0xE000  # private-use chars: no digit, no letter the passes match


def spoken(text: str) -> str:
    # Mask bracket spans first: their contents are not prose to spell, they are
    # directions for the voice socket (e.g. voice-forge's [pause 500ms]).
    bracketed: list[str] = []

    def mask(m: re.Match) -> str:
        bracketed.append(m.group(0))
        return chr(_PLACEHOLDER_BASE + len(bracketed) - 1)

    text = _BRACKET.sub(mask, text)

    # Roman numerals first: they are words, the digit pass would not see them.
    def siglo(m: re.Match) -> str:
        if not _VALID_ROMAN.match(m.group("r")):
            return m.group(0)
        return f"{m.group('w')} {cardinal(_roman(m.group('r')))}"

    def reign(m: re.Match) -> str:
        r = m.group("r")
        # A lone X, L or C is a letter far more often than a number (Malcolm X, vitamina C).
        if r in ("X", "L", "C") or not _VALID_ROMAN.match(r):
            return m.group(0)
        n = _roman(r)
        return f"{m.group('n')} {_ordinal(n, False, False) if n <= 10 else cardinal(n)}"

    text = _SIGLO.sub(siglo, text)
    text = _REIGN.sub(reign, text)

    def span(m: re.Match) -> str:
        return f"{cardinal(int(m.group('a')))} a {cardinal(int(m.group('b')))}"

    text = _RANGE.sub(span, text)

    def one(m: re.Match) -> str:
        if m.group("bad"):
            raise Unresolved(f"ambiguous number {m.group('bad')!r}: write it in words")
        if m.group("time"):
            return _time(int(m.group("hh")), int(m.group("mm")))
        if m.group("ord"):
            n = int(m.group("on"))
            nxt = _next_word(text, m.end())
            fem = m.group("ok").endswith("ª")
            return _ordinal(n, fem, _noun(nxt) and not _feminine(nxt))
        raw = m.group("num")
        whole, _, frac = raw.replace(".", "").partition(",")
        nxt = _next_word(text, m.end())
        if m.group("pct"):
            nxt = ""
        fem = _noun(nxt) and _feminine(nxt)
        if frac:
            return cardinal(int(whole)) + " con " + _decimal(frac) + (" por ciento" if m.group("pct") else "")
        words = cardinal(int(whole), fem=fem, noun=_noun(nxt))
        if int(whole) >= 1_000_000 and int(whole) % 1_000_000 == 0 and _noun(nxt):
            words += " de"
        return words + (" por ciento" if m.group("pct") else "")

    if re.search(r"\d+\s?[-/]\s?\d+\s?[-/]\s?\d+|\d\s?/\s?\d", text):
        raise Unresolved("a numeric date or a fraction: write it in words")
    result = _TOKEN.sub(one, text)
    for index, span in enumerate(bracketed):
        result = result.replace(chr(_PLACEHOLDER_BASE + index), span)
    # The digit check runs on the prose with the restored brackets removed:
    # digits inside a bracket span are directions, not words to be read.
    left = re.findall(r"\S*\d\S*", _BRACKET.sub("", result))
    if left:
        raise Unresolved(f"digits left that the voice would misread: {left[:3]}; write them in words")
    return result
