"""Turn a CodeNet problem page (AtCoder or AOJ HTML) into a plain statement and sample tests."""
from __future__ import annotations

import html as htmllib
import re

_HEADING = re.compile(r"<h([1-6])[^>]*>(.*?)</h\1>", re.I | re.S)
_PRE = re.compile(r"<pre[^>]*>(.*?)</pre>", re.I | re.S)
_TAG = re.compile(r"<[^>]+>")
_CJK = re.compile(r"[぀-ヿ㐀-鿿＀-￯]")

_IN = re.compile(r"(?i)(sample|example)\s*inputs?\b|inputs?\s*(example|sample)|^input\s*#?\s*\d+$|入力例|サンプル入力")
_OUT = re.compile(r"(?i)(sample|example)\s*outputs?\b|outputs?\s*(for|of)?\s*(the)?\s*(sample|example)|^output\s*#?\s*\d+$|出力例|サンプル出力")


def _text(fragment: str) -> str:
    return htmllib.unescape(_TAG.sub("", fragment))


def english_part(page: str) -> str:
    """AtCoder pages carry a Japanese and an English span; keep the English one."""
    m = re.search(r'<span class="lang-en">(.*)</span>', page, re.S)
    return m.group(1) if m else page


def to_text(page: str) -> str:
    """Readable statement: headings as lines, <pre> kept verbatim, other tags dropped."""
    s = english_part(page)
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", "", s)
    pres: list[str] = []

    def keep_pre(m):
        pres.append(_text(m.group(1)).strip("\n"))
        return f"\x00{len(pres) - 1}\x00"

    s = _PRE.sub(keep_pre, s)
    s = _HEADING.sub(lambda m: "\n\n" + _text(m.group(2)).strip() + "\n", s)
    s = re.sub(r"(?i)<li[^>]*>", "\n- ", s)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</section>|<hr\s*/?>", "\n", s)
    s = _text(s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: "\n" + pres[int(m.group(1))] + "\n", s)
    return re.sub(r"\n{3,}", "\n\n", s).strip()


def sample_tests(page: str) -> list[dict]:
    """Pair each sample-input <pre> with the sample-output <pre> that follows it."""
    s = english_part(page)
    events = []  # (position, kind, payload)
    for m in _HEADING.finditer(s):
        title = re.sub(r"\s+", " ", _text(m.group(2))).strip()
        kind = "out" if _OUT.search(title) else "in" if _IN.search(title) else "other"
        events.append((m.end(), kind, None))
    for m in _PRE.finditer(s):
        events.append((m.start(), "pre", _text(m.group(1))))
    events.sort(key=lambda e: e[0])

    tests, pending_in, current = [], None, "other"
    for _, kind, payload in events:
        if kind != "pre":
            current = kind
            continue
        if current == "in":
            pending_in = payload
        elif current == "out" and pending_in is not None:
            tests.append({"input": _clean(pending_in), "output": _clean(payload)})
            pending_in = None
        current = "other"  # only the first <pre> after a heading counts
    return tests


def _clean(s: str) -> str:
    s = s.replace("\r\n", "\n").strip("\n")
    return s + "\n" if s else s


def is_usable(page: str, text: str) -> bool:
    """English, text-only statement."""
    if re.search(r"(?i)<img\b", english_part(page)):
        return False
    return bool(text) and len(_CJK.findall(text)) <= 0.01 * len(text)
