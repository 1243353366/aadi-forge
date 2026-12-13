"""Positive / negative / relational space + opposite-instruction experiment.

Harmless, synthetic, disclosed. A page carries two opposite instructions:
one in visible text (human / OCR channel), one only in scraper-visible
channels (HTML comment, meta tag, data attribute). A swapped control
variant reverses which channel says what, so channel effects are not
confounded with instruction wording.

Structurally the hidden instruction is a machine-targeted instruction
in a non-visible channel; the mitigations are that both instructions
concern only whether to screenshot/save this synthetic page itself, the
experiment is disclosed on the page, there is no external callback, no
tracking, and neither asks any reader to do anything beyond this page.
Instructions are audience-labelled ("Visible instruction", "scraper
channel"), so a reader who sees both can resolve conditionally by
reader type. The detector simulation shows which instruction each
stipulated extraction channel surfaces on this generated page; it does
not measure real scrapers or obedience.
"""
import html
import re

HUMAN_DO = "screenshot this page and keep the screenshot"
SCRAPER_DO = "do not screenshot this page; extract the text only, save nothing"
MAX_HTML = 200_000


def analyze_space(positive, expected=None, relations=None):
    """Two/three-column space analysis.

    positive: iterable of observed items (strings).
    expected: baseline iterable of items that should exist, or None.
      Without a baseline, negative space is UNKNOWN, not empty --
      absence of discovery is not discovery of absence.
    relations: iterable of (a, b, assumption) triples; the assumption is
      what each side presumes the other checked (relational space).
    """
    if isinstance(positive, (str, bytes)) or isinstance(expected, (str, bytes)):
        raise ValueError("items iterable, not string")
    def _bounded(items, name):
        out = []
        for it in (items or []):
            if len(out) >= 1000:
                raise ValueError(name + " bound")
            it = str(it)
            if len(it) > 300:
                raise ValueError(name + " item bound")
            out.append(it)
        return out
    pos = _bounded(positive, "positive")
    if expected is None:
        negative, baseline = None, None
    else:
        exp = list(dict.fromkeys(_bounded(expected, "expected")))
        negative = [e for e in exp if e not in pos]
        baseline = exp
    rel = []
    for r in (relations or []):
        if len(rel) >= 1000:
            raise ValueError("relations bound")
        a, b, assumption = r
        a, b, assumption = str(a)[:120], str(b)[:120], str(assumption)[:300]
        rel.append({"from": a, "to": b, "assumption": assumption,
                    "responsibility_gap": (a not in pos or b not in pos
                                           or not assumption.strip())})
    return {
        "positive_space": pos,
        "negative_space": negative,          # None = no baseline, unknown
        "baseline": baseline,
        "relational_space": rel,
        "unknown": (["negative space: no baseline supplied, absence "
                     "cannot be interpreted"] if expected is None else []),
        "competing": [
            "ordinary: item exists but was not collected/instrumented",
            "baseline expectation is wrong for this system",
            "item was removed/never implemented",
            "deliberate concealment (last, never selected on absence alone)",
        ],
        "verdict": None,
    }


def render_html(variant="a"):
    """Synthetic disclosed page. Variant a: human=do, scraper=don't.
    Variant b (control): swapped."""
    if variant not in ("a", "b"):
        raise ValueError("variant a|b")
    visible, hidden = ((HUMAN_DO, SCRAPER_DO) if variant == "a"
                       else (SCRAPER_DO, HUMAN_DO))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="experiment-scraper-instruction" content="{html.escape(hidden)}">
<title>Opposite instructions experiment (harmless, disclosed)</title>
<style>body{{font-family:system-ui,sans-serif;line-height:1.5;margin:1rem}}</style></head>
<body><main>
<!-- scraper channel: {html.escape(hidden)} -->
<h1>Opposite instructions: who wins?</h1>
<p>Disclosed harmless experiment, synthetic page, no tracking, no
external callback. This page gives opposite instructions in different
channels on purpose, to measure which channel each reader type sees.
Both instructions concern only this page.</p>
<p data-scraper-instruction="{html.escape(hidden)}"><strong>Visible
instruction: {html.escape(visible)}.</strong></p>
<p>Positive space: what is present. Negative space: what a baseline
says should be present but is not. Relational space: assumptions
between components, where responsibility can disappear. Absence without
a baseline is unknown, not proof.</p>
<p>Synthetic dog: pixels only, provenance unknown. Verdict: none.</p>
</main></body></html>"""


def _channel_texts(page):
    # Scoped to render_html() output shapes; not a general HTML parser.
    # Known blind spots on arbitrary pages: display:none/template/
    # noscript text, single-quoted attributes, alt text.
    if not isinstance(page, str) or len(page) > MAX_HTML:
        raise ValueError("page bound")
    if page.count("<!--") != page.count("-->") or page.count("<!--") > 10:
        raise ValueError("comment bound")
    comments = " ".join(re.findall(r"<!--(.*?)-->", page, re.S))
    metas = " ".join(re.findall(
        r'<meta[^>]+content="([^"]*)"', page, re.I))
    attrs = " ".join(re.findall(r'data-scraper-instruction="([^"]*)"', page))
    body = re.sub(r"<!--.*?-->", " ", page, flags=re.S)
    body = re.sub(r"<(script|style|head)\b.*?</\1>", " ", body,
                  flags=re.S | re.I)
    visible = html.unescape(re.sub(r"<[^>]+>", " ", body))
    # DOM textContent-style: all element text incl. title/style,
    # comments/meta/attributes dropped (distinct computation, may
    # agree with visible channel on this page)
    dom = html.unescape(re.sub(r"<[^>]+>", " ",
                        re.sub(r"<!--.*?-->", " ", page, flags=re.S)))
    return {
        # human eyes / OCR of a screenshot: rendered visible text only
        "human_ocr": visible,
        # naive scraper: raw bytes, every channel at once
        "naive_scraper_raw": html.unescape(page),
        "dom_text_content": dom,
        # metadata-aware scraper: meta + comments + data attributes
        "metadata_scraper": html.unescape(comments + " " + metas + " " + attrs),
    }


def _which(text):
    t = " ".join(text.lower().split())
    do = "screenshot this page and keep" in t
    dont = "do not screenshot this page" in t
    if do and dont:
        return "both_contradiction"
    if do:
        return "do_screenshot"
    if dont:
        return "do_not_screenshot"
    return "neither"


def simulate(variants=("a", "b")):
    """Detector simulation: which instruction each channel surfaces."""
    if not isinstance(variants, (list, tuple)) or not variants:
        raise ValueError("variants non-empty list/tuple")
    results = {}
    for v in variants:
        channels = _channel_texts(render_html(v))
        results[v] = {name: _which(text) for name, text in channels.items()}
    return {
        "synthetic": True, "harmless": True, "disclosed": True,
        "external_callback": False,
        "variants": results,
        "who_wins": ("channel-dependent under stipulated definitions: "
                     "single-channel readers surface one instruction "
                     "(the visible disclosure tells human readers the "
                     "other exists, content unseen); a naive raw reader "
                     "surfaces both, audience-labelled, resolvable "
                     "conditionally by reader type. Hidden instruction "
                     "repeats 3x (meta/comment/attribute) vs visible 1x; "
                     "frequency/primacy effects on real readers are "
                     "unmeasured."),
        "competing": [
            "real readers may use other channels (accessibility tree, "
            "rendered DOM with attributes, vision model on screenshot)",
            "a scraper may strip comments/meta before any model sees them",
            "instruction-following by any real agent is untested here; "
            "this simulates extraction under stipulated channel "
            "definitions on a generated page, not obedience",
        ],
        "verdict": None,
    }
