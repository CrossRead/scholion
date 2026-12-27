"""Automatic ingest of lab PDFs from a folder (e.g. «Лабораторные исследования») → labs.json.

Reads text from the PDF, finds the draw date («Дата взятия биоматериала») and known markers
(dictionary knowledge/lab_markers.json), adds points to labs.json. Incremental: the manifest
remembers processed files (by path+mtime), a repeated run takes only new or changed ones.

Value = the first «clean» number after the marker name (digits inside names such as D3,
HbA1c, B12 are cut off by the boundary check). Idempotent: a point of the same date is replaced.

Text extraction: pdfplumber → pdftotext (poppler) → pdfminer; if none is available, it tries
to install pdfplumber via pip. Scanned PDFs (no text layer) are not supported without OCR.
"""
from __future__ import annotations
import csv
import json
import math
import hashlib
import re
import unicodedata
import shutil
import subprocess
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import core, i18n, store, lab_pdf_tables
from .i18n import t as _t
from .reference_tables import printed_context
from .lab_observations import parse_observations

_NUM = r"\d+(?:[.,]\d+)?"
_CHALLENGE_HEADING = re.compile(r"глюкозотолерантн\w* тест|oral glucose tolerance test", re.I)
_POST_LOAD = re.compile(r"после нагрузк\w*|post[- ](?:load|challenge)|after (?:the )?(?:glucose )?load", re.I)
_CORTISOL_RESULT = re.compile(r"\b(?:кортизол|cortisol)\s+" + _NUM + r"\s+(?:нмоль/л|nmol/l)\s*$", re.I)
_CORTISOL_PERIOD = re.compile(r"(?<!\w)(до|после)\s+полудня\s*:\s*" + _NUM + r"\s*[-–—]\s*" + _NUM + r"\s*$", re.I)
# A «clean» number: not part of a word on either side, and never cut short.
#
# The lookahead used to forbid a LETTER after the number, and the regex engine
# answered by backtracking: «6,5H» (a flag glued to the result) and
# «6,5ммоль/л» (a unit glued to it) could not match as 6,5, so they matched as
# «6» — the comma is not a letter — and a glucose of 6.5 was stored as 6.0.
# Now a digit or «,digit» after the match is what is refused, so the decimals
# are always taken whole, and a letter after the number is allowed: it is a
# flag or a unit on real forms. A number glued by a hyphen to a word on either
# side is part of the NAME, not a value: «ИФР-1», «пиридоксаль-5-фосфат».
_CLEAN = re.compile(r"(?<![0-9A-Za-zА-Яа-яЁё])(?<![A-Za-zА-Яа-яЁё]-)(?<!\d[.,])"
                    r"(" + _NUM + r")(?![0-9]|[.,]\d)(?!-[A-Za-zА-Яа-яЁё])")
_RANGE = re.compile(r"(" + _NUM + r")\s*[-–—]\s*(" + _NUM + r")")
# A reference range whose thousands digit is separated by a SPACE: «197,0 - 1 500,0»,
# «560 - 2 500», «3 000,0 - 27 000,0». The former _RANGE cut the number at the space and gave
# an upper bound of 1,0 / 2,0 / 27,0 — vitamin B12 «197,0 - 1 500,0» became 197–1, and a result
# well inside the true range fell into «above normal». Digits split by a space cannot be glued
# blindly: «Трансферрин 228 200 - 360 мг/дл» is a result of 228 against a range of 200-360, not
# 228200. So the glue is accepted only when it FIXES the order of the bounds (low ≤ high).
_NUM_TH = r"\d{1,3}(?:[ \u00A0\u202F\u2009]\d{3})+(?:[.,]\d+)?"
_NUM_ANY = r"(?:" + _NUM_TH + r"|" + _NUM + r")"
_RANGE_TH = re.compile(r"(?<![0-9])(?<!\d[.,])(" + _NUM_ANY + r")\s*[-–—]\s*(" + _NUM_ANY + r")")
# A result with a thousands space, anchored where a clean number starts: «1 250,0».
_TH_AT = re.compile(r"(" + _NUM_TH + r")(?![0-9]|[.,]\d)")
_TAIL3 = re.compile(r"\d{3}(?:[.,]\d+)?$")
# Rows of a multi-line reference block: «Мужчины (старше 18): < 4,20», «Взрослые: < 1,24»,
# «Новорожденные (до 7 дней): 1,20 - 7,80». The lab prints the block under the result row, and
# the parser took the FIRST row of the block — for an adult male that could be a paediatric or
# a female range (17-OH-progesterone took «Новорожденные», 17-OH-pregnenolone — «Женщины»).
_ROW_LABEL = re.compile(r"^\s*(?:взрослые|мужчин|женщин|новорожд|реб[её]н|дети|детск|девочк|мальчик|"
                        r"подростк|беремен|терапевтическ|шкала|до\s+полудня|после\s+полудня|"
                        r"при\s+ходьбе|в\s+покое|по\s+умолчанию|остальные|прочие|"
                        r"таннер|стадия|\d+\s*-?\s*й?\s*триместр|"
                        # A bare Roman numeral opening the row, when a number follows
                        # it: «I    0,10 - 0,98» is a pubertal stage on a form that
                        # dropped the word «Таннер». Requiring the number keeps a
                        # stray capital I from swallowing an ordinary row.
                        r"[IVX]{1,4}(?=[\s:.\-–—(]*\d))",
                        re.IGNORECASE)
# A row that belongs to SOMEBODY ELSE. Three additions, each from a real form:
#
# «таннер» without the word «шкала» before it — Gemotest prints «Таннер I», and the
# old pattern required «шкала таннер», so a man of 41 was measured against stage I
# and 18.5 nmol/L of testosterone read as nineteen times the upper bound (task 65).
#
# A bare Roman numeral opening the row — the same block on other forms drops the
# word «Таннер» entirely and prints «II 0,10 - 1,20».
#
# «триместр» — a trimester row sits UNDER a «Женщины» heading and does not repeat
# the word «беременн», so it passed the filter as an ordinary adult row. The
# profile has no pregnancy status at all, so no trimester row is ever applicable
# (task 66c).
_ROW_ALIEN = re.compile(r"новорожд|реб[её]н|девочк|мальчик|детск|дети|подростк|беремен|пуповин|"
                        r"терапевтическ|таннер|триместр|pregnan|trimester|gestation|"
                        r"^\s*(?:стадия\s*)?[IVX]{1,4}(?=[\s:.\-–—(]*\d)",
                        re.IGNORECASE | re.MULTILINE)
_BLOCK_HEAD = re.compile(r"^\s*(?:референс|норм[аы]|reference|значени)", re.IGNORECASE)
_ROW_FEM = re.compile(r"женщин|девушк", re.IGNORECASE)
_ROW_BAND = re.compile(r"(\d{1,2})\s*[-–—]\s*(\d{1,2})\s*(?:лет\b|год\w*|г\s*[):]|(?=:))", re.IGNORECASE)
_ROW_OVER = re.compile(r"старше\s*(\d{1,2})|>\s*(\d{1,2})\s*(?:лет|год\w*)", re.IGNORECASE)
_ROW_UNDER = re.compile(r"до\s*(\d{1,2})\s*(?:лет|год\w*)\b", re.IGNORECASE)
_ROW_UPPER = re.compile(r"(?:<=?|≤|\bдо\b|\bменее\b)\s*(" + _NUM_ANY + r")", re.IGNORECASE)
_ROW_LOWER = re.compile(r"(?:>=?|≥|\bболее\b)\s*(" + _NUM_ANY + r")", re.IGNORECASE)
_AGE_AFTER = re.compile(r"\s*(?:лет|год|года|мес|дн|нед|years?|months?|days?)", re.IGNORECASE)
# Different labs label the draw date differently: «Дата взятия биоматериала»
# (Invitro/Medgorod), «Взятие биоматериала: DD.MM.YYYY HH:MM» (DNKOM/Gemotest).
# If it goes unrecognised, the form silently drops out of both ingest and reconcile.
# «Дата/время забора: DD.MM.YYYY HH:MM:SS» (one laboratory's forms) joined on 21.09.2026 (task
# 115): its forms were read, their markers found, and every one dropped for want
# of a date — seven files, twenty-two values.
_DATE = re.compile(r"(?:Дата\s+взятия|Взятие\s+биоматериала|Дата\s+забора|Дата\s*/\s*время\s+забора|Забор\s+биоматериала|Date of collection|(?m:^[ \t]*Sampling:[ \t]*(?=\d\d\.\d\d\.\d{4}\b)))"
                   r"(?:(?!выдач|результат|issued|reported|report date)[^\d]){0,90}(\d{2})\.(\d{2})\.(\d{4})", re.IGNORECASE)
# The CLOCK TIME of the draw, when the form prints one right after the date.
#
# Until now a point was stored at month granularity, so two draws on one day
# collapsed into a single value and the second one was reported as a discrepancy
# with the first. That is a real and ordinary situation — blood taken before a
# procedure or a dose and again after it — and calling it a conflict tells the
# person their data disagrees with itself when in fact it is doing exactly what
# it should. The time is what tells the two apart, so it is read when the form
# prints it and the point keeps it.
_TIME_AFTER = re.compile(r"^[ \t,;]*(?:T|в[ \t]+|at[ \t]+)?(\d{1,2})[:.](\d{2})(?!\d|\.\d)")

# A delimited export has no «Дата взятия» line: it has a date COLUMN, and the
# date sits at the start of every data row. Only ISO order is accepted here for
# the same reason as below — «03/04/2024» is two different days depending on who
# printed it — and only at the start of a row followed by a separator, so that a
# birth date inside a sentence cannot be mistaken for a draw date.
_DATE_ROW = re.compile(r'^\s*"?(\d{4})-(\d{2})-(\d{2})"?\s*[,;\t]', re.MULTILINE)


def table_dates(text: str) -> list:
    """Distinct ISO dates that begin a row. Sorted, deduplicated, never guessed at."""
    return sorted({f"{a}-{b}-{c}" for a, b, c in _DATE_ROW.findall(text)})


_DATE_FALLBACK = re.compile(r"Регистрация\s+биоматериала[^\d]*(\d{2})\.(\d{2})\.(\d{4})", re.IGNORECASE)
# The same date on an English form — and ONLY in ISO order, deliberately.
# «03/04/2024» is the fourth of March in the United States and the third of April
# almost everywhere else, and nothing in the row says which lab wrote it. A parser
# that guesses is right about half the time and silent about the other half, and a
# lab point filed under the wrong month is worse than a lab point not filed: it
# joins a series and moves a trend. So an unambiguous date is read and an
# ambiguous one is left for the person to enter, with the file skipped as «not a
# report» exactly as before.
_EN_LABEL = (r"(?:collected|collection\s+date|date\s+of\s+collection|specimen\s+collected|"
             r"date\s+collected|specimen\s+date|date\s+of\s+service|"
             r"drawn|draw\s+date|sample\s+date|date\s+drawn)")
_ISSUED_ISO = re.compile(r"(?:report\s+date|date\s+reported|date\s+issued)[ \t:]+(\d{4}-\d{2}-\d{2})", re.I)

#: Labels that are NEAR the draw and are not it. An American laboratory prints
#: «Ordered Date» on a lipid panel and never prints the draw at all; four forms
#: in the reference corpus are dated this way and nothing else on the page dates
#: them. Refusing all four buys nothing — the order and the draw are a day or two
#: apart — but taking the number silently would file a point under a date the
#: form does not claim. So it is read, and the report says which date it is.
_EN_LABEL_NEAR = r"(?:ordered\s+date|date\s+ordered|received\s+date|date\s+received)"

_DATE_EN = re.compile(_EN_LABEL + r"(?:(?!issued|report|выдач)[^\d\n]){0,20}(\d{4})-(\d{2})-(\d{2})", re.IGNORECASE)

#: `July 27, 2015` and `27 July 2015` — the form American laboratories print most
#: often after the slashed one. Unambiguous by construction: the month is spelt,
#: so there is nothing to guess.
_MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], start=1)}
_DATE_EN_MONTH = re.compile(
    _EN_LABEL + r"[^A-Za-z\d]{0,20}([A-Za-z]{3,9})\.?\s+(\d{1,2}),?\s+(\d{4})", re.IGNORECASE)
_DATE_EN_MONTH_FIRST_DAY = re.compile(
    _EN_LABEL + r"[^A-Za-z\d]{0,20}(\d{1,2})\s+([A-Za-z]{3,9})\.?,?\s+(\d{4})", re.IGNORECASE)

#: `07/27/2015`. READ ONLY WHEN THE ORDER IS DECIDABLE — that is, when one of the
#: two numbers is greater than twelve and can therefore only be the day. On
#: `07/12/2015` both readings are possible: the twelfth of July in the United
#: States, the seventh of December almost everywhere else. Nothing on the page
#: says which laboratory printed it, so a parser that picks one is right about
#: half the time and silent about the other half — and a point filed under the
#: wrong month is worse than a point not filed, because it joins a series and
#: moves a trend. The ambiguous case is NAMED, not guessed: same rule as the
#: sex-specific interval that is left empty rather than borrowed.
_DATE_EN_SLASH = re.compile(_EN_LABEL + r"[^\d]{0,20}(\d{1,2})/(\d{1,2})/(\d{2,4})", re.IGNORECASE)
_DATE_EN_SLASH_NEAR = re.compile(
    _EN_LABEL_NEAR + r"[^\d]{0,20}(\d{1,2})/(\d{1,2})/(\d{2,4})", re.IGNORECASE)

#: A bare slashed date anywhere, used only under a column header (below).
_SLASH_ANY = re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{2,4})(?![\d/])")


def _year(raw: str) -> Optional[int]:
    """Four digits, or two expanded the way every C library expands them."""
    n = int(raw)
    if len(raw) == 4:
        return n if 1900 <= n <= 2100 else None
    return 2000 + n if n <= 68 else 1900 + n


def page_convention(text: str) -> Optional[str]:
    """Which order this page prints its slashed dates in, read off the page.

    A laboratory report rarely carries only one date: the draw, the entry and
    the report are all on it, and one of them is usually decidable — `12/15/2008`
    can only be the fifteenth of December, because there is no fifteenth month.
    That single decidable date establishes what the OTHER dates on the same page
    mean, and «12/10/2008» beside it is then the tenth of December rather than a
    coin toss.

    This is not the guess the refusal rule exists to prevent. The evidence is on
    the page, in the same table, printed by the same instrument. What is still
    refused is a page whose dates CONTRADICT each other, and a page where nothing
    is decidable at all.
    """
    mdy = dmy = False
    for m in _SLASH_ANY.finditer(text or ""):
        a, b = int(m.group(1)), int(m.group(2))
        if a > 12 and b <= 12:
            dmy = True
        elif b > 12 and a <= 12:
            mdy = True
    if mdy and dmy:
        return None
    return "mdy" if mdy else ("dmy" if dmy else None)


def _slash_date(a: int, b: int, raw_year: str, raw: str, convention: Optional[str] = None):
    """(iso, ambiguity) for `a/b/year`, refusing where the order is undecidable.

    One rule, in one place, so the same discipline holds whether the date was
    found beside its label or underneath a column heading.
    """
    year = _year(raw_year)
    if year is None or a > 31 or b > 31 or a < 1 or b < 1:
        return None, None
    if a > 12 and b <= 12:                     # only D/M/Y reads
        return f"{year}-{b:02d}-{a:02d}", None
    if b > 12 and a <= 12:                     # only M/D/Y reads
        return f"{year}-{a:02d}-{b:02d}", None
    if a == b and a <= 12:
        # «04/04/2017» reads the same in both orders. Refusing it printed
        # «which is either 2017-04-04 or 2017-04-04» and threw away a form about
        # which there was nothing to be unsure of. A refusal costs a real
        # measurement; spend it only where there is a real choice to be wrong.
        return f"{year}-{a:02d}-{b:02d}", None
    if a <= 12 and b <= 12:
        if convention == "mdy":
            return f"{year}-{a:02d}-{b:02d}", None
        if convention == "dmy":
            return f"{year}-{b:02d}-{a:02d}", None
        return None, {"raw": raw.strip(), "both": [f"{year}-{a:02d}-{b:02d}",
                                                   f"{year}-{b:02d}-{a:02d}"]}
    return None, None


#: A form that prints its dates as a TABLE — a heading line naming the columns,
#: the values on the line below it. Every LabCorp-derived report in the reference
#: corpus is built this way, and the label-then-date reader finds nothing on such
#: a page: the words and the numbers are never on the same line.
_COL_COLLECTED = re.compile(r"(?:date|time)\s+collected", re.IGNORECASE)
#: Other date columns of the same heading. Reading the first date under the
#: heading is only sound while «collected» is the leftmost of them — otherwise
#: the first number belongs to another column and we would be filing the wrong
#: day. Where that cannot be established, nothing is read.
_COL_OTHER = re.compile(r"(?:date|time)\s+(?:entered|reported|received|ordered)|date\s+of\s+birth",
                        re.IGNORECASE)


def columnar_date(text: str, convention: Optional[str] = None):
    """(date, ambiguity) from a heading line with the values on the next line."""
    lines = [ln for ln in (text or "").splitlines()]
    for i, line in enumerate(lines):
        m = _COL_COLLECTED.search(line)
        if not m or _SLASH_ANY.search(line):
            continue
        other = _COL_OTHER.search(line)
        if other and other.start() < m.start():
            # «Date Reported … Date Collected»: the first date below the heading
            # is not the draw. Say nothing rather than file the wrong day.
            continue
        for nxt in lines[i + 1:i + 3]:
            if not nxt.strip():
                continue
            hit = _SLASH_ANY.search(nxt)
            if hit:
                return _slash_date(int(hit.group(1)), int(hit.group(2)),
                                   hit.group(3), hit.group(0), convention)
            break
    return None, None


def english_date(text: str):
    """(date, ambiguity) for an English form. Either may be None.

    `ambiguity` is a dict describing a date that WAS found and cannot be read —
    it exists so the caller can say «this form has a date I refuse to guess at»
    instead of the untrue «no date on this form».
    """
    m = _DATE_EN.search(text)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}", None
    for pattern, order in ((_DATE_EN_MONTH, "mdy"), (_DATE_EN_MONTH_FIRST_DAY, "dmy")):
        m = pattern.search(text)
        if not m:
            continue
        name, day = (m.group(1), m.group(2)) if order == "mdy" else (m.group(2), m.group(1))
        month = _MONTHS.get(name.lower()) or _MONTHS.get(
            next((full for full in _MONTHS if full.startswith(name.lower()[:3])), ""), None)
        if month and 1 <= int(day) <= 31:
            return f"{m.group(3)}-{month:02d}-{int(day):02d}", None
    conv = page_convention(text)
    m = _DATE_EN_SLASH.search(text)
    if m:
        iso, amb = _slash_date(int(m.group(1)), int(m.group(2)), m.group(3),
                               m.group(0), conv)
        if iso or amb:
            return iso, amb
    column, problem = columnar_date(text, conv)
    issued = _ISSUED_ISO.search(text)
    if issued and not (column or problem or _DATE.search(text)):
        return issued[1], None
    return column, problem


def english_date_near(text: str):
    """A date the form gives for something NEAR the draw — the order, the receipt.

    Returned separately from `english_date` on purpose: the caller has to be able
    to say which date it filed. Same refusal rule, because an order date read in
    the wrong month is exactly as wrong as a draw date read in the wrong month.
    """
    for pattern in (re.compile(_EN_LABEL_NEAR + r"[^\d]{0,20}(\d{4})-(\d{2})-(\d{2})",
                               re.IGNORECASE),):
        m = pattern.search(text or "")
        if m:
            return f"{m.group(1)}-{m.group(2)}-{m.group(3)}", None, "ordered"
    m = _DATE_EN_SLASH_NEAR.search(text or "")
    if m:
        iso, amb = _slash_date(int(m.group(1)), int(m.group(2)), m.group(3),
                               m.group(0), page_convention(text))
        return iso, amb, "ordered"
    return None, None, None


#: A date in the FILE NAME. Usable, and marked as what it is: the name of a file
#: is not the form, it is what somebody called the form — and people rename files
#: to the day they downloaded them. So it is read only when the page itself
#: carries no date, and the report says the date did not come off the page.
_DATE_IN_NAME = re.compile(r"(?<!\d)(20\d{2})[-_.]?(\d{2})[-_.]?(\d{2})(?!\d)")


#: `Blood_Chemistry_Labs_1-15-2015.pdf`, `LEF_Blood_Tests_April_12__2017.pdf`.
#: American files are named the American way, and the same refusal rule applies:
#: a spelled month cannot be misread, `1-15-2015` cannot be misread because
#: there is no fifteenth month, and `4-11-2017` can — so it is not read.
_NAME_SLASHED = re.compile(r"(?<!\d)(\d{1,2})[-_.](\d{1,2})[-_.](20\d{2})(?!\d)")
_NAME_MONTH = re.compile(r"([A-Za-z]{3,9})[-_. ]+(\d{1,2})[-_,. ]+(20\d{2})(?!\d)")


def date_from_filename(name: str):
    m = _DATE_IN_NAME.search(name or "")
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"
    m = _NAME_MONTH.search(name or "")
    if m:
        month = _MONTHS.get(m.group(1).lower()) or _MONTHS.get(
            next((full for full in _MONTHS if full.startswith(m.group(1).lower()[:3])), ""), None)
        if month and 1 <= int(m.group(2)) <= 31:
            return f"{m.group(3)}-{month:02d}-{int(m.group(2)):02d}"
    m = _NAME_SLASHED.search(name or "")
    if m:
        iso, _amb = _slash_date(int(m.group(1)), int(m.group(2)), m.group(3), m.group(0))
        return iso
    return None
# Paediatric/female references that land on the same row as the name:
# «Фолликулостимулирующий гормон   Девочки (12-13лет): 1,29 - 8,74» — numbers from here must
# not be taken. The segment carries only PAEDIATRIC/female references, not a result.
# The pattern used to be `лет\)`, and it caught the ADULT range as well: a row like
# «Дегидроэпиандростерон (ДГЭА) … Взрослые (18-40 лет): 4,60 - 27,00 нмоль/л» was discarded
# whole, and DHEA was extracted from no LC-MS form. Only genuinely paediatric words remain.
_PEDI = re.compile(r"реб[её]н|новорожд|девочк|мальчик|детск|подростк|дети\s*\(", re.IGNORECASE)
# Numbers belonging to the UNIT, not to the result: «10^9/л», «109/л», «10*12/л»,
# «10 9/л» — and the same in Latin, «10^9/L», «10*12/L», «10⁹/L», «K/uL», «M/uL».
# Without the Latin half an English blood count returns 10 as the neutrophil count:
# the ten of the unit, taken as the result, and 10 is a plausible enough number for
# nothing downstream to notice.
_UNITNUM = re.compile(r"10\s*[\^*]?\s*(?:9|12|3|6)\s*/\s*[лl]|10[⁹¹²³⁶]+\s*/\s*[лl]|"
                      r"\b[KM]\s*/\s*[uµ]?[lL]\b", re.IGNORECASE)
# Numbers that belong to the NAME of the analyte rather than to its value:
# «Vitamin D (25-OH)», «25(OH)D», «1,25-dihydroxyvitamin D». The Russian dictionary
# never met this because there the digits stand BEFORE the name — «25-ОН витамин D»
# — and the segment searched for the value starts after the name. In English the
# qualifier trails it, and the parser read 25 as the result: 25 nmol/L converted to
# 10 ng/mL, a deficiency reported for a person whose actual value was normal.
_NAMENUM = re.compile(r"\(?\s*1?,?2?5\s*[-–(]?\s*(?:OH|ОН)\s*\)?\s*[-–]?\s*D?\s*\)?",
                      re.IGNORECASE)
# An age span inside the reference text: «Взрослые (18-40 лет): 4,60 - 27,00 нмоль/л».
# Without masking, _RANGE catches «18-40» as the marker's range, and a DHEA result whose
# true range is 4,60-27,00 would be highlighted as «below 18».
_AGERANGE = re.compile(r"\(\s*\d+\s*[-–—]\s*\d+\s*(?:лет|год\w*|мес)[^)]*\)|"
                       r"\b\d+\s*[-–—]\s*\d+\s*(?:лет\b|год\w*|мес\w*|(?=:))", re.IGNORECASE)
# A LEGEND row rather than a result: «<0.01 МЕ/мл Иммунитет отсутствует, требуется
# вакцинация.» Such rows come as a list under a marker name that ends with a colon, and by
# their shape («<number unit …») they are indistinguishable from a wrapped result.
# Without this check the wrap recovery takes the first legend row: for antibody markers the
# legend threshold landed in the profile instead of the result printed on the form.
_LEGEND = re.compile(r"иммунитет|вакцинац|ревакцинац|обнаружен|не выявлен|отрицательн|"
                     r"положительн|сомнени|контроль через|рекомендуется|указывает на|"
                     r"интерпретац|норма для|сероконверс", re.IGNORECASE)
# The biomaterial of the form. Without it «Гормоны мочи»/«Гормоны слюна» pour their values
# into the serum keys (urine aldosterone → blood aldosterone) and corrupt the series.
_BIOMAT = re.compile(r"(?:Биоматериал|Specimen|Sample\s+type|Specimen\s+type)\s*:\s*([^\n;,]+)",
                     re.IGNORECASE)
# Derived documents (summary analytical reports rather than lab forms): they carry tables
# spanning many dates, and the parser would attribute all of the values to a single date.
_DERIVED = re.compile(r"Сводный\s+аналитический\s+отч|АНАЛИЗ\s+ЛАБОРАТОРНЫХ\s+ИССЛЕДОВАНИЙ", re.IGNORECASE)
# The words each biomaterial is written with, in both languages. English is added
# to the SAME table rather than to a second one: the specimen gate has one job —
# keeping «Гормоны мочи» from pouring its numbers into the blood markers — and two
# tables would be two chances for the languages to disagree about what urine is.
_MAT_WORDS = ((("моча", "мочи", "urine"), "urine"),
              (("слюна", "слюн", "saliva"), "saliva"),
              (("кал", "фекал", "stool", "faec", "fec"), "stool"))
# The form «Анализ фекалий на дисбактериоз кишечника» prints the result as a POWER of ten
# rather than as an ordinary number: «10^6», or collapsed to «106» when the superscript is
# lost during text extraction («1010» = 10^10). The general numeric collector would read «10»
# or «106» out of that, so this form has its own parsing branch.
# The value is stored as the EXPONENT, i.e. log10 CFU/g: 10^6 → 6.0. That way the series can
# be compared and trended, and «grew by an order of magnitude» = +1.
# A censored result («менее 10^4») is stored AT THE BOUND — exactly the same convention as
# for «<0,4 Ед/мл» in the other forms. «0» / «отсутствуют» → 0.
_DYSB_FORM = re.compile(r"Анализ\s+фекалий\s+на\s+дисбактериоз", re.IGNORECASE)
_DYSB_UNIT = re.compile(r"(КОЕ/г|%)")
# `\d{1,2}` is greedy: on «1010» it gives exponent 10, on «109» it gives 9. Requiring at least
# one digit after «10» keeps the exponent from being confused with the percent limit «менее 10».
_DYSB_POW = re.compile(r"(менее|не\s+более|более)?\s*10\s*\^?\s*(\d{1,2})\b", re.IGNORECASE)
_DYSB_ABSENT = re.compile(r"отсутству|отсуству|не\s+обнаружен", re.IGNORECASE)
_DYSB_PCT_REF = re.compile(r"(менее|не\s+более)\s+(\d+(?:[.,]\d+)?)", re.IGNORECASE)

# A coprogram and «Исследование кала» print a WORD result («умеренно», «скудно», «не обнаружено»)
# rather than a number: the general numeric collector sees nothing there at all, and both forms
# counted as «non-laboratory» for years. The words are mapped onto an ordinal score 0–4 — only
# that way does the marker join a series and become comparable between draws. The scale is
# described in each marker's note, so a «3» in labs.json cannot be read as a measured quantity.
# The same biomaterial arrives in DIFFERENT layouts: the classic manual «Копрограмма», the
# automated «Копрологическое исследование … с фотофайлами микроскопии» (whose sections are
# called «Физические свойства»/«Элементы микроскопии»), an express occult blood test and a form
# with the H. pylori antigen. Only two layouts out of five reached the template — the automated
# coprological form and the H. pylori antigen form were not parsed at all.
_STOOL_FORM = re.compile(r"Макроскопическое\s+исследование|Копрограмма|"
                         r"Копрологическое\s+исследование|Элементы\s+микроскопии|"
                         r"Антиген\s+Helicobacter", re.IGNORECASE)
_OCCULT_FORM = re.compile(r"кала\s+на\s+скрыт|скрыт\w*\s+кров", re.IGNORECASE)
# The section of the form. «Слизь» is printed TWICE — in macroscopy (by eye) and in microscopy
# (under the microscope). Without the split the first row won, and microscopic mucus — the
# clinically meaningful one — was silently lost under the macroscopic «не обнаружена».
_SEC_MACRO = re.compile(r"макроскопическое\s+исследование|физические\s+свойства", re.IGNORECASE)
_SEC_MICRO = re.compile(r"микроскопическое\s+исследование|элементы\s+микроскопии", re.IGNORECASE)
_STOOL_SCALE = (
    (("не обнаружено", "не обнаружены", "не обнаружен", "отсутствуют", "отсутствует",
      "отрицательный", "нет"), 0.0),
    (("скудно", "единично", "единичные"), 1.0),
    (("немного", "небольшое"), 2.0),
    (("умеренно", "умеренное"), 3.0),
    (("много", "обильно", "значительно", "большое"), 4.0),
    (("положительный", "обнаружен", "обнаружены", "обнаружено"), 1.0),
)



def _is_legend(t: str) -> bool:
    """A threshold row from the legend, not a result.

    What sets it apart from a result is a leading «<»/«>» PLUS a verbal interpretation:
    «<0.01 МЕ/мл Иммунитет отсутствует, требуется вакцинация». A genuine result can carry a
    verbal reference too («6,52 <20 - не обнаружены ; >20 - обнаружены Ед/мл», «0,48 мМЕ/мл
    <10 (не обнаружены)»), but the value itself stands without a leading sign — so a check on
    the words alone is not enough, it cut off anti-CCP and anti-HBsAg.
    """
    ts = t.lstrip()
    return bool(ts[:1] in "<>" and _LEGEND.search(t))


def _specimen(text: str) -> str:
    """The biomaterial of the form: blood (by default) / urine / saliva / stool.

    What it returns is a VALUE the code compares — `parse_report` matches it against the
    `specimen` field of knowledge/lab_markers.json, which is how «Гормоны мочи» is kept from
    pouring its numbers into the blood markers. Both sides of that comparison moved to the
    controlled vocabulary at once, in one commit: a gate whose two sides speak different
    alphabets does not fail, it silently stops matching, and every urine marker would go
    missing while the run still reported success.

    The WORDS it recognises stay Russian — they are read off a Russian form. That is the
    project's standing split: recognition is input and belongs to the language of the source,
    the value produced is ours and belongs to the vocabulary.
    """
    m = _BIOMAT.search(text)
    if m:
        v = m.group(1).strip().lower()
        for words, name in _MAT_WORDS:
            if any(w in v for w in words):
                return name
        return "blood"
    head = "\n".join(text.splitlines()[:40]).lower()
    for words, name in _MAT_WORDS[:2]:
        if any(("в " + w) in head or ("суточной " + w) in head for w in words):
            return name
    return "blood"


# The row a value has been wrapped onto. A leading «<» is a censored result
# («<0.4 Ед/мл» for Helicobacter pylori IgG), a leading «%» is the unit moved to
# the start of the row («Ширина распределения RBC по» ⏎ «% 12,5 11,5 - 14,5»).
_VALUE_LINE = re.compile(r"^\s*(?:(?:[<>]=?|[≤≥])\s*)?(?:%\s*)?(" + _NUM + r")(?![0-9A-Za-zА-Яа-яЁё])\s")


def _to_float(s: str) -> float:
    for sp in (" ", "\u00a0", "\u202f", "\u2009"):   # a space inside a number = thousands mark
        s = s.replace(sp, "")
    return float(s.replace(",", "."))


def _range_span(t: str, pos: int = 0):
    """The first reference range in a row: (start, end, lo, hi), or None.

    Understands a space as a thousands separator («1 500,0»), but accepts the glue only when
    it does not break the order of the bounds: in «228 200 - 360» the lower bound is 200,
    while 228 is the marker's result.
    """
    m = _RANGE_TH.search(t, pos)
    if not m:
        return None
    lo, hi = _to_float(m.group(1)), _to_float(m.group(2))
    start = m.start()
    if lo > hi and any(c in m.group(1) for c in " \u00a0\u202f\u2009"):
        tl = _TAIL3.search(m.group(1))
        if tl:
            lo = _to_float(tl.group(0))
            start = m.start(1) + tl.start()
    return (start, m.end(), lo, hi)


def _row_fits(t: str, sex: str, age: Optional[float]) -> bool:
    """Whether a reference row fits the profile owner (sex + age).

    A row without a group label counts as fitting — that is an ordinary single-line reference.
    Unknown age or sex cannot confirm a labelled interval. Unlabelled rows
    remain usable; an unavailable demographic never selects a band by default.
    """
    if (_ROW_ALIEN.search(t) or _local_row_rule(t, "alien")
            or re.search(r"\b(?:ходьб\w*|поко[ейя]|л[её]жа|стоя)\b", t, re.I)
            or re.search(r"\d+\s*(?:г\.?|мес\.?)\s*[-–—]\s*\d+\s*(?:г|л|мес)\b", t, re.I)):
        return False
    if sex == "male" and _ROW_FEM.search(t):
        return False
    if sex == "female" and re.search(r"мужчин|юнош", t, re.IGNORECASE):
        return False
    if sex not in ("male", "female") and (_ROW_FEM.search(t) or re.search(r"мужчин|юнош", t, re.IGNORECASE)):
        return False
    b = _ROW_BAND.search(t)
    if age is None and (b or _ROW_OVER.search(t) or _ROW_UNDER.search(t)):
        return False
    if age is not None and b and not (float(b.group(1)) <= age <= float(b.group(2))):
        return False
    o = _ROW_OVER.search(t)
    if age is not None and o and age <= float(o.group(1) or o.group(2)):
        return False
    u = _ROW_UNDER.search(t)
    if age is not None and u and age >= float(u.group(1)):
        return False
    return True


def _row_limits(t: str):
    """(lo, hi) from a block row: the range «A - B», or a one-sided bound «< X» / «> X»."""
    sp = _range_span(t)
    if sp:
        return sp[2], sp[3]
    mu = _ROW_UPPER.search(t)
    if mu:
        return None, _to_float(mu.group(1))
    ml = _ROW_LOWER.search(t)
    if ml:
        return _to_float(ml.group(1), ), None
    return None, None


_OWNER_CACHE: Dict[str, Any] = {}


def _owner(on=None):
    """(sex, age) of the owner from the metrics file — used to pick the right row of a
    multi-line reference. No profile / no birth date → (None, None), the logic is off.

    Read from `core.source_path("metrics")` — the file where `sources.json`
    puts it — by the engine's own `profile_sex_of` and `age_from`, not from
    `profile/metrics.json` with a parser of its own. That read had a broad
    `except` around it: a metrics file bound to another folder, or one that
    would not parse, came back as (None, None) — the filter OFF, in silence —
    and a corridor printed for the other sex was then stored as this person's.
    A metrics file that exists and will not read now raises, inside the
    loader's per-file `try`, which names the form as an error and leaves it
    unread for next time.

    Keyed by the profile file and its mtime, like every other reader in the
    project. It used to be a plain `if _OWNER_CACHE: return …`, and the first
    read won for the life of the process — including the read that happened
    BEFORE the person filled in their sex. Two ways that bites: the server holds
    one process across a whole session, so a profile edited in the web interface
    kept being ingested against `(None, None)`; and the value cached first is the
    one that turns the row filter OFF, so the failure is towards silence in a
    place where silence looks like a working filter.
    """
    mfile = core.source_path("metrics")
    try:
        st = mfile.stat()
        # mtime AND size: a profile edited twice inside one filesystem tick has
        # the same mtime, and «the timestamp did not move» would then mean «the
        # file did not change» — which is how a stale cache survives the test
        # written to catch it.
        key = (str(mfile), st.st_mtime_ns, st.st_ctime_ns, st.st_size, on)
    except OSError:
        key = (str(mfile), None, None, None, on)
    if _OWNER_CACHE.get("_key") == key:
        return _OWNER_CACHE.get("sex"), _OWNER_CACHE.get("age")
    _OWNER_CACHE.clear()
    # Read here rather than through `core.metrics_json()`, whose cache is keyed
    # by mtime alone — the key above adds the size for the reason it gives.
    # No `except`: a file that is there and will not parse is the form's error.
    pr = {}
    if mfile.exists():
        d = json.loads(mfile.read_text(encoding="utf-8"))
        pr = (d.get("profile") if isinstance(d, dict) else None) or {}
    # Read by the same list the rest of the engine reads by (`core.profile_sex_of`):
    # the profile may spell it «f», «м» or «жен» — the demo profile writes «f» —
    # and `_row_fits` compares against «male»/«female». Raw, a third spelling
    # turned the sex half of the row filter off, silently, in the direction that
    # looks like a working filter. The age by `core.age_from`, the one reader the
    # profile view and the corridor rule share, so the two cannot disagree.
    sex = core.profile_sex_of(pr.get("sex"))
    age = core.age_from(pr, on=on)
    _OWNER_CACHE.update({"sex": sex, "age": age, "_key": key})
    return sex, age


# The manifest itself — where it lives, both shapes it has had, the move from
# the cache — is `core`'s: one table of «what has been read» for both loaders,
# beside the profile it describes. These three names stay because the tests
# and the studies loader call them by name.
def _manifest_file() -> Path:
    return core.ingest_manifest_path("labs")


def _load_manifest() -> Dict[str, float]:
    return core.read_ingest_manifest("labs")


def _save_manifest(d: Dict[str, float], previous: Optional[Dict[str, float]] = None,
                   content: Optional[Dict[str, str]] = None) -> None:
    core.write_ingest_manifest("labs", d, previous, content)


def _content_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _manifest_moved(loader: str) -> Optional[Dict[str, Any]]:
    """Adopt the manifest from where it used to live, and say so in words.

    One sentence for both loaders, built here so the studies loader does not
    carry a second copy of it. Spoken once — on the run that moved the file —
    and the field is present on every run, None when there was nothing to
    move, so a reader of `--json` knows to expect it.
    """
    moved = core.adopt_ingest_manifest(loader)
    if not moved:
        return None
    moved["note"] = _t("ingest.manifest_moved", old=moved["from"], new=moved["to"],
                       entries=i18n.plural(moved["entries"], "count.entries"))
    return moved


def _have_extractor() -> Optional[str]:
    try:
        import pdfplumber  # noqa: F401
        return "pdfplumber"
    except Exception:  # quiet: a probe; the next one is tried, and none at all is refused as no_pdf_reader
        pass
    if shutil.which("pdftotext"):
        return "pdftotext"
    try:
        from pdfminer.high_level import extract_text  # noqa: F401
        return "pdfminer"
    except Exception:  # quiet: None is refused by name as no_pdf_reader; no PDF is read or skipped silently
        return None


def _ensure_extractor() -> Optional[str]:
    """Which PDF text extractor is available — without installing anything.

    This function used to install `pdfplumber` itself when a PDF turned up,
    trying three strategies in a row, the last one with
    `--break-system-packages`. Putting a form in a folder would reach out to the
    network and change the user's Python environment, with nothing asked and
    nothing said. For a tool whose whole claim is that it acts only on command,
    that was a contradiction — and it was invisible, which is worse.

    `pdfplumber` is a declared dependency now, so after `pip install scholion` it
    is simply there. When it is not — a source tree, a stripped environment — the
    honest move is to say so and name the command, not to run it.
    """
    return _have_extractor()


class PdfUnreadable(RuntimeError):
    """Every PDF reader present failed on this file.

    Not the same as a PDF with no text layer. Returned as "", a reader that fell
    over was reported as «a scan without OCR», the file went into the manifest
    as read, and the values on it were never stored — later, «never measured».
    """


def _read_pdf_or_raise(path: Path) -> Optional[str]:
    """The text of a PDF; None when no reader is installed at all.

    A reader that fails hands the file to the next one; when every reader
    present has failed, `PdfUnreadable` names each failure. An empty string is
    kept for what it means: the readers worked and the page carries no text.
    """
    failed: List[str] = []
    try:
        import pdfplumber
        with pdfplumber.open(str(path)) as pdf:
            pages = [pg.extract_text() or "" for pg in pdf.pages]
            raw = lab_pdf_tables.read(pdf.pages, pages)
            if raw == "\f".join(pages) and all("\f" not in page for page in pages):
                if type(raw) is str:
                    raw = lab_pdf_tables.PageText(raw)
                setattr(raw, "page_count", len(pages))
                from . import lab_transcripts
                setattr(raw, "printed_table", lab_transcripts.read(pdf.pages, pages))
                meta = getattr(pdf, "metadata", None) or {}
                if isinstance(meta, dict) and meta.get("ModDate", meta.get("CreationDate")) == meta.get("CreationDate"):
                    setattr(raw, "created_at", meta.get("CreationDate", ""))
            return raw
    except ImportError:
        pass
    except Exception as e:
        failed.append(f"pdfplumber: {type(e).__name__}: {e}")
    if shutil.which("pdftotext"):
        try:
            r = subprocess.run(["pdftotext", "-layout", str(path), "-"],
                               capture_output=True, text=True, timeout=90)
            if r.returncode == 0:
                return r.stdout
            failed.append(f"pdftotext: exit {r.returncode}: {(r.stderr or '').strip()[:200]}")
        except Exception as e:
            failed.append(f"pdftotext: {type(e).__name__}: {e}")
    # Typed as optional before the import: where pdfminer is installed, the
    # checker knows its signature and read `= None` as a type error, so the
    # count of type errors depended on the machine that counted (0.6.0).
    extract_text: Optional[Callable[..., str]] = None
    try:
        from pdfminer.high_level import extract_text as _pdfminer_text
        extract_text = _pdfminer_text
    except ImportError:
        pass
    if extract_text is not None:
        try:
            return extract_text(str(path))
        except Exception as e:
            failed.append(f"pdfminer: {type(e).__name__}: {e}")
    if failed:
        raise PdfUnreadable("; ".join(failed))
    return None


def _read_pdf(path: Path) -> Optional[str]:
    """`_read_pdf_or_raise`, for the callers that do not tell a failed read apart.

    `reconcile` counts a PDF with no text as unreadable either way. The lab
    loader and the studies loader do not use this: the first reads through
    `_read_any` and the second through `_read_pdf_or_raise`, where a failure is
    the file's error rather than «no text» (task 209).
    """
    try:
        return _read_pdf_or_raise(path)
    except PdfUnreadable:
        return ""


def _stool_score(tail: str) -> Optional[float]:
    """A word result → a score of 0–4; a printed count stays numeric.

    The single-form gate refuses count rows where the catalogue defines only
    ordinal-score units. This helper never truncates their original number.

    The result stands first after the name, the reference follows it (its words are in the
    scale too, which is why the FIRST match is taken and nothing beyond it is looked at). A
    word outside the scale is a qualitative finding («йодофильная флора: кокки»): it is coded
    as 1 («found») rather than dropped, otherwise the finding vanishes from the profile.
    """
    t = " ".join(tail.split()).lower()
    # The Russian translation of a Latin name is printed in brackets AFTER the marker name
    # and before the result: «Entamoeba coli (кишечная амёба) обнаружено». Without stripping
    # the brackets the first token turns out to be «(кишечная», it fails the letter check,
    # and a positive finding silently dropped out of the parse.
    if t.startswith("("):
        close = t.find(")")
        if close != -1:
            t = t[close + 1:].strip()
    if not t:
        return None
    for words, score in _STOOL_SCALE:
        for w in words:
            if t.startswith(w):
                return score
    first = t.split(" ")[0].strip(",.;:")
    if re.fullmatch(_NUM, first):
        # A printed count is a measurement, not a qualitative score. Do not clamp it.
        return _to_float(first)
    if len(first) >= 3 and first[0].isalpha():
        return 1.0
    return None


def _parse_stool(text: str, markers: Dict[str, Any], *, audit=False, evidence=None) -> Dict[str, Any]:
    """Parsing of a coprogram and «Исследование кала» → {key: {value, ref_low, ref_high}}.

    A form row: «<name> <result> <reference>» in words alone. The name is looked for as a
    PREFIX of the row (otherwise «эритроциты» would be caught from foreign rows), and of the
    matches the longest one is taken («растительная клетчатка неперевариваемая» ⊃ «растительная клетчатка»).

    The occult blood test is parsed separately: there the name is broken by a wrap across three
    rows and the result is cut in half («положитель» / «ный»), so row-by-row parsing does not
    work. In that form the reference column is always «отрицательный», so any «положитель…» in
    the text is the result. The sign is looked for only inside the occult blood form itself: in
    a coprogram «положительный» is normal stercobilin.
    """
    found: Dict[str, Any] = {}
    section = ""
    for raw in text.splitlines():
        low = unicodedata.normalize("NFC", raw).strip().lower()
        if not low:
            continue
        if _SEC_MACRO.search(low):
            section = "macro"
        elif _SEC_MICRO.search(low):
            section = "micro"
        best = None
        for key, spec in markers.items():
            if key in found or spec.get("occult"):
                continue
            if spec.get("section") and section and spec["section"] != section:
                continue          # a same-named row from a foreign section (macro/micro mucus)
            for syn in core.marker_rules(spec, "names"):
                if low.startswith(syn) and (best is None or len(syn) > best[0]):
                    best = (len(syn), key, syn)
        if best is None:
            continue
        _, key, syn = best
        spec = markers[key]
        tail = low[len(syn):]
        if spec.get("numeric"):
            mm = re.match(r"\s*(" + _NUM + r")\b", tail)
            val = _to_float(mm.group(1)) if mm else None
        else:
            if audit and re.match(r"\s*[:*]?\s*[<>≤≥]?\s*\d", tail):
                continue
            val = _stool_score(tail)
        if val is None:
            continue
        if evidence is not None:
            evidence[key] = raw.strip()
        found[key] = {"value": val, "ref_low": spec.get("ref_low"), "ref_high": spec.get("ref_high")}
    for key, spec in markers.items():
        # An aggregate key: over time the lab split some rows into subtypes («Эпителий»
        # → squamous + columnar), and the series would break off at that point.
        # If only a subtype is printed, the aggregate = the MAXIMUM over the subtypes:
        # a finding in any one of them is a finding for the marker as a whole. The form's
        # own aggregate row, when present, always wins — hence `key in found`.
        agg = spec.get("agg_of")
        if not agg or key in found:
            continue
        vals = [found[k]["value"] for k in agg if k in found]
        if vals:
            found[key] = {"value": max(vals), "ref_low": spec.get("ref_low"),
                          "ref_high": spec.get("ref_high")}
    if _OCCULT_FORM.search(text):
        for key, spec in markers.items():
            if spec.get("occult"):
                found[key] = {"value": 1.0 if re.search(r"положитель", text, re.IGNORECASE) else 0.0,
                              "ref_low": spec.get("ref_low"), "ref_high": spec.get("ref_high")}
    return found


def _parse_dysb(text: str, markers: Dict[str, Any]) -> Dict[str, Any]:
    """Parsing of the form «Анализ фекалий на дисбактериоз кишечника» → {key: {value, ref_low, ref_high}}.

    A form row: «<name> <unit> <result> <reference>», where both the result and the reference
    are written as powers of ten. When a long name is wrapped, the lab prints the unit
    FIRST on its own row and breaks the name around it
    («Другие условно-патогенные» ⏎ «КОЕ/г менее 104 менее 104» ⏎ «энтеробактерии») —
    so when the head is empty the name is assembled from the neighbouring rows on both sides.
    """
    lines = text.splitlines()
    dysb = {k: v for k, v in markers.items() if k.startswith("dysb_")}
    found: Dict[str, Any] = {}
    for i, ln in enumerate(lines):
        m = _DYSB_UNIT.search(ln)
        if not m:
            continue
        unit, head, tail = m.group(1), ln[:m.start()].strip(), ln[m.end():]
        if not head:                      # the name is broken by a wrap around the unit
            head = " ".join(x.strip() for x in lines[max(0, i - 1):i] + lines[i + 1:i + 2])
        low = unicodedata.normalize("NFC", head).lower()
        best = None
        for key, spec in dysb.items():
            if key in found:
                continue
            if any(x in low for x in core.marker_rules(spec, "exclude")):
                continue                  # «патогенные энтеробактерии» ⊂ «другие условно-патогенные…»
            for syn in core.marker_rules(spec, "names"):
                if syn in low and (best is None or len(syn) > best[0]):
                    best = (len(syn), key)
        if best is None:
            continue
        key = best[1]
        val = rl = rh = cens = None
        if unit == "%":
            mm = re.match(r"\s*(" + _NUM + r")\b", tail)
            if mm:
                val = _to_float(mm.group(1))
                rest = tail[mm.end():]
                r = _DYSB_PCT_REF.search(rest)
                rh = _to_float(r.group(2)) if r else (0.0 if _DYSB_ABSENT.search(rest) else None)
        else:
            toks = list(_DYSB_POW.finditer(tail))
            if toks:
                val = float(toks[0].group(2))      # censored («менее 10^4») — kept at the bound
                pref0 = (toks[0].group(1) or "").lower()
                # the censoring sign is kept apart: «менее 10^5» at a lower bound of 10^5 is
                # BELOW range, while the bare value on the bound would be read as «normal»
                cens = "<" if pref0.startswith(("менее", "не")) else (
                    ">" if pref0.startswith("более") else None)
                norm = toks[1:]
                if len(norm) == 2 and not norm[0].group(1) and not norm[1].group(1):
                    rl, rh = float(norm[0].group(2)), float(norm[1].group(2))
                elif len(norm) == 1:
                    pref = (norm[0].group(1) or "").lower()
                    if pref.startswith("более"):
                        rl = float(norm[0].group(2))
                    else:                          # «менее» / «не более» / no word at all
                        rh = float(norm[0].group(2))
            elif re.match(r"\s*0\b", tail) or _DYSB_ABSENT.match(tail.strip()):
                val = 0.0                          # 0 = not detected (log10 scale)
                if _DYSB_ABSENT.search(tail):
                    rh = 0.0
        if val is None:
            continue
        rec: Dict[str, Any] = {"value": val, "ref_low": rl, "ref_high": rh}
        if cens:
            rec["censored"] = cens
        found[key] = rec
    return found


def _local_row_rule(row: str, kind: str) -> bool:
    """Does a CONFIRMED local row rule match this line?

    Proposed rules are not consulted: a row rule decides WHICH corridor is taken
    from a multi-line block, so an unconfirmed one would pick a corridor — and
    the whole discipline here is that ambiguity is answered with silence rather
    than with a plausible pick.
    """
    try:
        from . import markers_local as _ml
        pats = _ml.confirmed_row_rules(kind)
    except Exception:  # quiet: as no confirmed rule, what markers_local answers for an unreadable overlay
        return False
    for p in pats:
        try:
            if re.search(p, row, re.IGNORECASE):
                return True
        except re.error:
            continue
    return False


def import_limits(spec, point):
    """Keep ambiguous interpretation bands out of both import paths."""
    lo, hi = point["ref_low"], point["ref_high"]
    if point.get("reference_withheld"):
        return None, None
    if spec.get("ref_locked") and not point.get("reference_table"):
        # A printed zero-to-cutoff interval can agree with an upper-only
        # locked limit. Never turn a middle band into the normal interval.
        if not (lo == 0 and hi is not None and hi == spec.get("ref_high") and spec.get("ref_low") is None):
            return spec.get("ref_low"), spec.get("ref_high")
    return lo, hi


def _fitting_rows(following, o_sex, o_age):
    """Every row of the bounded reference block that applies to this person.

    Returns a list of (low, high). The caller uses it only when the list holds
    exactly one entry: ambiguity is answered with silence, not with the first
    candidate.
    """
    out = []
    for row in following:
        if not row.strip():
            continue
        if not _ROW_LABEL.match(row) and not _local_row_rule(row, "label"):
            # A heading such as «Референсные значения:» does not end the block —
            # it introduces it. Only a row that is neither a heading nor a
            # labelled row means the block is over.
            if _BLOCK_HEAD.match(row):
                continue
            break
        if not _row_fits(row, o_sex, o_age):
            continue
        a, b = _row_limits(_AGERANGE.sub(lambda mm: " " * (mm.end() - mm.start()), row))
        if a is not None or b is not None:
            out.append((a, b))
    return out


#: A ratio sign between two names: a slash, or a colon written tight («Phe:Tyr»)
#: or spaced on both sides («Glu : Gln»). «Глюкоза: 5,4» — a colon closing a
#: label — is none of these, and neither is a sign followed by a number.
_RATIO_SIGN = re.compile(r"\s*/\s*|(?<=[^\s]):(?=[^\s])|\s+:\s+")


def _against_ratio_sign(low: str, start: int, end: int) -> bool:
    """Does the name at [start, end) stand on one side of a ratio sign?"""
    after = re.match(r"[)\]]*", low[end:]).end() + end
    m = _RATIO_SIGN.match(low, after)
    if m and re.match(r"[\s(\[]*[^\W\d_]", low[m.end():]):
        return True
    return bool(_RATIO_BEFORE.search(low[:start]))


_RATIO_BEFORE = re.compile(r"[^\W\d_][)\]]*(?:\s*/\s*|:(?!\s)|\s+:\s+)[(\[]*$")


_NAME_LOOKALIKES = str.maketrans('онсраекмтхв', 'ohcpaekmtxb')


def _name_key(text: str) -> str:
    """Equal-length visual letter folding for matching names ONLY.

    Original strings still supply offsets, boundaries, values, units and form
    context. This is not transliteration of a report or a unit conversion.
    """
    return text.lower().translate(_NAME_LOOKALIKES)


def _drop_ratio_components(low: str, hits: Dict[str, Any]) -> Dict[str, Any]:
    """Remove the names that stand against a «/» or «:» in this line.

    `hits` maps a key to `(length, name, positions)`. A name with a slash or a
    colon right before it, or right after it (past the closing bracket of its
    abbreviation), is one side of a printed ratio — «Phe/Tyr», «Глутамат (Glu) :
    Глутамин (Gln)» — and the line is not its value. A longer hit that covers
    the name is the ratio's own key and keeps the line.
    """
    spans = [(k, pos, pos + length) for k, (length, _syn, poss) in hits.items() for pos in poss]
    joined = set()
    for k, s0, e0 in spans:
        if not _against_ratio_sign(low, s0, e0):
            continue
        if any(s1 <= s0 and e1 >= e0 and (e1 - s1) > (e0 - s0) for k1, s1, e1 in spans if k1 != k):
            continue
        joined.add(k)
    return {k: v for k, v in hits.items() if k not in joined}


def _unit_in(sl: str, surface: str) -> bool:
    """Whether a unit spelling stands in a lower-cased row segment as a unit: not the
    tail of a longer one («g/dl» inside «mg/dl»)."""
    u = surface.lower()
    j = sl.find(u)
    while j >= 0:
        if ((j == 0 or not sl[j - 1].isalpha())
                and (j + len(u) == len(sl) or not sl[j + len(u)].isalpha())):
            return True
        j = sl.find(u, j + 1)
    return False


def _row_unit(spec: Dict[str, Any], sl: str):
    """The unit a row segment is printed in, for a marker WITHOUT a `units` map.

    Such a marker used to take its number as written, whatever the row said: a
    «Glucose 95 mg/dL» row became 95 mmol/L and read as catastrophic hyperglycaemia,
    and an HbA1c of 48 mmol/mol became 48 %. The dictionary already knows every
    other unit the marker is printed in (`convert`, `convert_affine`) and the ones
    it deliberately cannot take (`convert_refused`); the parser now asks it.

    Returns None when the segment names the canonical unit or no known one — the
    number stands as written, as before — ("convert", surface) when it names a unit
    the value must be converted from, and ("refused", surface) when the unit cannot
    be converted into this marker at all.
    """
    # Recognition-only rules have no chosen unit to convert TO. Their adjacent
    # printed unit is read separately and the writer refuses missing/changed units.
    if spec.get("unit_from_form"):
        return None
    canon = [spec.get("unit") or ""]
    labels = ((core._read_knowledge_raw("units.json").get("units", {})
               .get(spec.get("unit") or "") or {}).get("label") or {})
    if isinstance(labels, dict):
        canon += [v for v in labels.values() if isinstance(v, str)]
    others = []
    for kind, table in (("refused", spec.get("convert_refused") or {}),
                        ("convert", spec.get("convert_affine") or {}),
                        ("convert", spec.get("convert") or {})):
        others += [(len(u), kind, u) for u in table if _unit_in(sl, u)]
    if not others:
        # Even a marker without conversion tables must not accept a clearly
        # different unit. The shared unit vocabulary is input recognition, not
        # an authority to invent a conversion.
        known = core._read_knowledge_raw("units.json").get("units", {})
        found = []
        for code, item in known.items():
            spellings = [code] + list((item.get("label") or {}).values())
            found += [(len(u), u) for u in spellings if isinstance(u, str)
                      and u != "1" and _unit_in(sl, u)]
        if not found:
            return None
        length, surface = max(found)
        if any(c and _unit_in(sl, c) and len(c) >= length for c in canon):
            return None
        return "refused", surface
    best = max(others)
    # A canonical spelling that is LONGER than the foreign one wins («ммоль/л» and
    # «мг/дл» cannot both be the unit of one number; the more specific match is).
    if any(c and _unit_in(sl, c) and len(c) >= best[0] for c in canon):
        return None
    return best[1], best[2]


def _form_stamps(text: str) -> List[str]:
    """Distinct printed draw stamps, including repeated draws on one day."""
    stamps = set()
    for match in _DATE.finditer(text):
        stamp = f"{match.group(3)}-{match.group(2)}-{match.group(1)}"
        clock = _TIME_AFTER.match(text[match.end():match.end() + 24])
        if clock and 0 <= int(clock.group(1)) <= 23 and 0 <= int(clock.group(2)) <= 59:
            stamp += f"T{int(clock.group(1)):02d}:{int(clock.group(2)):02d}"
        stamps.add(stamp)
    return sorted(stamps)


def _single_form_problem(text: str, markers: Dict[str, Any], *, audit=False) -> Optional[str]:
    """Reasons the single-form reader must not turn an archive into a result."""
    if len(_form_stamps(text)) > 1:
        return "several_draw_dates"
    if not (_STOOL_FORM.search(text) or _OCCULT_FORM.search(text)):
        return None
    stool_names = {n for key, spec in markers.items() if key.startswith("stool_")
                   for n in core.marker_rules(spec, "names")}
    blood_names = {n for spec in markers.values() if (spec.get("specimen") or "blood") == "blood"
                   for n in core.marker_rules(spec, "names")} - stool_names
    if any(_CLEAN.search(line) and any(line.strip().lower().startswith(n) for n in blood_names)
           for line in text.splitlines()):
        return "mixed_forms"
    if audit:
        return None  # The audit discards counts individually in _parse_stool.
    for key, spec in markers.items():
        if not key.startswith("stool_") or spec.get("numeric") or spec.get("occult"):
            continue
        for line in text.splitlines():
            low = line.strip().lower()
            if any(low.startswith(n) and re.match(r"\s*" + _NUM + r"\b", low[len(n):])
                   for n in core.marker_rules(spec, "names")):
                return "stool_count_not_a_score"
    return None


_WRAPPED_HOMA = re.compile(
    r"^[ \t]*Индекс инсулинорезистентности[ \t]*\r?\n[ \t]*"
    r"[НH][ОO][МM][АA][-–][IИ][RР][ \t]*\r?\n[ \t]*Ед\.?[ \t]*"
    r"(?:\r?\n[ \t]*)?(\d+(?:[.,]\d+)?)(?=[ \t]*(?:$|[<>]|\d+[.,]?\d*\s*[-–]))", re.I | re.M)


_D3_LABEL = re.compile(r"(?<![\d,])25\s*[-–]?\s*(?:гидрокси|oh|он)\s*[-–]?\s*витамин\s+d3\b", re.I)
_D3_MIX = re.compile(r"\bd2\b|суммар|общий|total|дигидрокси|1[,\.]25", re.I)


def _renal_method(line):
    cystatin = re.search("цистатин|cystatin", line, re.I)
    creatinine = re.search("креатинин|creatinine", line, re.I)
    if cystatin and creatinine:
        return "CKD-EPI cr-cys"
    if cystatin or creatinine:
        return "CKD-EPI cys" if cystatin else "CKD-EPI cr"
    return "CKD-EPI"


def _logical_result_lines(text: str) -> List[str]:
    """Keep wrapped method qualifiers with their own result, never a neighbour.

    Some PDF tables extract a result between the two halves of its label.
    Formula names and assay qualifiers are identity, not reference prose.
    Only explicit continuations are joined; arbitrary adjacent rows are not.
    """
    # Reassemble only a complete labelled index, its unit and its own value.
    from .lab_cells import join_vitamin_d
    text = join_vitamin_d(text)
    text = _WRAPPED_HOMA.sub(r"HOMA-IR \1 U", text)
    lines = text.splitlines()
    out: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        low = line.lower()
        count = 1
        if (i + 2 < len(lines) and re.fullmatch(r"\s*мл/мин/1[.,]73\s*", low)
                and "фильтраци" in lines[i + 1].lower()
                and lines[i + 2].strip().lower() == "кв.м."):
            out.append(lines[i + 1] + " мл/мин/1.73 кв.м.")
            i += 3
            continue
        if i + 2 < len(lines):
            continuation = lines[i + 2].strip().lower()
            renal = ("фильтраци" in low and
                     re.match(r"(?:кокрофта[-–]голта\)|ckd[-–]epi)", continuation))
            non_hdl = ("холестерин не липопротеинов высокой" in low and
                       continuation.startswith("плотности"))
            hs_crp = ("реактивный белок" in low
                      and continuation.startswith(("ультрачувствитель", "высокочувствитель")))
            thyroid_antibodies = ("антитела к тиреоидной" in low
                                  and continuation.startswith("пероксидазе")
                                  and _VALUE_LINE.match(lines[i + 1]))
            if renal or non_hdl or hs_crp or thyroid_antibodies:
                line = " ".join((lines[i], lines[i + 2], lines[i + 1]) if thyroid_antibodies else lines[i:i + 3])
                if renal:
                    label = re.sub(r"\s*мл/мин/1[.,]73\s*$", "", lines[i])
                    method = re.sub(r"\s*кв\.м\.\s*$", "", lines[i + 2])
                    line = label + " " + method + " " + lines[i + 1] + " мл/мин/1.73 кв.м."
                count = 3
        if "фильтраци" in low and i + count < len(lines):
            if lines[i + count].strip().lower() == "кв.м.":
                line += " " + lines[i + count]
                count += 1
        d3 = _D3_LABEL.search(line)
        if (count == 1 and i + 1 < len(lines) and d3
                and re.fullmatch(r"\s*(?:\([^()]*\))?\s*", line[d3.end():])
                and re.match(r"\s*[<>]?\s*\d+(?:[.,]\d+)?\s*(?:нг/мл|нмоль/л|ng/ml|nmol/l)\b",
                             lines[i + 1], re.I)):
            line += " " + lines[i + 1]
            count = 2
        out.append(line)
        i += count
    return out


def _result_specimen(text: str) -> Optional[str]:
    """Only an unambiguous printed collection header, never a test's name."""
    aliases = ((('serum', 'сыворот'), 'serum'), (('plasma', 'плазм'), 'plasma'),
               (('whole blood', 'цельная кровь', 'цельной крови', 'кровь цельная'), 'whole_blood'),
               (('urine', 'моча', 'мочи'), 'urine'))
    values = []
    for match in _BIOMAT.finditer(text):
        raw = match.group(1).lower()
        kinds = {kind for words, kind in aliases if any(word in raw for word in words)}
        if len(kinds) != 1:
            return None
        values.append(next(iter(kinds)))
    return values[0] if values and len(set(values)) == 1 else None


def derived_summary(text):
    """A labelled generated summary is not a second copy of the primary results."""
    return bool(_DERIVED.search(text[:4000]) and "Анализ подготовлен с помощью ИИ" in text
                and not lab_pdf_tables._DRAW.search(text))


def section_problem(document: dict) -> str:
    reason = document["problem"]
    if reason == "invalid_section_date":
        return _t("ingest_labs.reason_invalid_section_date", date=document["date_hint"])
    return _t("archive.reason." + reason)


def lab_documents(text: str) -> List[Dict[str, Any]]:
    """Independent dated sections of a report, shared by import and audit.

    A section heading supplies only its own section's date. A normal form still
    follows the ordinary parser, and a lone non-laboratory heading is not enough
    to reinterpret a document as a laboratory panel. Invalid headings are named,
    never repaired with the file name or another section's date.
    """
    from datetime import datetime
    if isinstance(text, lab_pdf_tables.BloodReport):
        return [{"text": text, "date_hint": text.stamp, "problem": text.problem,
                 "section": {"index": 0, "title": "Blood", "date": text.stamp}}]
    from .ingest_studies import split_documents
    parts = split_documents(text, allow_single=True)
    # A translated copy can start with the completion timestamp. It is
    # never a draw. Rejoin it only when the two collection stamps agree.
    sections: List[Dict[str, str]] = []
    for part in parts:
        if (part["what"].casefold().rstrip(" :") in ("дата выполнения анализа", "дата выдачи анализа")
                or part["what"].casefold().startswith("метод сертифицирован ")):
            part["date"] = ""
            bilingual_stamps = _form_stamps(part["text"])
            if (sections and len(bilingual_stamps) == 1 and len(bilingual_stamps[0]) == 16 and
                    bilingual_stamps == _form_stamps(sections[-1]["text"]) and
                    re.search(r"\bПЦР\b", sections[-1]["text"], re.I) and
                    re.search(r"\bPCR\b", part["text"], re.I)):
                sections[-1]["text"] += part["text"]
                continue
        sections.append(part)
    parts = sections
    dated = [p for p in parts if p.get("date")]
    if not dated or (len(dated) == 1 and not re.search(
            r"анализ|кров|лаборатор|панел|биохим|гормон|иммун|моч|липид|витамин|гемостаз|"
            r"blood|chemistry|haemat|hemat|urine|laborator|panel", dated[0]["what"], re.I)):
        return [{"text": text, "date_hint": None, "section": None}]
    out = []
    for index, part in enumerate(parts):
        stamp = part.get("date") or None
        problem = None
        if stamp:
            try:
                datetime.fromisoformat(stamp)
            except ValueError:
                problem = "invalid_section_date"
        section = {"index": index, "title": part["what"], "date": stamp}
        from .lab_cells import section_text
        out.append({"text": section_text(text, part["text"]), "date_hint": stamp,
                    "section": section, "problem": problem})
    return out


def _audit_unit(spec, tail, match, value, *, native=False):
    """Check the result's own printed unit, before or after its number."""
    expected = spec.get("unit")
    if not expected or spec.get("unit_from_form"):
        return True
    left = re.search(r"(\S+?)\s*(?:[<>]=?|[≤≥])?\s*$", tail[:match.start()].strip())
    # Some layouts place the unit after the interval or a group heading.
    # A second analyte or a bare number cannot bridge this gap.
    right = re.match(
        rf"\s*[*↑↓]*\s*(?:(?:повышено|понижено)\s+)?"
        rf"(?:(?:взрослые|мужчины|женщины|men|women|до полудня|после полудня)"
        rf"(?:\s*\(\d+\s*[-–—]\s*\d+\s+лет\))?\s*:?\s+)?"
        rf"(?:(?:{_NUM}\s*[-–—]\s*{_NUM}|[<>≤≥]\s*{_NUM})\s+)?(\S+)", tail[match.end():], re.I)
    units = {core.unit_identity(m.groups()[-1].strip("*,;()")) for m in (left, right) if m}
    if "109/л" in units:
        units.add("10*9/L")
    known = units.intersection(core.unit_table())
    if not known:
        if expected in {"1", "{index}", "{score}", "%{ratio}"}:
            return True
        # These panels declare a shared scale in the header. Require the
        # regular parser's panel match and never ignore a foreign row unit.
        if native and expected in {"mmol/mol{creat}", "nmol/mmol{creat}", "U"}:
            scale = re.search(r"(?i)([a-zа-яµ]+/[a-zа-яµ]+)", tail)
            if not scale:
                return True
            return scale[1].casefold() in {
                "mmol/mol{creat}": {"ммоль/моль", "mmol/mol"},
                "nmol/mmol{creat}": {"нмоль/ммоль", "nmol/mmol"},
            }.get(expected, set())
        return False
    if len(known) != 1:
        return False
    unit = known.pop()
    result = core.convert_to_canonical(spec, unit, _to_float(match.group(1)))
    if not result.get("ok"):
        return False
    if spec.get("units") and result["value"] != _to_float(match.group(1)):
        from .lab_cells import rounded
        return rounded(result["value"]) == value
    return result["value"] == value


def _ordered_text_rows(lines, text, date, specimen, spec):
    """Require independent, fully labelled rows on a single dated page."""
    if not date or len(date) < 10 or "\f" in text or not specimen or _form_stamps(text) != [date]:
        return []
    rows = []
    for line, label, value, sign, method in lines:
        match = re.fullmatch(re.escape(label) + r"\s+([<>]=?|[≤≥])?\s*(" + _NUM +
                             r")\s+([^\s]+)(?:\s+(" + _NUM + r"\s*[-–]\s*" + _NUM + r"))?", line, re.I)
        if not match or _to_float(match[2]) != value or (core.lab_comparator(match[1]) if match[1] else None) != sign:
            return []
        unit = core.unit_identity(match[3])
        if not spec.get("unit") or unit != core.unit_identity(spec["unit"]):
            return []
        rows.append({"label": label, "result": (match[1] or "") + match[2], "unit": match[3],
                     "pages": [1], "draw_date": date, "reference": match[4] or "",
                     "material": specimen, "assay": method})
    return rows


def parse_report(text: str, markers: Dict[str, Any], source: str = "",
                 date_hint: Optional[str] = None, *, unit_issues=None, audit_rows=False, evidence=None, conflicts=None) -> Tuple[Optional[str], Dict[str, Any]]:
    """From the report text: the date (YYYY-MM-DD) and {key: {value, ref_low, ref_high}}.

    Accounts for line wrapping in tables: when a marker name is broken
    («Антитела к циклическому / <value> / цитруллиновому пептиду (АЦЦП)»),
    the value is taken from the neighbouring row that starts with a number.
    """
    from .cgm_pdf import recognizes
    if recognizes(text):
        return None, {}
    # The single-form API cannot safely stamp a merged archive with its first date.
    # Refuse rather than misdate data; ingest reports this reason explicitly.
    if _single_form_problem(text, markers, audit=True):
        return None, {}
    date = None
    m = _DATE.search(text) or _DATE_FALLBACK.search(text)
    if not m and date_hint:
        # The caller established the date another way — a table whose rows all
        # carry one and the same date. It is passed in rather than guessed here,
        # and it is used ONLY when the form itself printed no draw date: a date
        # the form states always wins over one a caller inferred.
        date = date_hint
    if m:
        date = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    else:
        found, _ambiguous = english_date(text)
        if found:
            date = found
            m = _DATE_EN.search(text)  # an ISO collection header anchors its own clock time
    if date and m:
        # Only a time printed IMMEDIATELY after the date is taken. A clock time
        # found anywhere else on the form may belong to the report, the printing
        # or the laboratory's opening hours, and a wrong time is worse than none:
        # it would order two draws the wrong way round.
        tm = _TIME_AFTER.match(text[m.end():m.end() + 24])
        if tm:
            hh, mm = int(tm.group(1)), int(tm.group(2))
            if 0 <= hh <= 23 and 0 <= mm <= 59:
                date = f"{date}T{hh:02d}:{mm:02d}"
    if _DERIVED.search(text[:4000]):
        return None, {}      # a derived report, not a form — it is not a source of data
    if text.count("Генотип") >= 3 and "Единицы" not in text:
        return None, {}      # genotyping, not measurement: there are no numeric results
    if isinstance(text, lab_pdf_tables.BloodReport):
        if text.problem or text.stamp != date:
            return None, {}
        return date, _checked_units(lab_pdf_tables.measurements(text, markers, source), markers, unit_issues)
    mat = _specimen(text)
    if mat == "blood" and not _BIOMAT.search(text) and any(
            row.section == "urinalysis" for row in getattr(text, "cells", ())):
        mat = "urine"
    tl = text.lower()
    # For this lab the method/panel is printed NOT in the body of the form but only in the file
    # name («(Ответ МС)» — LC-MS/MS, «(Ответ ИХЛА)», «(Ответ Иммунохимия)», «(Ответ ИСП)»).
    # Without the file name, form_require/form_exclude cannot tell the second method of the
    # same draw from the first, and keys such as *_immuno have nothing to bind them to a form.
    # macOS hands out file names in NFD («й» = и + U+0306), and then a form_require holding a
    # word with «й»/«ё» («Общий анализ», «Гормоны мочи ... ») never matches at all.
    hay = unicodedata.normalize("NFC", tl + " \n " + (source or "")).lower()

    def _form_ok(v):
        req = [x.lower() for x in core.marker_rules(v, "form_require")]
        exc = [x.lower() for x in core.marker_rules(v, "form_exclude")]
        if req and not any(x in hay for x in req):
            return False
        if exc and any(x in hay for x in exc):
            return False
        return True

    markers = {k: v for k, v in markers.items()
               if mat in ([v.get("specimen")] if isinstance(v.get("specimen"), str)
                          else (v.get("specimen") or ["blood"])) and _form_ok(v)}
    paired_assays = ("testosterone", "cortisol", "progesterone")
    # Use a method stated for this row, a standalone panel heading or the
    # file name. A different test mentioning its method is not a panel label.
    immuno = re.compile(r"\b(?:ихла|ифа|иммунохими\w*|иммуноанализ\w*|иммунотест\w*|immunoassay)\b", re.I)
    panel_immuno = (immuno.search(Path(source or "").name) or
                    any(immuno.fullmatch(line.strip()) for line in tl.splitlines()))
    if _STOOL_FORM.search(text) or _OCCULT_FORM.search(text):
        # Word-based stool forms: the general numeric collector finds nothing here
        # (except pH), so this branch parses them whole and returns straight away.
        # Numeric counts cannot populate ordinal scores. Keep other independently
        # named rows and report the unsupported count at the import boundary.
        return date, _parse_stool(text, markers, audit=True, evidence=evidence)
    if _DYSB_FORM.search(text):
        # This form writes its result its own way (powers of ten) — the general collector
        # does not apply and would give garbage («10» out of «10^6»), so the branch returns.
        return date, _parse_dysb(text, markers)
    lines = _logical_result_lines(text)
    challenge_phases = set()
    for line in lines:
        if _CHALLENGE_HEADING.search(line):
            challenge_phases.add("post" if _POST_LOAD.search(line) else "unspecified")
    document_post_load = challenge_phases == {"post"}
    # Some extracted reports put the cortisol interval column before its row.
    # Move explicit time-of-day rows only when the next result is cortisol.
    for i in range(len(lines) - 1, -1, -1):
        heading = re.match(r"\s*(?:кортизол|cortisol)\b", lines[i], re.I)
        if not heading:
            # The reader can flatten two printed columns into the same text line.
            # Move a complete morning/afternoon block under the right-hand cortisol
            # result, retaining the left-hand measurements on all three lines.
            cortisol = _CORTISOL_RESULT.search(lines[i])
            following = lines[i + 1:i + 3]
            periods = [m for line in following if (m := _CORTISOL_PERIOD.search(line))]
            if (cortisol and _RANGE.search(lines[i][:cortisol.start()])
                    and len({p.group(1).lower() for p in periods}) == 2):
                left_column = [line[:p.start()].rstrip() for line, p in zip(following, periods)]
                lines[i:i + 3] = [lines[i][:cortisol.start()].rstrip(), cortisol.group(),
                                  *(p.group() for p in periods), *(line for line in left_column if line)]
            continue
        j = i
        while j and re.match(r"\s*(?:до|после)\s+полудня\s*:?\s*\d", lines[j - 1], re.I):
            j -= 1
        if j != i:
            lines[j:i + 1] = [lines[i], *lines[j:i]]
    found: Dict[str, Any] = {}

    ambiguous: set[str] = set()
    duplicates: set[str] = set()
    printed_rows: dict = {}

    def _wrapped_tail(i: int) -> str:
        if audit_rows:
            return ""  # A number on a neighbouring row is not a witness.
        for j in (i + 1, i - 1):
            if 0 <= j < len(lines):
                if _VALUE_LINE.match(lines[j]):
                    return lines[j]
        return ""

    def _mask(t: str) -> str:
        """Mask everything in the row tail that is NOT the result, preserving positions:
        numbers inside units («10^9/л», «109/л», «10*12/л») and reference ranges («1,78 - 6,04»).
        Without this the parser takes «10» from a unit, or the lower bound, instead of the result."""
        out = t
        for rx in (_UNITNUM, _NAMENUM, _AGERANGE):
            out = rx.sub(lambda mm: " " * (mm.end() - mm.start()), out)
        pos = 0
        while True:
            sp = _range_span(out, pos)
            if not sp:
                break
            out = out[:sp[0]] + " " * (sp[1] - sp[0]) + out[sp[1]:]
            pos = sp[1]
        return out

    def _pick(masked: str, pl, raw: str = "") -> Optional[re.Match]:
        """The result number from the row tail. With plausible, the first one falling into the
        physiological range is taken (that is how the «абс.» and «%» columns of same-named rows
        are separated). Without plausible — the first «clean» number (the previous behaviour).

        A result printed with a SPACE as the thousands mark («1 250,0») has two readings,
        1 and 1250, and the first clean number is the wrong one: a ferritin of 1250 was
        stored as 1. The two are told apart by evidence, never by guessing: the
        physiological range when the marker has one, otherwise the reference range
        printed on the same row — the reading nearer to it (on a ratio scale) wins.
        With neither, the row is not read at all: a refusal, not a plausible number."""
        for mt in _CLEAN.finditer(masked):
            th = _TH_AT.match(masked, mt.start())
            if th and th.end() > mt.end():
                small, big = _to_float(mt.group(1)), _to_float(th.group(1))
                if pl is not None:
                    ins, inb = pl[0] <= small <= pl[1], pl[0] <= big <= pl[1]
                    if inb and not ins:
                        return th
                    if ins and not inb:
                        return mt
                sp = _range_span(raw) if raw else None
                if not sp:
                    return None
                lo = sp[2] if sp[2] > 0 else sp[3]
                hi = sp[3] if sp[3] > 0 else sp[2]

                def _far(x: float) -> float:
                    if x <= 0 or lo <= 0:
                        return float("inf")
                    return 0.0 if lo <= x <= hi else abs(math.log(x / (lo if x < lo else hi)))
                return th if _far(big) < _far(small) else mt
            if pl is None or pl[0] <= _to_float(mt.group(1)) <= pl[1]:
                return mt
        return None

    def _occ(hay: str, needle: str):
        """Every occurrence of the name in the row (two-column forms repeat it twice).

        For LATIN names the match must stand on a word boundary. Without that a short
        acronym is caught inside a foreign word, and a number from an entirely different
        assay lands in the profile. A real case: «homa» was found inside «Chlamydia
        trac-HOMA-tis», and an antibody titre row produced a phantom HOMA-IR point.
        Cyrillic names are long and not exposed to this — the rule leaves them alone.
        """
        ascii_name = (needle.isascii() or needle[-1:].isdigit()
                      or (len(needle) <= 5 and not any(c.isspace() for c in needle)))
        matched_hay, matched_needle = _name_key(hay), _name_key(needle)
        out, j = [], matched_hay.find(matched_needle)
        while j >= 0:
            negated = matched_hay[:j].endswith(tuple(_name_key(p) for p in ("не-", "не ", "non-", "non ")))
            if not ascii_name:
                # Cyrillic names need a LEFT boundary too. «Cyrillic names are long» held
                # for the dictionary and not for the language, which builds new analytes
                # by prefixing old ones: «преальбумин» and «микроальбумин» were read as
                # albumin, «макропролактин» as prolactin, and «холестерин не-ЛПВП» as HDL
                # — a different number stored under a marker it is not. The right side
                # stays open because Russian declines the name («глюкозы», «ферритина»).
                before = hay[j - 1] if j > 0 else " "
                if not before.isalpha() and not negated:
                    out.append(j)
            else:
                before = hay[j - 1] if j > 0 else " "
                end = j + len(needle)
                after = hay[end] if end < len(hay) else " "
                # …with one exception, and it is the English plural. A form prints
                # «Triglycerides», «Platelets», «Monocytes»; the dictionary holds
                # the singular, because that is the form the analyte has a name
                # in. The boundary rule then rejects the match on the trailing
                # «s» and the marker is silently never found — which is how the
                # English base panel could be complete and still not parse an
                # English row. A trailing «s» followed by a non-letter is still a
                # word boundary; «eos» inside «eosinophil» is not, because what
                # follows the s there is a letter.
                if after == "s" and not (hay[end + 1] if end + 1 < len(hay) else " ").isalnum():
                    after = " "
                if not (before.isalnum() or after.isalnum()) and not negated:
                    out.append(j)
            j = matched_hay.find(matched_needle, j + 1)
        return out

    from . import lab_cells
    microscopy = lab_cells.microscopy_lines(text, date)
    for i, ln in enumerate(lines):
        if ln in microscopy or not any(c.isalpha() for c in ln):
            continue
        low = ln.lower()
        # Explanatory thresholds, ratio denominators and stage numbers are not readings.
        if (re.match(r"^(?:комментари[ий] к пробе: концентрация ферритина выше |"
                     r"(?:комментари[ий] к пробе: )?холестерин лпнп: уровень [<≤]|"
                     r"\d+ стадия(?: [а-яa-z])?:.*(?:кортизол|дгэа))", low)):
            continue
        if _CHALLENGE_HEADING.search(low):
            continue
        post_load = bool(_POST_LOAD.search(low)) or (document_post_load and not
                     re.search(r"до нагрузк\w*|натощак|fasting|pre[- ]load", low))
        # 1) for every key — the LONGEST matching name and ALL of its occurrences
        hits = {}
        d3 = _D3_LABEL.search(ln) if "d3" in low and not _D3_MIX.search(ln) else None
        for key, spec in markers.items():
            if key == "est_2ohe_sum" and re.match(r"^\(2-ohe1\+2-ohe2\)\s*/", low):
                continue
            if key == "vitamin_d" and (d3 or re.search(r"\bd2\b", low) and not re.search(
                    r"d2\s*\+\s*d3|d3\s*\+\s*d2|суммар|общий|total", low)):
                continue
            if key == "vitamin_d3_25oh" and d3:
                hits[key] = (len(d3[0]), d3[0], [d3.start()])
                continue
            if key in {"glucose", "insulin", "glucose_post_load", "insulin_post_load"}:
                if key.endswith("_post_load") != post_load:
                    continue
            row_required = core.marker_rules(spec, "row_require")
            if row_required and not any(_name_key(x) in _name_key(low) for x in row_required):
                continue
            if any(_name_key(x) in _name_key(low) for x in core.marker_rules(spec, "exclude")):
                continue
            best = None
            names = core.marker_rules(spec, "names")
            if key in {"glucose_post_load", "insulin_post_load"}:
                names.extend(core.marker_rules(markers.get(key.removesuffix("_post_load"), {}), "names"))
            for syn in names:
                pos = _occ(low, syn)
                if pos and (best is None or len(syn) > best[0]):
                    best = (len(syn), syn, pos)
            if best:
                hits[key] = best
        if not hits:
            continue
        for base in paired_assays:
            other = base + "_immuno"
            if other not in markers or not (base in hits or other in hits):
                continue
            method = lines[i + 1].strip() if i + 1 < len(lines) else ""
            marked = (panel_immuno or immuno.search(ln) or
                      (method.casefold().startswith("метод") and immuno.search(method)))
            if marked and other in hits:
                hits.pop(base, None)
            else:
                hits.pop(other, None)
        # 1a) two names joined by «/» or «:» are one printed RATIO, not two values.
        #     «Фенилаланин (Phe)/Тирозин (Tyr)  1,13» used to give tyrosine 1.13 —
        #     a value forty times below its range, read off a line that holds no
        #     tyrosine at all (task 68). Neither name takes such a line; a ratio
        #     key whose own name covers it still does.
        if "/" in low or ":" in low:
            every = {}
            for key, spec in markers.items():
                for syn in core.marker_rules(spec, "names"):
                    pos = _occ(low, syn)
                    if pos and (key not in every or len(syn) > every[key][0]):
                        every[key] = (len(syn), syn, pos)
            joined = set(every) - set(_drop_ratio_components(low, every))
            hits = {k: v for k, v in hits.items() if k not in joined}
            if not hits:
                continue
        # 2) a longer name beats a shorter one ONLY when they compete for the same text,
        #    i.e. the short one is a substring of the long one («тестостерон свободный»
        #    beats «тестостерон»). Lengths used to be compared across the whole row, and in
        #    two-column element forms («Бериллий (Be) … Кадмий (Cd) …») a long name from the
        #    first column silenced the marker of the second: cadmium, lead, titanium, zinc,
        #    chromium, mercury and cobalt were not extracted at all and silently dropped out.
        #    A tie on one name between a pair of keys (e.g. «нейтрофилы» — % and abs.):
        #    BOTH are taken, the columns are separated by require + plausible.
        for key, (_l, syn, pos) in hits.items():
            if any(_l < o[0] and _name_key(syn) in _name_key(o[1]) for k2, o in hits.items() if k2 != key):
                continue
            spec = markers[key]
            if spec.get("standalone_result_unit"):
                continue
            # The qualifier window: when the value is already printed on this row, the
            # qualifier stands on the VERY next row («…антиген <value> нг/мл 0,000 - 2,000» ⏎
            # «(ПСА общий)»); when the row holds only a broken name, the next one is taken by
            # the value and the qualifier comes one row further. A wider window is not
            # allowed: in the «Онкомаркеры» form the rows of total and free PSA stand side by
            # side, and total PSA cut itself off by the word «свободный» from the next row.
            nxt = " ".join(lines[i + 1:i + 2 if any(c.isdigit() for c in ln) else i + 3]).lower()
            if any(x in nxt for x in core.marker_rules(spec, "next_exclude")):
                continue
            nreq = [r.lower() for r in core.marker_rules(spec, "next_require")]
            if audit_rows and key == "psa_free" and "свободн" in syn:
                nreq = []  # The qualifier is part of this exact name.
            if nreq and not any(x in nxt for x in nreq):
                continue
            req = [r.lower() for r in core.marker_rules(spec, "require")]
            pl = spec.get("plausible")
            # units: {unit substring: multiplier to the key's canonical unit}. It works both as
            # a gate (none of the units present in the segment — the row is not ours) and as a
            # conversion: labs changed units between years (apolipoprotein B мг/дл vs г/л,
            # folic acid нг/мл vs нмоль/л) — without this one and the same series breaks apart.
            units = spec.get("units") or {}
            # A segment = the text from an occurrence of the name to the next one (or to the
            # end). That way, in a row «Нейтрофилы % 45 45-70 Нейтрофилы 109/л 3,4 1,8-6,6»,
            # the «%» column and the «10^9/л» column are parsed independently, each by its key.
            segs = [ln[p + len(syn):(pos[j + 1] if j + 1 < len(pos) else len(ln))]
                    for j, p in enumerate(pos)]
            got = None
            pedi_hit = False
            for seg in segs:
                sl = seg.lower()
                fac = 1.0
                if units:
                    best_u = None
                    for u, f in units.items():
                        if u.lower() in sl and (best_u is None or len(u) > len(best_u)):
                            best_u, fac = u, f
                    if best_u is None:
                        continue    # the unit of this marker is not in the segment
                elif req and not any(x in sl for x in req):
                    continue        # wrong column / wrong unit
                ru = None if units else _row_unit(spec, sl)
                if ru and ru[0] == "refused":
                    continue        # printed in a unit this marker cannot be converted from
                pediatric = _PEDI.search(seg)
                if pediatric and not _CLEAN.search(seg[:pediatric.start()]):
                    pedi_hit = True
                    continue        # the segment holds only paediatric/female references
                nm = _pick(_mask(seg), pl, seg)
                if nm:
                    got = (nm, seg, fac, ru[1] if ru else None)
                    break
            if spec.get("value_below"):
                # The name is broken by a wrap, and the tail of the FIRST row holds numbers
                # from the neighbouring columns («:: 4% - 8% указывает на средний риск»), so
                # the usual wrap recovery does not fire: the result is printed separately on
                # the next row. The only such case is «Индекс омега-3 (ЭПК+ДГК : ЖК)».
                tail = _wrapped_tail(i)
                ru = _row_unit(spec, tail.lower())
                if ru and ru[0] == "refused":
                    tail = ""
                nm = None if (not tail or _is_legend(tail)) else _pick(_mask(tail), pl, tail)
                got = (nm, tail, 1.0, ru[1] if ru else None) if nm else None
            if got is None and (pedi_hit or not any(c.isdigit() for c in segs[0])):
                # The name is broken by a wrap — the value is printed on the neighbouring row.
                # This path used to be closed by the condition `not req and not units`, so any
                # marker with a gate stayed unreachable: «Простатспецифический антиген» ⏎
                # «<value> 0,00 - 2,00» ⏎ «(ПСА общий)» (require) and «Витамин 25-ОН D» ⏎
                # «<value> нг/мл» (units) were extracted from no form at all. Now the gates are
                # applied to THE TAIL ITSELF: units works both as a check and as a multiplier,
                # require as a check. Plus the run on pedi_hit: when ALL segments of the row
                # turned out to be paediatric references («ФСГ … Девочки …»), the result is
                # looked for in the wrapped tail as well.
                tail = _wrapped_tail(i)
                sl = tail.lower()
                fac = 1.0
                ok = bool(tail)
                if ok and units:
                    best_u = None
                    for u, f in units.items():
                        if u.lower() in sl and (best_u is None or len(u) > len(best_u)):
                            best_u, fac = u, f
                    ok = best_u is not None
                elif ok and req and not any(x in sl for x in req):
                    ok = False
                ru = None if (units or not ok) else _row_unit(spec, sl)
                if ru and ru[0] == "refused":
                    ok = False
                if ok and (_PEDI.search(tail) or _is_legend(tail)):
                    ok = False
                if ok:
                    nm = _pick(_mask(tail), pl, tail)
                    if nm:
                        got = (nm, tail, fac, ru[1] if ru else None)
            if got is None:
                continue
            nm, tail, fac, from_unit = got
            rl = rh = None
            rest = _AGERANGE.sub(lambda mm: " " * (mm.end() - mm.start()), tail)[nm.end():]
            rest = re.sub(r"\(\s*\d{1,2}[.:]\d{2}\s*[-–—]\s*\d{1,2}[.:]\d{2}\s*\)", "", rest)
            sp = _range_span(rest)                      # the range is SOUGHT after the value
            if sp:
                rl, rh = sp[2] * fac, sp[3] * fac
            else:
                # A ONE-SIDED corridor on the result row: «Холестерин 5,6 ммоль/л < 5,2»,
                # «… до 5,2», «HDL 1,4 > 1,0». The block reader below understood these; the
                # row itself did not, so the commonest lipid and tumour-marker layout
                # arrived with no corridor at all and a high cholesterol read as unflagged.
                # An age («до 18 лет») is a group label, not a bound.
                one = _ROW_UPPER.search(rest)
                if one and not _AGE_AFTER.match(rest, one.end()):
                    rh = _to_float(one.group(1)) * fac
                else:
                    one = _ROW_LOWER.search(rest)
                    if one and not _AGE_AFTER.match(rest, one.end()):
                        rl = _to_float(one.group(1)) * fac
            # A multi-line reference: when the range on the result row is labelled with the
            # WRONG group (female, paediatric, a foreign age span), the first fitting row of
            # the block below is taken. Example: «17-ОН-прогестерон <value> Новорожденные
            # (до 7 дней): 1,20 - 7,80» → descend to «Мужчины (старше 18): < 4,20».
            o_sex, o_age = _owner(on=date or "")
            row_fits = _row_fits(tail[nm.end():], o_sex, o_age)
            following = []
            between_results = False
            for reference_line in lines[i + 1:i + 10]:
                if any(_occ(reference_line.lower(), name)
                       for entry in markers.values() for name in core.marker_rules(entry, "names")):
                    between_results = any(line.strip() for line in following)
                    break
                following.append(reference_line)
            # A detached interval between two values can be printed ABOVE
            # the second one. A matching demographic alone cannot bind it.
            detached = (between_results and not _ROW_LABEL.match(rest) and
                        not any(_BLOCK_HEAD.match(line) for line in following))
            uncertain_limits = False
            # Descend into the block below when the row's own range belongs to
            # somebody else, AND ALSO when the row printed no range at all — many
            # forms put the value on one line and the whole reference block under
            # it, and that case used to end with no corridor at any cost.
            if (rl is None and rh is None) or not row_fits:
                rl = rh = None
                fits = _fitting_rows(following, o_sex, o_age)
                uncertain_limits = detached and bool(fits)
                # «The only applicable row», not «the first row that passed».
                # Taking the first is how a woman who is not pregnant was measured
                # against the second-trimester interval: several rows passed a flat
                # filter and the earliest won. When more than one row fits, the
                # form is ambiguous to us and the point keeps no range — the
                # project's own rule, and the one the report quoted back at us.
                if len(fits) == 1 and not detached:
                    rl, rh = fits[0]
                    rl = rl * fac if rl is not None else None
                    rh = rh * fac if rh is not None else None
            if row_fits and rl is None and rh is None and i + 1 < len(lines):
                bare = re.fullmatch(r"\s*" + _NUM_ANY + r"\s*[-–—]\s*" + _NUM_ANY + r"\s*", lines[i + 1])
                # In numbered amino/organic acid tables the lab may centre
                # the interval inside the wrapped name of the same assay.
                if bare and detached and i + 2 < len(lines) and re.match(r"\s*\d+\.\s+", ln):
                    suffix = {"aa_aaba": "кислота (aaba)", "aa_gaba": "кислота (gaba)",
                              "oa_2hydroxyisovaleric": "(2-гидроксиизовалериановая кислота)"}.get(key)
                    if suffix and lines[i + 2].strip().casefold() == suffix:
                        detached = False
                if bare and detached:
                    uncertain_limits = True
                elif bare:
                    limits = _row_limits(lines[i + 1])
                    rl, rh = (b * fac if b is not None else None for b in limits)
            val = _to_float(nm.group(1)) * fac
            if from_unit:
                # Value and corridor through the one law that knows factors AND formulas.
                cv = core.convert_to_canonical(spec, from_unit, val)
                if not cv.get("ok"):
                    continue
                val = cv["value"]
                bounds = []
                for b in (rl, rh):
                    cb = core.convert_to_canonical(spec, from_unit, b) if b is not None else None
                    bounds.append(cb["value"] if cb and cb.get("ok") else None)
                rl, rh = bounds
            if fac != 1.0:
                from .lab_cells import rounded
                val, rl, rh = rounded(val), rounded(rl), rounded(rh)
            cens = None
            # A BOUND PRINTED INSTEAD OF A NUMBER («< 0,09 нмоль/л») used to lose its sign on this
            # path: `_VALUE_LINE` strips a leading «<» and the general collector never looked for
            # one, so «below the limit of quantification» was stored as if it had been measured AT
            # that limit. The two special parsers (dysbacteriosis, titres) had the sign; ordinary
            # forms — the majority — did not. Found 08.09.2026 on the owner's own estradiol: the
            # form prints «< 0,09», the profile held a bare 0,09, and four earlier points of the
            # same series sit at exactly 0,09 for what is most likely the same reason. The engine
            # was ready for this all along (`_flag_value` takes `censored`); only the reading was
            # missing. The sign is taken from the text IMMEDIATELY BEFORE the value, so a «<» that
            # belongs to a reference column further along the row cannot be mistaken for it.
            mpre = re.search(r"([<>]=?|[≤≥])\s*$|\b(не\s+более|не\s+менее|менее|более)\s*$",
                             tail[:nm.start()], re.IGNORECASE)
            if mpre:
                w = (mpre.group(1) or mpre.group(2) or "").lower().replace("\u00a0", " ")
                w = " ".join(w.split())
                cens = core.lab_comparator(w)
            if spec.get("titer"):
                # A serological titre is printed as «< 1:10», not as a number. An ordinary parse
                # takes «1» out of «1:10» — a meaningless number (the numerator of the dilution,
                # not the result). The dilution's DENOMINATOR (10) is stored with the censoring
                # sign «<»: «titre below 1:10» = not detected, so the series is comparable between draws.
                tm = re.search(r"(<|>|менее|более)?\s*1\s*:\s*(\d+)", tail[nm.end():] or tail)
                if tm:
                    val = float(tm.group(2))
                    pre = (tm.group(1) or "").lower()
                    cens = "<" if pre.startswith(("<", "менее")) else (
                        ">" if pre.startswith((">", "более")) else None)
            renal_method = _renal_method(ln) if key == "egfr_ckdepi" else None
            if key in {"pdw", "hbs_ab", "cortisol_saliva", "rheumatoid_factor"}:
                row_units = {core.unit_identity(u) for u in re.findall(
                    r"(?<!\w)(?:м?МЕ/мл|Ед/мл|m?IU/mL|U/mL|нмоль/л|нг/мл|nmol/L|ng/mL|фл|fL)(?!\w)|%",
                    tail, re.I)}
                if len(row_units) > 1:
                    if unit_issues is not None:
                        unit_issues.append(key)
                    ambiguous.add(key)
                    continue
            printed_rows.setdefault(key, []).append((ln, syn, val, cens, renal_method))
            if key in found:
                if spec.get("unit_from_form"):
                    from .lab_changes import compatible
                    if not compatible(key, _printed_unit(tail, nm.end())):
                        continue
                prior = found[key]
                if (prior["value"] != val or prior.get("censored") != cens
                        or prior.get("method") != renal_method
                        or (spec.get("unit_from_form") and prior.get("unit") != _printed_unit(tail, nm.end()))):
                    duplicates.add(key)
                elif audit_rows:
                    ambiguous.add(key)
                elif (prior.get("ref_low"), prior.get("ref_high")) != (rl, rh):
                    prior.update(ref_low=None, ref_high=None, reference_withheld=True)
                continue
            if audit_rows:
                split_units = (len(pos) == 2 and sum(any(u in seg.lower() for u in req) for seg in segs) == 1
                               and spec.get("unit") in {"%", "10*9/L"})
                exact = ((len(pos) == 1 or split_units) and tail in segs and
                         _audit_unit(spec, tail, nm, val, native=evidence is not None))
                if (not exact
                        or (key == "psa_free" and "/" in tail.split(str(nm.group(1)), 1)[0])):
                    ambiguous.add(key)
                    continue
                if evidence is not None:
                    evidence[key] = ln
            found[key] = {"value": val,
                          "ref_low": rl, "ref_high": rh}
            if renal_method:
                found[key]["method"] = renal_method
            if spec.get("unit_from_form"):
                from .lab_changes import compatible
                printed = _printed_unit(tail, nm.end())
                if not compatible(key, printed):
                    del found[key]
                    if unit_issues is not None:
                        unit_issues.append(key)
                    continue
                found[key]["unit"] = printed
                if key == "vitamin_d3_25oh":
                    if printed not in ("ng/mL", "nmol/L"):
                        del found[key]
                        if unit_issues is not None:
                            unit_issues.append(key)
                        continue
                    found[key]["source_record"] = {"unit": printed, "assay": "25-OH D3"}
            context = printed_context(rest, following, date or "", _to_float(nm.group(1)),
                                      censored=cens, text_key=key)
            if not context and row_fits and not sp and (rl is None) != (rh is None):
                match = (_ROW_UPPER if rh is not None else _ROW_LOWER).search(rest)
                if match and match[0][0] in "<>≤≥" and not _AGE_AFTER.match(rest, match.end()):
                    op = match[0][:match.start(1) - match.start()].strip()
                    found[key].setdefault("source_record", {})["relation"] = core.lab_comparator(op)
            if uncertain_limits and not context:
                found[key]["reference_withheld"] = True
            if context:
                selected = context.pop("selected_range", None)
                if selected and from_unit:
                    selected = tuple(core.convert_to_canonical(spec, from_unit, b)["value"]
                                     if b is not None else None for b in selected)
                found[key].update(context)
                found[key]["ref_low"], found[key]["ref_high"] = (
                    tuple(b * fac if b is not None else None for b in selected) if selected else (None, None))
                if not selected:
                    found[key]["reference_withheld"] = True
            if key == "aldosterone" and re.search(
                    r"ходьб|поко[йея]|л[её]жа|стоя\b|реб[её]н|новорожд", " ".join(
                        [*lines[max(0, i - 5):i], rest, *following]), re.I):
                found[key].update(ref_low=None, ref_high=None, reference_withheld=True)
            if (found[key]["ref_low"] is None and found[key]["ref_high"] is None and
                    (not row_fits or any(_ROW_ALIEN.search(line) or _ROW_LABEL.match(line)
                                         for line in (rest.strip(), *following)))):
                found[key]["reference_withheld"] = True
            if cens:
                found[key]["censored"] = cens
    # Some wrapped immunoassays print the unit before the result on its own
    # row. References beginning with < or > are not result candidates.
    for key, spec in markers.items():
        unit = spec.get("standalone_result_unit")
        if audit_rows or not unit or not any(name.casefold() in text.casefold()
                               for name in core.marker_rules(spec, "names")):
            continue
        pattern = re.compile(r"^\s*(?:" + re.escape(unit).replace(r"\/", r"\s*/\s*") +
                             r"\s+(" + _NUM + r")|(" + _NUM + r")\s+" + re.escape(unit) +
                             r")\s*$", re.I | re.M)
        values = {_to_float(m.group(1) or m.group(2)) for m in pattern.finditer(text)}
        if len(values) == 1:
            found[key] = {"value": values.pop(), "unit": unit,
                          "ref_low": None, "ref_high": None}
    for key in duplicates.copy():
        if key in ambiguous or key not in found:
            continue
        rows = _ordered_text_rows(printed_rows[key], text, date, _result_specimen(text), markers[key])
        if lab_pdf_tables.select_first(found[key], rows):
            duplicates.discard(key)
    for key in ambiguous:
        found.pop(key, None)
    from .lab_cells import supplement
    supplement(text, date, markers, found, duplicates, _result_specimen(text), audit_rows,
               extra=microscopy.values())
    if conflicts is not None:
        conflicts.update(duplicates)
    for key in duplicates:
        found.pop(key, None)
    from hashlib import sha256
    for value in found.values():
        value['form_id'] = sha256(text.encode('utf-8')).hexdigest()
    specimen = _result_specimen(text)
    if specimen:
        for value in found.values():
            value.update(specimen=specimen, specimen_source='form_header')
    return date, _checked_units(found, markers, unit_issues)


def _checked_units(found, markers, issues):
    # Both the value and the printed interval have already been converted.
    # A tenfold mismatch of the entire scale requires the original report.
    point = found.get("mchc")
    if point:
        spec = markers["mchc"]
        floor = spec.get("ref_low")
        values = [point.get(k) for k in ("value", "ref_low", "ref_high")]
        if floor and all(v is not None and 0 < v < floor / 2 for v in values):
            del found["mchc"]
            if issues is not None:
                issues.append("mchc")
    return found


def _printed_unit(tail: str, end: int) -> str:
    """Only a unit printed in the result segment, never a default.

    Recognition-only entries have no chosen canonical unit or conversion. A
    form's spelling resolves through the existing label table, with factor one.
    A missing/unknown unit remains absent and the writer refuses it explicitly.
    """
    candidates = []
    for code, entry in core._read_knowledge_raw("units.json").get("units", {}).items():
        for surface in [code, *(entry.get("label") or {}).values(), *entry.get("synonyms", [])]:
            if isinstance(surface, str) and surface and not surface.isdecimal():
                candidates.append((surface, code))
    # Many forms put the reference interval between the result and its unit.
    # Search only this already selected result segment, never neighbouring rows.
    # Longest spellings consume their shorter substrings (ng/mL is not g/mL).
    segment = tail[end:]
    # A second recognised analyte starts another table cell. Its unit cannot
    # complete the preceding result, even when PDF extraction joins the cells.
    for spec in core.lab_markers().get("markers", {}).values():
        for name in core.marker_rules(spec, "names"):
            hit = re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", segment, re.IGNORECASE)
            if hit:
                segment = segment[:hit.start()]
    codes = set()
    for surface, code in sorted(candidates, key=lambda item: len(item[0]), reverse=True):
        pattern = r"(?<![\w/])" + re.escape(surface) + r"(?![\w/])"
        if re.search(pattern, segment, re.IGNORECASE):
            codes.add(code)
            segment = re.sub(pattern, " ", segment, flags=re.IGNORECASE)
    return next(iter(codes)) if len(codes) == 1 else ""


_LABEL_ROW = re.compile(r"^\s*([А-ЯЁA-Z][^\n]{2,90}?)\s+"
                        r"(?:[<>]?\s*)?\d+(?:[.,]\d+)?\s+([А-Яа-яA-Za-z%/^*]+[^\s]*)")


def unresolved_rows(text, observations):
    """Keep unknown rows separate from parsed observations, even on a mixed form."""
    labels = {o["label"].casefold() for o in observations}
    issues = _unrecognised_labels(text, limit=None)
    if not isinstance(text, lab_pdf_tables.BloodReport):
        return [r for r in issues if r["label"].casefold() not in labels]
    out = []
    for issue in issues:
        candidates = [r for r in text.rows if r.page == issue.get("page") and
                      r.label[:120] == issue["label"] and r.unit[:32] == issue.get("unit")]
        if not candidates or not all(any(
                o["label"] == row.label and o["result_text"] == row.result
                and row.page in (o.get("source_record") or {}).get("pages", ()) for o in observations)
                for row in candidates):
            out.append(issue)
    return out


def _unrecognised_labels(text: str, limit: Optional[int] = 12):
    """The printed LABELS of rows that look like results and matched no marker.

    Labels and units only. Not the values — a proposal for the dictionary is
    about what a row is called, and the patient's numbers have no business
    leaving the machine or entering a draft. This is the raw material task 80
    turns into a proposed dictionary entry, and on its own it already replaces
    «19 files went past in silence» with a list a person can read.
    """
    if isinstance(text, lab_pdf_tables.BloodReport):
        return text.unknown[:limit]
    markers = core.lab_markers().get("markers", {})
    specimen = _specimen(text)
    known = []
    for spec in markers.values():
        materials = spec.get("specimen") or ["blood"]
        if specimen not in ([materials] if isinstance(materials, str) else materials):
            continue
        known.extend(_name_key(x) for x in core.marker_rules(spec, "names"))
    out = []
    for ln in _logical_result_lines(text):
        m = _LABEL_ROW.match(ln)
        qualitative = re.match(
            r"^\s*([А-ЯЁA-Z][^\n]{1,90}?)\s+"
            r"(?:не обнаружен[оаы]?|отсутству\w*|прозрачн\w*|темно[-–]желт\w*|"
            r"светло[-–]желт\w*|соломенно[-–]желт\w*|\d+\s*[-–]\s*\d+\s+в п/зр)",
            ln, re.IGNORECASE)
        if not m and qualitative:
            label = " ".join(qualitative.group(1).split())
            unit = "в п/зр" if "в п/зр" in ln else ""
        elif m:
            label = " ".join(m.group(1).split())
            unit = (m.group(2) or "").strip()
        else:
            continue
        low = label.lower()
        if re.match(r"^(?:не обнаружен[оаы]?|отсутству\w*|negative)\b", low):
            continue
        if any(k in _name_key(low) for k in known):
            continue
        if any(low.startswith(x) for x in ("дата", "пациент", "врач", "заказ", "адрес",
                                         "заявка", "стр.", "оборудование", "возраст",
                                         "address:", "passport:", "pasportnym stolom nomer",
                                         "request form", "certificate", "page ")):
            continue
        item = {"label": label, "unit": unit}
        if item not in out:
            out.append(item)
        if limit is not None and len(out) >= limit:
            break
    return out


#: What a folder of results actually holds. The walk used to be `rglob("*.pdf")`,
#: and that is a claim about the world rather than about this folder: a lab hands
#: out PDFs, but an export hands out CSV, a portal hands out TSV, and the PGP
#: corpus keeps a participant's measured values in
#: `hu…_phenotypes_2018.csv` — read as nothing at all, so the person's lab layer
#: stayed empty while their genome was read fine. Text files go to the same
#: parser: what makes a row a lab result is the row, not the container.
_TEXT_SUFFIXES = (".csv", ".tsv", ".txt", ".tab", ".md")

#: A text file bigger than this is not a lab form. The cap keeps a stray genome
#: export in the same folder from being read into memory as prose.
_TEXT_MAX_BYTES = 8 * 1024 * 1024


def _read_any(path: Path) -> Optional[str]:
    """The text of a result file, whatever kind it is. None = we cannot read it."""
    if path.suffix.lower() == ".pdf":
        return _read_pdf_or_raise(path)
    try:
        if path.stat().st_size > _TEXT_MAX_BYTES:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


#: A DELIMITED EXPORT IS A DIFFERENT KIND OF INPUT, and this is the whole reason
#: it gets its own reader instead of a wider date regex.
#:
#: A paper form is one draw: one date at the top, a column of analytes under it.
#: That shape is baked into `parse_report`, correctly, because that is how a form
#: is printed. A table is the other shape — every ROW is a measurement, with its
#: own date — and a person's export usually holds years of them. Reading it as a
#: form means either taking one date for all of it (a history flattened into a
#: day) or refusing the file (a history thrown away). Neither is acceptable, and
#: neither is a parser bug: they are the answers a form-shaped reader has.
#:
#: So: same dictionary, same unit gate, same rule that a corridor comes from the
#: document — a different arrangement of the page.
_TABLE_COLUMNS = {
    "date": ("date", "timestamp", "collected", "collection date", "draw date", "datetime",
             "date collected", "observation date", "дата", "дата забора"),
    "label": ("test", "analyte", "marker", "name", "test name", "component", "observation",
              "phenotype", "measurement", "item", "показатель", "тест", "анализ"),
    "value": ("result", "value", "result value", "numeric result", "результат", "значение"),
    "unit": ("unit", "units", "uom", "единица", "единицы", "ед. изм."),
    "range": ("reference range", "reference", "ref range", "normal range", "range",
              "референс", "референсные значения", "норма"),
}

_RANGE_TEXT = re.compile(r"(-?\d+(?:[.,]\d+)?)\s*(?:-|–|—|to|\.\.)\s*(-?\d+(?:[.,]\d+)?)")

#: `Rheumatoid factor - IU / mL` — a real export writes the unit INTO the label,
#: because a table with one value column has nowhere else to put it. Split off,
#: but only when the tail is a unit this project already knows: a dash is a
#: perfectly ordinary character in an analyte's name («HbA1c - IFCC», «anti-CCP»),
#: and guessing that the last words after a dash are a unit would rename markers.
#: The unit table is the authority; nothing here decides what looks like one.
_LABEL_UNIT = re.compile(r"^(?P<name>.+?)\s+[-–—]\s+(?P<unit>[^-–—]{1,24})$")


def split_label_unit(label: str):
    """(key, label, unit) for a row label that may carry its unit inside it.

    THE DICTIONARY DECIDES, not the shape of the string. A dash is an ordinary
    character in an analyte's name — «anti-CCP», «HbA1c - IFCC», «Complete Blood
    Count - Hematocrit» — so a rule like «everything after the last dash is a
    unit» would rename markers. Instead: the whole label is offered to the
    dictionary first; only if that fails is the tail cut off and the head offered
    again. The tail is called a unit exactly when doing so is what made the
    marker resolvable, which is the only evidence available and the only one
    needed.
    """
    raw = (label or "").strip()
    hit = core.resolve_marker(raw)
    if hit.get("key"):
        return hit["key"], raw, None
    m = _LABEL_UNIT.match(raw)
    if m:
        head = m.group("name").strip()
        hit = core.resolve_marker(head)
        if hit.get("key"):
            return hit["key"], head, m.group("unit").strip()
    return None, raw, None


def _column_map(header: list) -> dict:
    """Header cell → what it is. Unrecognised columns are simply not used."""
    out = {}
    for i, cell in enumerate(header):
        name = (cell or "").strip().strip('"').casefold()
        for role, spellings in _TABLE_COLUMNS.items():
            if role in out:
                continue
            if name in spellings or any(name.startswith(sp) for sp in spellings):
                out[role] = i
                break
    return out


def _number(raw: str):
    raw = re.sub(r"\s+[HL]$", "", str(raw).strip(), flags=re.I)
    # A lone comma before three digits can be a decimal or a thousands
    # separator. With no locale declared, neither interpretation is safe.
    raw = re.sub(r"^(?:[<>]=?|[≤≥])\s*", "", raw)
    if re.fullmatch(r"[+-]?\d{1,3},\d{3}", raw):
        return None
    try:
        value = float(raw.replace(",", "."))
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def parse_table(text: str, markers: dict, source: str = "") -> dict:
    """Rows of a delimited export → points, each with the date of its own row.

    Returns {ok, rows, points, unrecognised, reason}. `unrecognised` holds the
    labels no dictionary entry matched — the same material a dictionary proposal
    is built from, and never a guess: a row whose analyte cannot be named is not
    stored under an approximate name.
    """
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if len(lines) < 2:
        return {"ok": False, "reason": "not_a_table"}
    delimiter = "," if lines[0].count(",") > lines[0].count("\t") else "\t"
    reader = list(csv.reader(lines, delimiter=delimiter))
    if not reader:
        return {"ok": False, "reason": "not_a_table"}
    cols = _column_map(reader[0])
    if not all(k in cols for k in ("date", "label", "value")):
        return {"ok": False, "reason": "not_a_table", "columns": cols}
    points, unrecognised, refused, positions = [], [], [], []
    for number, row in enumerate(reader[1:], 2):
        if len(row) <= max(cols.values()):
            refused.append({"row": number, "reason": "incomplete_row"})
            continue
        raw_date = (row[cols["date"]] or "").strip().strip('"')
        label = (row[cols["label"]] or "").strip().strip('"')
        value = _number(row[cols["value"]])
        if not raw_date or not label or value is None:
            refused.append({"row": number, "reason": "invalid_or_ambiguous_value"})
            continue
        stamp = raw_date[:10] if _DATE_ROW.match(raw_date + ",") else None
        if not stamp:
            iso, _amb = english_date("collected " + raw_date)
            stamp = iso
        if not stamp:
            refused.append({"row": number, "reason": "invalid_date"})
            continue
        if len(raw_date) >= 16 and raw_date[10] in "T ":
            stamp = f"{stamp}T{raw_date[11:16]}"
        key, label, label_unit = split_label_unit(label)
        if not key or key not in markers:
            # The SAME shape the PDF path produces — `{label, unit}`. It used to
            # be a bare string here, and `format.ingest_report` reads `row["label"]`,
            # so a table with one unknown row crashed the whole report with
            # `'str' object has no attribute 'get'` — after the recognised rows
            # had already been stored. Seven points went in and the person saw a
            # traceback instead of them. One name, two shapes, and the renderer
            # could only be right about one of them; the shape is settled at the
            # source rather than defended against downstream.
            positions.append({"row": number, "date": stamp, "label": label, "unit": label_unit or None})
            unrecognised.append({"label": label, "unit": label_unit or None})
            continue
        low = high = None
        if "range" in cols and len(row) > cols["range"]:
            interval = row[cols["range"]] or ""
            m = None if _ROW_ALIEN.search(interval) else _RANGE_TEXT.search(interval)
            if m:
                low, high = _number(m.group(1)), _number(m.group(2))
        unit = (row[cols["unit"]].strip().strip('"') if "unit" in cols and len(row) > cols["unit"]
                else None) or label_unit
        comparator = re.match(r"[<>]=?|[≤≥]", row[cols["value"]].strip())
        points.append({"key": key, "label": label, "date": stamp, "value": value,
                       "unit": unit or None, "ref_low": low, "ref_high": high,
                       "censored": core.lab_comparator(comparator[0]) if comparator else None})
    seen, unique = set(), []
    for row in unrecognised:
        mark = (row["label"], row["unit"])
        if mark not in seen:
            seen.add(mark)
            unique.append(row)
    return {"ok": True, "rows": len(reader) - 1, "points": points, "unknown_positions": positions,
            "unrecognised": sorted(unique, key=lambda r: r["label"]), "source": source,
            "refused": refused}


def _carry_store_flags(out: Dict[str, Any], key: str, date: str, r: Dict[str, Any]) -> None:
    """What the store said about a point, carried into the importer's report.

    Two things the store can say, and both used to be lost on one of the two
    paths that write points. A doubling — one measurement at two resolutions —
    was detected by the store and dropped on the floor by the delimited-export
    path: the flag existed and the person was never shown it. A replacement —
    this write stood in for a point of the same day entered earlier — is the
    mirror case: a re-import that quietly swallows a hand entry is as silent as
    one that quietly doubles it. One function, so the two paths cannot drift
    apart again.
    """
    if r.get("resolution_mixed"):
        out.setdefault("resolution_mixed", []).append(
            {"marker": key, "date": date, "others": r["resolution_mixed"]})
    if r.get("replaced"):
        out.setdefault("same_day_replaced", []).append(
            {"marker": key, "date": r.get("date") or date, "replaced": r["replaced"]})
    if r.get("manual_retained"):
        out.setdefault("manual_retained", []).append(store.manual_retention(r))


def _inputs(folder: str) -> Dict[str, Any]:
    """Validate an import before either a local reader or a worker names a container."""
    # `Path("")` is the current directory. A caller that named no folder is
    # refused by name rather than served whatever the process happens to be
    # standing in — once that was the source tree, and the profile received
    # every PDF under it.
    if not (folder or "").strip():
        return {"ok": False, "error": _t("ingest_labs.folder_not_named")}
    try:
        root = core.user_selected_path(folder)
        resolved_root = root.resolve()
        if not core.patient_source_allowed("labs_docs", resolved_root):
            return {"ok": False, "reason": "source_claimed_by_another_patient", "error": _t("store.source_patient_conflict")}
    except (OSError, RuntimeError, ValueError):
        return {"ok": False, "error": _t("ingest_labs.folder_not_found", path=folder)}
    if not root.is_dir():
        return {"ok": False, "error": _t("ingest_labs.folder_not_found", path=root)}
    candidates = sorted(f for f in root.rglob("*")
                        if f.suffix.lower() in (".pdf", ".json") or f.suffix.lower() in _TEXT_SUFFIXES)
    if core.managed_patient_sources() and any(not core.patient_source_allowed("labs_docs", f) for f in candidates if f.is_symlink()):
        return {"ok": False, "reason": "source_claimed_by_another_patient", "error": _t("store.source_patient_conflict")}
    try:
        outside = any(not f.resolve().is_relative_to(resolved_root) for f in candidates)
    except (OSError, RuntimeError, ValueError):
        outside = True
    if outside:
        return {"ok": False, "reason": "source_outside_folder", "error": _t("ingest_labs.source_outside_folder")}
    files = [f for f in candidates if f.is_file()]
    if not files:
        return {"ok": False, "error": _t("ingest_labs.folder_empty", path=root)}
    ex = _ensure_extractor() if any(f.suffix.lower() == ".pdf" for f in files) else None
    if not ex and all(f.suffix.lower() == ".pdf" for f in files):
        # Only PDFs here and nothing to read them with: that is a refusal, and it
        # names the command. But it is no longer a refusal for the whole folder —
        # a CSV next to those PDFs is readable with no extractor at all.
        return {"ok": False, "error": _t("ingest_labs.no_pdf_reader")}
    return {"ok": True, "engine": ex, "files": files, "root": resolved_root}


def _seen_ingest_points(files: List[Path], manifest: Dict[str, float]) -> Dict[tuple, tuple]:
    """Restore method choices only from unchanged, completed files in this import.

    The witness is saved atomically with the point, not in a second checkpoint
    that could lag behind it. A manual replacement drops the witness.
    """
    unchanged = set()
    for f in files:
        try:
            rk, mt = core.manifest_lookup(manifest, f)
            if mt is not None and mt == f.stat().st_mtime:
                unchanged.add((rk, mt))
        except OSError:
            continue
    seen: Dict[tuple, tuple] = {}
    for key, marker in core.labs().get("markers", {}).items():
        for pt in marker.get("series", []):
            origin = pt.get("ingest_method")
            if not isinstance(origin, dict) or not isinstance(origin.get("path"), str):
                continue
            mtime, priority = origin.get("mtime"), origin.get("priority")
            if (isinstance(mtime, bool) or not isinstance(mtime, (int, float))
                    or type(priority) is not int or priority not in (1, 2)
                    or (origin["path"], mtime) not in unchanged):
                continue
            stamp, value = pt.get("date"), pt.get("value")
            if (not isinstance(stamp, str) or store.date_resolution(stamp) is None
                    or isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)):
                continue
            observation = (value, Path(origin["path"]).name, priority, stamp,
                           {**pt, "unit": marker.get("unit")})
            seen[(key, stamp)] = observation
            seen.setdefault((key, stamp[:10]), observation)
    return seen


def ingest(folder: str, force: bool = False,
           progress: Optional[Callable[[int, int, Optional[str]], None]] = None, *,
           dry_run: bool = False, approval: str = "") -> Dict[str, Any]:
    """The preview and the ordinary import follow the same parsing and storage rules."""
    from . import container, lab_changes
    if not dry_run and not approval:
        return _walk(folder, force, progress)
    from contextlib import nullcontext
    with container.pinned(), core.profile_write_lock() if approval else nullcontext():
        inputs = _inputs(folder)
        if not inputs["ok"]:
            return inputs
        changed = {"ok": False, "error": _t("archive.changed"), "points_added": 0}
        try:
            token = lab_changes.fingerprint(inputs["root"], inputs["files"], force)
            if approval:
                if dry_run or token != approval:
                    return changed
                return _walk(folder, force, progress)
            projection = lab_changes.Projection()
            result = _walk(folder, force, progress, projection)
            end = _inputs(folder)
            if not end["ok"] or lab_changes.fingerprint(end["root"], end["files"], force) != token:
                return changed
        except (OSError, ValueError):
            return changed
        return {**result, **projection.report(), "dry_run": True, "folder": str(folder), "force": force,
                "approval_token": token if result.get("ok") and not result.get("errors") else None,
                **lab_changes.preview_counts(result.get("import_counts")),
                "would_process_metrics": result.get("metrics_added", 0),
                "would_transcribe": result.get("source_rows_added", 0), "source_rows_added": 0,
                "points_added": 0, "observations_added": 0, "metrics_added": 0}


class _DrawBatch:
    """Resolve competing scalar results before writing a single one of them.

    Keep distinct timed draws. An undated time is only reconciled with a unique
    finer stamp. An earlier report may also repeat a value that the final
    report itself lists among its disputed rows.
    """
    def __init__(self, out, projection, previous, headers=None):
        self.headers = headers if headers is not None else {}
        from .lab_changes import ImportCounts
        self.out, self.projection = out, projection
        self.counts = ImportCounts()
        self.groups: dict[tuple, list[dict]] = {}
        self.retry: set[str] = set()
        self.entries: list[tuple[str, dict]] = []
        for (key, date), saved in previous.items():
            value, source, priority, stamp, fields = saved
            if date == stamp:
                self.groups[(key, stamp)] = [dict(value=value, source=source, priority=priority,
                                                  stamp=stamp, fields=fields, path=None)]

    def entry(self, path, **details):
        row = dict(file=Path(path).name, markers=[], **details)
        self.entries.append((path, row))
        return row

    def stage(self, path, mt, entry, key, date, value, *, priority=1, **fields):
        context = dict(fields.get("reference_context") or {})
        context.setdefault("ingest_method", {"path": path, "mtime": mt, "priority": priority})
        fields["reference_context"] = context
        self.groups.setdefault((key, date), []).append(dict(
            source=entry["file"], path=path, entry=entry, stamp=date, value=value,
            priority=priority, fields=fields))
        return {"ok": True, "pending": True}

    def ambiguous(self, path, key, stamp):
        self.groups.setdefault((key, stamp), []).append(dict(
            source=Path(path).name, path=path, stamp=stamp, ambiguous=True))

    def reject(self, key, row):
        if row["path"] is None:
            return
        self.retry.add(row["path"])
        self.out["not_ingested"].append({"file": row["source"], "marker": key,
            "date": row["stamp"], "reason": "point_refused",
            "detail": _t("ingest.batch_conflict", marker=core.marker_name({"key": key}), date=row["stamp"])})

    def _version_winner(self, key, rows, versions):
        """For comparable qualitative rows retain both versions and prefer the last export."""
        if (not key.startswith("stool_") or not versions or not versions[0]["preferred"]
                or core.lab_markers()["markers"][key].get("numeric")
                or any(len(v["pages"]) != 1 for v in versions)):
            return None
        candidates = {(r["fields"].get("reference_context") or {}).get("_report_digest"): r for r in rows}
        if (len(candidates) != len(rows) or set(candidates) != {v["source_sha256"] for v in versions}
                or len({(r["fields"].get("unit"), r["fields"]["reference_context"].get("method"),
                         r["fields"]["reference_context"].get("specimen")) for r in rows}) != 1):
            return None
        names = core.marker_rules(core.lab_markers()["markers"][key], "names")
        labels = {max((name for name in names if v["printed"].lower().startswith(name + " ")),
                      key=len, default="") for v in versions}
        if len(labels) != 1 or not all(labels):
            return None
        chosen = versions[0]
        winner = candidates[chosen["source_sha256"]]
        winner["fields"]["reference_context"]["source_record"] = {
            "label": labels.pop(), "pages": chosen["pages"], "draw_date": winner["stamp"],
            "competing_reports": versions}
        return winner

    def _ordered_winner(self, rows):
        """Permit only an exact reprint of an earlier result in the newer disputed report."""
        contexts = [r["fields"].get("reference_context") or {} for r in rows]
        records = [ctx.get("source_record") or {} for ctx in contexts]
        digests = [ctx.get("_report_digest") for ctx in contexts]
        if not all(d in self.headers for d in digests):
            return None
        headers = [self.headers[d] for d in digests]
        if len({h[0] for h in headers}) != 1 or any(r["stamp"] != headers[0][0][0] for r in rows):
            return None
        latest = max(h[1][0] for h in headers)
        top = [i for i, h in enumerate(headers) if h[1][0] == latest]
        winner = top[0]
        record = records[winner]
        choices = record.get("ordered_results")
        if not choices or any(digests[i] != digests[winner] for i in top):
            return None
        for other in records:
            if any(other.get(k) != record.get(k) for k in ("label", "unit", "draw_date", "material", "assay")):
                return None
            if not any((other.get("result"), other.get("reference")) == (c["result"], c["reference"])
                       for c in choices):
                return None
        return rows[winner]

    def finish(self, reports=None):
        # All files for these draws have now been read. Compare and save the
        # accepted numbers under one lock, including updates without additions.
        if self.projection is not None or not self.groups:
            return self._finish(reports)
        from . import container
        with container.pinned(), core.profile_write_lock():
            self._finish(reports)
            counts = self.counts.summary()
            if counts["points_added"] or counts["points_updated"]:
                store._write_json(store._path("labs.json"), self.buffer)
                core.reset_cache()
            container.gate()

    def _finish(self, reports):
        self.buffer = self.projection
        periods: dict[tuple, set[str]] = {}
        for key, stamp in self.groups:
            for size in (7, 10):
                if len(stamp) > size:
                    periods.setdefault((key, stamp[:size]), set()).add(stamp)
        for group, children in sorted(periods.items()):
            if group not in self.groups:
                continue
            key, date = group
            most_precise = max(children, key=len)
            coarse = self.groups.pop(group)
            if all(most_precise.startswith(child) for child in children):
                self.groups[key, most_precise].extend(coarse)
            else:
                for row in coarse:
                    self.reject(key, row)
        first: dict[tuple, dict] = {}
        for (key, date), candidates in self.groups.items():
            if not any(row["path"] is not None for row in candidates):
                continue
            if any(row.get("ambiguous") for row in candidates):
                for row in candidates:
                    self.reject(key, row)
                continue
            priority = max(row["priority"] for row in candidates)
            top = [row for row in candidates if row["priority"] == priority]
            # For equivalent readings keep the source with its warning, independent of file order.
            def evidence(row):
                ctx = row["fields"].get("reference_context") or row["fields"]
                return len(row["stamp"]), bool((ctx.get("source_record") or {}).get("ordered_results"))
            winner = max(top, key=evidence)
            spec = core.lab_markers()["markers"].get(key, {})
            def identity(row):
                fields = row["fields"]
                unit = fields.get("unit") or ""
                values = [row["value"], fields.get("ref_low"), fields.get("ref_high")]
                converted = [core.convert_to_canonical(spec, unit, v) if v is not None else None
                             for v in values]
                if all(c is None or c.get("ok") for c in converted):
                    unit = spec.get("unit") or unit
                    values = [c["value"] if c is not None else None for c in converted]
                return (core.unit_identity(unit), fields.get("censored") or None,
                        (fields.get("reference_context") or {}).get("method"), *values)
            target = identity(winner)
            versions = (reports or {}).get((key, date))
            selected = self._version_winner(key, candidates, versions) if versions else None
            if selected:
                winner = selected
                target = identity(winner)
            elif any(identity(other) != target for other in top):
                chosen = self._ordered_winner(top)
                if chosen is None:
                    for row in candidates:
                        self.reject(key, row)
                    continue
                winner = chosen
                target = identity(winner)
            for other in candidates:
                if (selected or other["priority"] < priority) and identity(other) != target:
                    self.out["conflicts"].append({"marker": key, "date": date, "kept": winner["value"],
                        "kept_from": winner["source"], "other": other["value"], "other_from": other["source"]})
            path = winner["path"]
            if path is None:
                continue
            day = date[:10]
            event = {"at": date, "value": winner["value"], "from": winner["source"]}
            earlier = first.setdefault((key, day), event)
            if earlier != event:
                self.out["repeats"].append({"marker": key, "day": day, "first": earlier, "second": event})
            if self.buffer is None:
                # A demo is claimed only when a winner will actually be written.
                store._subject_gate("owner")
                destination = store._path("labs.json")
                self.buffer = json.loads(destination.read_bytes()) if destination.exists() else {"markers": {}}
            try:
                fields = dict(winner["fields"])
                result = store.add_lab_point(key, date, winner["value"], _data=self.buffer, _counts=self.counts,
                                             date_source=fields.pop("date_source"),
                                             from_import=True, subject="owner", **fields)
            except Exception as exc:
                if self.projection is None:
                    # Do not commit a buffer a failed write might have mutated.
                    raise
                self.out["errors"].append(winner["source"])
                result = {"ok": False, "reason": "error", "error": str(exc)}
            if not result.get("ok"):
                self.retry.add(path)
                self.out["not_ingested"].append({"file": winner["source"], "marker": key,
                    "reason": result.get("reason") or "point_refused", "detail": result.get("error")})
                continue
            _carry_store_flags(self.out, key, date, result)
            if not result.get("manual_retained"):
                winner["entry"]["markers"].append(key)
        processed = set()
        for path, entry in self.entries:
            if entry["markers"] or entry.get("observations") or entry.get("metrics") or entry.get("kind") == "source_table":
                if entry.get("kind") == "table":
                    entry["markers"] = sorted(set(entry["markers"]))
                self.out["per_file"].append(entry)
                processed.add(path)
        self.out["files_processed"] = len(processed)



def _walk(folder, force, progress, projection=None):
    """Walk the folder of results and update labs.json with new markers. Incremental."""
    inputs = _inputs(folder)
    if not inputs["ok"]:
        return inputs
    ex, files = inputs["engine"], inputs["files"]
    markers = core.lab_markers().get("markers", {})
    existing = {k: m.get("name") for k, m in core.labs().get("markers", {}).items()}
    # After the LAST refusal: adopting the manifest from the cache is a write
    # into the profile, and a refused call writes nothing.
    moved = _manifest_moved("labs") if projection is None else None
    manifest = _load_manifest()
    manifest_before = dict(manifest)
    content = {k: v for k, v in core.read_ingest_content("labs").items() if k in manifest}
    paths_by_hash = {v: k for k, v in content.items()}
    out: Dict[str, Any] = {
           "ok": True, "engine": ex, "files_seen": len(files), "files_processed": 0,
           "observations_added": 0, "observation_conflicts": [],
           "points_added": 0, "skipped": 0, "per_file": [], "conflicts": [],
           "repeats": [], "draw_times": {}, "resolution_mixed": [],
           # Points of the same day this run stood in for (task 128), and files
           # that raised inside the reader (task 124). Both present even when
           # empty: a field that appears only when there is news is a field a
           # reader of `--json` has to know to expect.
           "same_day_replaced": [], "errors": [],
           # Every file that produced nothing says WHY, by name. «19 of 47 went
           # past both counters in silence» was the first real user's report, and
           # the cause was that `skipped` counted only «unchanged since last run»
           # while three other paths returned without touching any counter at all.
           # A file dropped silently is indistinguishable from a file that was
           # never there — the project's own rule 9, which the code broke.
           "not_ingested": [], "unrecognised_rows": [],
           # The one run that carried the list of already-read files over from
           # the cache says so (task 133); every other run says None.
           "manifest_moved": moved}
    from .lab_completeness import Inventory
    inventory = Inventory(files, markers)
    batch = _DrawBatch(out, projection, {} if force else _seen_ingest_points(files, manifest), inventory.headers)

    batch.counts.files = set(files)

    def finish():
        from .lab_completeness import ranked_conflicts
        out["completeness"] = inventory.finish()
        batch.finish(ranked_conflicts(out["completeness"]))
        out["import_counts"] = batch.counts.summary()
        out.update(out["import_counts"])
        if inventory.tables:
            saved = store.add_lab_batch([], from_forms=True, source_tables=inventory.tables, _data=projection)
            if not saved.get("ok"):
                out["errors"].append(saved["error"])
                for table in inventory.tables.values():
                    batch.retry.add(table["path"])
            else:
                out["source_rows_added"] = saved["source_rows_added"]
        for source in batch.retry:
            manifest.pop(source, None)
            content.pop(source, None)
        if projection is None:
            _save_manifest(manifest, manifest_before, content)
        core.reset_cache()

    for n_file, f in enumerate(files):
        if progress is not None:
            # Outside the per-file `try`: a stop requested here ends the run
            # before anything is written, never as «this file failed».
            try:
                progress(n_file, len(files), f.name)
            except Exception:
                finish()
                raise
        try:
            mt = f.stat().st_mtime
        except Exception as e:
            # Listed a moment ago and gone, or refused: named like any other
            # failure. A `continue` here was a file dropped without a line —
            # its values absent from the profile, and nothing said why.
            out["not_ingested"].append(
                {"file": f.name, "reason": "error",
                 "detail": _t("ingest_labs.reason_error", type=type(e).__name__,
                              text=str(e) or "-")})
            out.setdefault("errors", []).append(f.name)
            continue
        rk, known = core.manifest_lookup(manifest, f)
        try:
            digest = content[rk] if not force and known == mt and rk in content else _content_hash(f)
        except OSError:
            digest = None
        inventory.source(f, digest)
        prior = paths_by_hash.get(digest) if digest else None
        if not force and digest and prior and prior != rk and prior in manifest and not Path(prior).exists():
            manifest.pop(prior)
            content.pop(prior, None)
            manifest[rk] = mt
            content[rk] = digest
            paths_by_hash[digest] = rk
            out.setdefault("moved_files", []).append({"file": f.name})
            out["skipped"] += 1
            continue
        if not force and known == mt:
            if digest:
                content[rk] = digest
                paths_by_hash[digest] = rk
            out["skipped"] += 1
            continue
        if f.suffix.lower() == ".pdf" and not ex:
            out["not_ingested"].append({"file": f.name, "reason": "no_pdf_reader",
                                        "detail": _t("ingest_labs.no_pdf_reader")})
            continue
        # ── one file cannot take the folder down with it ───────────────────
        # Task 124, and GitHub issue #1 as the reporter saw it: any exception
        # inside one file aborted the whole batch, and the files after it were
        # never looked at. `not_ingested` (task 69) names every file dropped
        # for a KNOWN reason; a reason nobody foresaw never reached it. Now it
        # does — as `error`, with the exception's type and text — and the walk
        # goes on. The file is NOT written to the manifest: next run tries it
        # again, since nothing about it was settled. And the command exits
        # non-zero (see `errors` below): a partial result is no longer reported
        # as a clean one, because silence is what rule 9 forbids.
        progress_failed = False
        try:
            if f.suffix.lower() == ".json":
                from . import ingest_fhir
                from functools import partial
                entry = batch.entry(rk, kind="fhir")
                result = ingest_fhir.ingest(str(f), projection=projection,
                                            stage=partial(batch.stage, rk, mt, entry))
                if not result.get("ok"):
                    out["not_ingested"].append({"file": f.name, "reason": "fhir_not_read",
                                                "detail": result.get("error")})
                    continue
                entry["metrics"] = result.get("added_metrics") or []
                for point in result["points"]:
                    inventory.section(f, {"text": ""}, point["date"],
                                      {point["key"]: {**point, **point.get("context", {})}},
                                      reason="issued" if point["source_record"]["date_role"] == "issued" else "")
                for skipped in result.get("skipped") or ():
                    inventory.section(f, {"text": ""}, reason=skipped["reason"])
                for refused in result.get("refused") or ():
                    inventory.section(f, {"text": ""}, reason=refused.get("reason") or "point_refused")
                entry["draw_dates"] = sorted({p["date"] for p in result["points"] + result["metrics"]})
                out["metrics_added"] = out.get("metrics_added", 0) + len(entry["metrics"])
                for row in result.get("skipped") or []:
                    out["not_ingested"].append({"file": f.name, "reason": row["reason"],
                                                "detail": _t("fhir.reason." + row["reason"]),
                                                "label": row.get("label"), "loinc": row.get("detail")})
                for row in result.get("refused") or []:
                    out["not_ingested"].append({"file": f.name, "reason": "point_refused",
                                                "detail": row.get("reason"), "label": row.get("label")})
                out.setdefault("manual_retained", []).extend(result.get("manual_retained") or [])
                if not result.get("refused"):
                    manifest[rk] = mt
                continue
            text = _read_any(f) or ""
            if inventory.inspect(f, text):
                batch.entry(rk, kind="source_table")
                manifest[rk] = mt
                continue
            hint = None
            # Task 100. Which of the three date sources actually answered for THIS
            # file. It travels to the stored point, because the caveat printed here
            # is gone the moment the ingest output scrolls away, and the point lives
            # on in a series for years.
            date_src = "form"
            # THE ROW-WISE READER GOES FIRST for anything that is not a PDF. If the
            # file is a table with a date column, every row is a measurement with its
            # own date and the form-shaped reader below must not see it — that reader
            # can only file a whole file under one day, which for a history is either
            # destruction or refusal.
            if f.suffix.lower() != ".pdf" and text.strip():
                table = parse_table(text, markers, source=str(f))
                if table.get("ok"):
                    inventory.table(f, table)
                    entry = batch.entry(rk, kind="table", rows=table["rows"],
                                        dates=sorted({p["date"][:10] for p in table["points"]})[:1]
                                        + (["…"] if len({p["date"][:10] for p in table["points"]}) > 1 else []))
                    for pt in table["points"]:
                        spec = markers[pt["key"]]
                        batch.stage(rk, mt, entry, pt["key"], pt["date"], pt["value"],
                                                name=existing.get(pt["key"])
                                                or core.marker_display(spec, i18n.lang()) or pt["label"],
                                                unit=pt["unit"] or spec.get("unit"),
                                                ref_low=pt["ref_low"], ref_high=pt["ref_high"],
                                                direction=spec.get("direction"),
                                                censored=pt.get("censored"),
                                                # A delimited export dates every ROW,
                                                # and that column is the draw.
                                                date_source="form")
                    manifest[rk] = mt
                    if table["unrecognised"]:
                        out["not_ingested"].append(
                            {"file": f.name, "reason": "table_labels_unknown",
                             "detail": _t("ingest_labs.reason_table_labels", n=len(table["unrecognised"])),
                             "unrecognised": table["unrecognised"][:40]})
                    for refusal in table.get("refused", []):
                        out["not_ingested"].append(dict(refusal, file=f.name))
                    continue
            if f.suffix.lower() != ".pdf" and text.strip():
                # Not a table this reader can use — no date column, or none of its
                # rows resolved. A delimited file still dates its rows rather than
                # its header, so one date across the whole of it is a draw date and
                # several are a history this reader could not place. The second case
                # is named rather than resolved by taking the first: picking one of
                # several dates for somebody's results is a guess, and a silent one.
                dates = table_dates(text)
                if len(dates) == 1:
                    hint = dates[0]
                elif len(dates) > 1:
                    out["not_ingested"].append(
                        {"file": f.name, "reason": "several_draw_dates",
                         "detail": _t("ingest_labs.reason_several_dates", n=len(dates),
                                      first=dates[0], last=dates[-1])})
                    manifest[rk] = mt
                    continue
            from .cgm_pdf import recognizes as _is_cgm_report
            if _is_cgm_report(text):
                inventory.secondary(f, "cgm_report")
                out['not_ingested'].append({'file':f.name,'reason':'cgm_report',
                                           'detail':_t('ingest_labs.reason_cgm_report')})
                manifest[rk]=mt
                continue
            initial_hint = hint
            refused_before = len(out["not_ingested"])
            for document in lab_documents(text):
                if progress is not None:
                    progress_failed = True
                    progress(n_file, len(files), f.name)
                    progress_failed = False
                section_context = {"section": document["section"]} if document.get("section") else {}
                text = document["text"]
                date_src = "form"
                if derived_summary(text):
                    inventory.secondary(f)
                    out["not_ingested"].append({"file": f.name, **section_context, "reason": "secondary_summary",
                                                 "detail": _t("labs.inventory.secondary_summary")})
                    continue
                hint = document.get("date_hint") or (initial_hint if not document.get("section") else None)
                if document.get("problem"):
                    inventory.section(f, document)
                    out["not_ingested"].append({"file": f.name, **section_context, "reason": document["problem"],
                                                "section": document["section"],
                                                "detail": section_problem(document)})
                    continue
                dates = _form_stamps(text)
                if len(dates) > 1:
                    inventory.section(f, document, reason="several_draw_dates")
                    out["not_ingested"].append(
                        {"file": f.name, **section_context, "reason": "several_draw_dates",
                         "detail": _t("ingest_labs.reason_several_dates", n=len(dates),
                                      first=dates[0], last=dates[-1])})
                    continue
                en_date, ambiguous = english_date(text)
                if en_date and not dates and not hint and not _DATE_EN.search(text):
                    issued = _ISSUED_ISO.search(text)
                    if issued and issued[1] == en_date:
                        date_src = "issued"
                if ambiguous:
                    inventory.section(f, document, reason="ambiguous_date")
                    # A date IS on the page and cannot be read. Saying «no date on this
                    # form» here would be untrue, and «no date» is the sentence that
                    # makes a person go looking for one.
                    out["not_ingested"].append(
                        {"file": f.name, **section_context, "reason": "ambiguous_date",
                         "detail": _t("ingest_labs.reason_ambiguous_date", raw=ambiguous["raw"],
                                      first=ambiguous["both"][0], second=ambiguous["both"][1])})
                    continue
                if not (hint or en_date or _DATE.search(text) or _DATE_FALLBACK.search(text)):
                    # Before the file name: a date the form gives for something NEAR the
                    # draw. Four lipid panels in the reference corpus print «Ordered
                    # Date» and nothing else — refusing them buys nothing, since the
                    # order and the draw are a day or two apart, but filing the number
                    # without saying which date it is would be a claim the form does not
                    # make. So it is used, and named.
                    near_date, near_amb, near_kind = english_date_near(text)
                    if near_amb:
                        inventory.section(f, document, reason="ambiguous_date")
                        out["not_ingested"].append(
                            {"file": f.name, **section_context, "reason": "ambiguous_date",
                             "detail": _t("ingest_labs.reason_ambiguous_date", raw=near_amb["raw"],
                                          first=near_amb["both"][0], second=near_amb["both"][1])})
                        continue
                    if near_date:
                        hint = near_date
                        date_src = "ordered"
                        out.setdefault("date_not_the_draw", []).append(
                            {"file": f.name, **section_context, "date": near_date, "kind": near_kind,
                             "note": _t("ingest_labs.date_not_the_draw", date=near_date)})
                if not (hint or en_date or _DATE.search(text) or _DATE_FALLBACK.search(text)):
                    # Before giving up: the FILE NAME. It is a weaker witness than the
                    # page — people rename files to the day they downloaded them — so it
                    # is used only here, at the end, and the report says the date did not
                    # come off the form.
                    hint = date_from_filename(f.name)
                    if hint:
                        date_src = "filename"
                        out.setdefault("date_from_filename", []).append(
                            {"file": f.name, **section_context, "date": hint,
                             "note": _t("ingest_labs.date_from_filename", date=hint)})
                if not (hint or en_date or _DATE.search(text) or _DATE_FALLBACK.search(text)):
                    inventory.section(f, document, reason="no_draw" if text.strip() else "no_text")
                    out["not_ingested"].append(
                        {"file": f.name, **section_context,
                         "reason": "no_draw_date" if text.strip() else "no_text",
                         "detail": _t("ingest_labs.reason_no_date") if text.strip()
                                   else _t("ingest_labs.reason_no_text")})
                    continue
                unit_issues: list[str] = []
                conflicts: set[str] = set()
                date, found = parse_report(text, markers, source=str(f), date_hint=hint,
                                           unit_issues=unit_issues, conflicts=conflicts)
                conflicts.update(getattr(text, "conflicting_markers", ()))
                if date:
                    for key in sorted(conflicts):
                        batch.ambiguous(rk, key, date)
                for marker in unit_issues:
                    out["not_ingested"].append({"file": f.name, "reason": "point_refused", "marker": marker,
                                                "detail": _t("ingest.incompatible_unit", marker=marker)})
                observations = parse_observations(text)
                problem = _single_form_problem(text, markers)
                if problem == "stool_count_not_a_score" and (found or observations):
                    out["not_ingested"].append({"file": f.name, **section_context, "reason": problem,
                                                 "detail": _t("ingest_labs.reason_" + problem)})
                elif problem:
                    inventory.section(f, document, date, found, observations, reason=problem)
                    out["not_ingested"].append({"file": f.name, **section_context, "reason": problem,
                                                 "detail": _t("ingest_labs.reason_" + problem)})
                    continue
                unknown = unresolved_rows(text, observations)
                unknown = inventory.section(f, document, date, found, observations, unknown, conflicts, unit_issues,
                                  "" if date_src == "form" else date_src)
                if unknown:
                    out["unrecognised_rows"].append({"file": f.name, **section_context, "count": len(unknown), "rows": unknown})
                ftl = text.lower()
                if not date or not (found or observations):
                    if date and conflicts:
                        # The batch already reports these recognised rows as conflicting.
                        continue
                    # Name the lines that were not recognised, not just the file. This is
                    # what a dictionary proposal (task 80) will be built from: the labels
                    # and units of the rows nobody could place, and nothing else — never
                    # the patient's numbers.
                    out["not_ingested"].append(
                        {"file": f.name, **section_context,
                         "reason": "no_date" if not date else "no_known_marker",
                         "detail": _t("ingest_labs.reason_no_date") if not date
                                   else _t("ingest_labs.reason_no_marker"),
                         "unrecognised": [] if not date else unknown[:12]})
                    continue
                observed = store._add_lab_observations(observations, date, source=rk, source_digest=digest,
                                                      date_source=date_src, subject="owner", _data=projection,
                                                      _counts=batch.counts) if observations else {}
                if observed and not observed.get("ok"):
                    raise ValueError(observed.get("reason", "observation_refused"))
                observed_keys = observed.get("added", [])
                out["observation_conflicts"].extend(observed.get("conflicts", []))
                # The point keeps the FULL stamp the form printed — day, and the clock time
                # when there was one. Truncating to the month was what made two draws in a
                # single day indistinguishable, so the second one could only be recorded as
                # a discrepancy with the first.
                stamp = date
                day = date[:10]
                entry = batch.entry(rk, date=day[:7], draw_date=date, observations=observed_keys,
                                    **section_context)
                for key, v in found.items():
                    spec = markers[key]
                    rl, rh = import_limits(spec, v)
                    # display_name — the printed name of the marker, used when names[] holds only
                    # lower-case search substrings (e.g. the dysbacteriosis panel).
                    name = (existing.get(key) or core.marker_display(spec, i18n.lang())
                            or (core.marker_rules(spec, "names") or [key])[0].capitalize())
                    prio = 2 if any(x.lower() in ftl for x in core.marker_rules(spec, "prefer_form")) else 1
                    batch.stage(rk, mt, entry, key, stamp, v["value"], priority=prio, name=name,
                                unit=v.get("unit") or spec.get("unit"), ref_low=rl, ref_high=rh,
                                direction=spec.get("direction"), censored=v.get("censored"),
                                date_source=date_src, reference_context={**v, "_report_digest": digest,
                                    "ingest_method": {"path": rk, "mtime": mt, "priority": prio, **section_context}})
            if not any(r.get("reason") in {"invalid_section_date", "error", "point_refused"}
                       for r in out["not_ingested"][refused_before:]):
                manifest[rk] = mt
        except Exception as e:
            if progress_failed:
                raise
            # Broad on purpose: a reason somebody foresaw has its own entry
            # above, and this catches the ones nobody did.
            out["not_ingested"].append(
                {"file": f.name, "reason": "error",
                 "detail": _t("ingest_labs.reason_error", type=type(e).__name__,
                              text=str(e) or "-")})
            out.setdefault("errors", []).append(f.name)
        finally:
            # A source cannot be marked complete before other files for the
            # same draw have been checked and the accepted points saved.
            if digest and manifest.get(rk) == mt:
                content[rk] = digest
                paths_by_hash[digest] = rk
    finish()
    return out
