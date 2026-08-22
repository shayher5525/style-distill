#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""style_stats.py — quantitative measurements for style distillation.

Feeds the `style-distill` skill with numbers you can check, so conclusions like
"you favour long sentences" or "these are your high-frequency words" rest on
counts rather than impressions.

Usage:
    python3 style_stats.py <file-or-dir> [more...] [--json] [--top N]
    python3 style_stats.py <dir> --compare        # side-by-side table

Design constraints:
- Read-only. Never writes to the files it analyses.
- Standard library only. If `jieba` happens to be installed it is used for
  Chinese word segmentation; otherwise a CJK n-gram fallback runs, with
  substring-coverage de-duplication so "ABC" does not also report "AB" and "BC".
- Handles Chinese and English. Language is detected per document from the ratio
  of CJK characters; mixed documents are measured on their dominant script.
- All I/O is explicitly UTF-8.
"""

import argparse
import json
import os
import re
import statistics
import sys
from collections import Counter

# --------------------------------------------------------------------------
# Noise stripping
# --------------------------------------------------------------------------

FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.S)
CODEBLOCK_RE = re.compile(r"```.*?```", re.S)
IMG_RE = re.compile(r"!\[\[[^\]]*\]\]|!\[[^\]]*\]\([^)]*\)")
WIKILINK_RE = re.compile(r"\[\[([^\]|]*\|)?([^\]]*)\]\]")
MDLINK_RE = re.compile(r"\[([^\]]*)\]\([^)]*\)")
HTML_RE = re.compile(r"<[^>]+>")
CALLOUT_MARK_RE = re.compile(r"^>\s*\[![a-zA-Z]+\][+-]?\s*", re.M)
QUOTE_MARK_RE = re.compile(r"^>\s?", re.M)
EMPHASIS_RE = re.compile(r"\*\*|==|~~|__")
CJK_RE = re.compile(r"[一-鿿]")

# Boilerplate lines that survive web clipping and would otherwise be measured
# as if they were prose. Extend for your own platform.
NOISE_LINES = (
    "关注我们", "继续滑动", "轻触阅读原文", "预览时标签不可点", "微信扫一扫",
    "长按识别", "点击上方", "向上滑动", "阅读原文", "分享收藏在看",
    "推荐阅读", "往期回顾", "喜欢此内容的人还喜欢", "人划线",
    "Subscribe", "Share this post", "Read in app", "View in browser",
    "Unsubscribe", "Follow us on", "Sign up for", "Copyright ©",
)

CN_STOPWORDS = set("""
的 了 是 在 和 与 及 或 也 都 就 而 但 却 又 还 更 很 太 最 不 没 无 有 为 被 把
这 那 其 之 他 她 它 们 我 你 您 咱 谁 什么 怎么 哪 里 上 下 中 内 外 前 后 时 时候
一 二 三 四 五 六 七 八 九 十 个 些 种 次 位 名 项 条 张 家 年 月 日 号
从 到 向 对 于 以 用 让 使 将 会 能 要 可 可以 应 应该 需要 通过 进行 作为 关于
并 且 因 因为 所以 如果 虽然 但是 而且 以及 等等 等 呢 吗 吧 啊 呀 哦 嗯
""".split())

# Characters that must not start or end a candidate Chinese term, so that
# n-grams do not straddle grammatical boundaries.
CN_EDGE_CHARS = set(
    "的了是在和与及或也都就而但却又还更很太最不没无有为被把这那其之他她它们我你您"
    "上下中内外前后时从到向对以用让使将会能要可应并且因所以每已再另各当只如同"
)

EN_STOPWORDS = set("""
a an the and or but if then than that this these those there here of in on at to
for with without from by as is are was were be been being am do does did doing
have has had having will would shall should can could may might must not no nor
so such only own same too very just also about into over under again further once
i you he she it we they me him her us them my your his its our their mine yours
what which who whom whose when where why how all any both each few more most other
some up down out off above below between through during before after while
""".split())

SENT_END_CN = "。！？；…"
SENT_END_EN = ".!?;"


def clean(text: str) -> str:
    """Strip markup and platform boilerplate, keeping only prose."""
    text = FRONTMATTER_RE.sub("", text)
    text = CODEBLOCK_RE.sub("", text)
    text = IMG_RE.sub("", text)
    text = WIKILINK_RE.sub(lambda m: m.group(2), text)
    text = MDLINK_RE.sub(lambda m: m.group(1), text)
    text = HTML_RE.sub("", text)
    text = CALLOUT_MARK_RE.sub("", text)
    text = QUOTE_MARK_RE.sub("", text)
    kept = []
    for line in text.split("\n"):
        s = line.strip()
        if any(n in s for n in NOISE_LINES):
            continue
        if re.fullmatch(r"[-*_—\s]{3,}", s):
            continue
        kept.append(line)
    return "\n".join(kept)


def body_only(text: str, keep_emphasis: bool = False) -> str:
    """Drop heading lines. Emphasis markers are kept only for bold counting."""
    body = "\n".join(l for l in text.split("\n") if not l.lstrip().startswith("#"))
    return body if keep_emphasis else EMPHASIS_RE.sub("", body)


def detect_lang(text: str) -> str:
    """'zh' when CJK characters make up a meaningful share of the text."""
    cjk = len(CJK_RE.findall(text))
    letters = len(re.findall(r"[A-Za-z]", text))
    if cjk == 0:
        return "en"
    return "zh" if cjk >= letters * 0.3 else "en"


# --------------------------------------------------------------------------
# Measurements
# --------------------------------------------------------------------------

def unit_len(s: str, lang: str) -> int:
    """Sentence length unit: CJK characters for Chinese, words for English."""
    if lang == "zh":
        return len(CJK_RE.findall(s))
    return len(re.findall(r"[A-Za-z0-9'’-]+", s))


def split_sentences(body: str, lang: str) -> list:
    if lang == "zh":
        flat = re.sub(r"\s+", "", body)
        parts = re.split(f"[{SENT_END_CN}]", flat)
        return [p for p in parts if len(p) >= 2]
    flat = re.sub(r"\s+", " ", body)
    # Protect common abbreviations from being treated as sentence ends.
    flat = re.sub(r"\b(Mr|Mrs|Ms|Dr|Prof|Inc|Ltd|etc|e\.g|i\.e|vs)\.", r"\1<DOT>", flat)
    parts = re.split(r"(?<=[.!?;])\s+", flat)
    return [p.replace("<DOT>", ".").strip() for p in parts
            if len(p.strip()) > 1 and re.search(r"[A-Za-z]", p)]


def headings(text: str) -> dict:
    h1, subs = [], []
    for line in text.split("\n"):
        m = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
        if m:
            level, title = len(m.group(1)), m.group(2).strip()
            lang = detect_lang(title)
            rec = {"level": level, "text": title, "len": unit_len(title, lang),
                   "unit": "chars" if lang == "zh" else "words"}
            (h1 if level == 1 else subs).append(rec)
    return {"h1": h1, "subs": subs}


def tokenize_zh(body: str, top: int):
    """jieba when available, otherwise coverage-deduplicated CJK n-grams."""
    runs = re.findall(r"[一-鿿]{2,}", body)
    try:
        import jieba  # noqa: F401
        mode = "jieba"
        words, pairs = [], Counter()
        for run in runs:
            ws = [w for w in jieba.cut(run) if len(w) >= 2 and w not in CN_STOPWORDS]
            words += ws
            pairs.update(f"{a}+{b}" for a, b in zip(ws, ws[1:]))
        freq = Counter(words)
    except ImportError:
        mode = "cjk-ngram"
        grams = Counter()
        for run in runs:
            for n in range(2, 8):
                for i in range(len(run) - n + 1):
                    grams[run[i:i + n]] += 1
        grams = Counter({g: c for g, c in grams.items()
                         if c >= 2 and g not in CN_STOPWORDS
                         and g[0] not in CN_EDGE_CHARS and g[-1] not in CN_EDGE_CHARS})
        # A shorter gram fully contained in an equally frequent longer gram is
        # only a fragment of it, so drop it.
        by_len = {}
        for g, c in grams.items():
            by_len.setdefault(len(g), {})[g] = c
        kept = {g: c for g, c in grams.items()
                if not any(g in h and hc >= c
                           for h, hc in by_len.get(len(g) + 1, {}).items())}
        freq = Counter({g: c for g, c in kept.items() if 2 <= len(g) <= 4})
        pairs = Counter({g: c for g, c in kept.items() if len(g) >= 5})
    return mode, freq.most_common(top), pairs.most_common(top)


def tokenize_en(body: str, top: int):
    """Content-word frequency plus bigram/trigram collocations."""
    words = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'’-]+", body)]
    content = [w for w in words if w not in EN_STOPWORDS and len(w) > 2]
    freq = Counter(content)
    pairs = Counter()
    for n in (2, 3):
        for i in range(len(words) - n + 1):
            gram = words[i:i + n]
            # Keep a collocation only if it carries at least one content word
            # and does not begin or end on a stopword.
            if gram[0] in EN_STOPWORDS or gram[-1] in EN_STOPWORDS:
                continue
            pairs[" ".join(gram)] += 1
    pairs = Counter({g: c for g, c in pairs.items() if c >= 2})
    return "en-word", freq.most_common(top), pairs.most_common(top)


def rhetoric(sents: list, body: str, lang: str) -> dict:
    """Anaphora (repeated openings) and balanced-clause pairs."""
    def opening(s):
        return s[:2] if lang == "zh" else " ".join(
            re.findall(r"[A-Za-z']+", s)[:2]).lower()

    parallel, i = [], 0
    while i < len(sents) - 2:
        head = opening(sents[i])
        j = i
        while j < len(sents) and head and opening(sents[j]) == head:
            j += 1
        if j - i >= 3:
            parallel.append({"opening": head, "count": j - i,
                             "sample": sents[i][:60]})
            i = j
        else:
            i += 1

    balanced = 0
    if lang == "zh":
        clauses = [c for c in re.split(r"[，,。！？；]", re.sub(r"\s+", "", body)) if c]
        for a, b in zip(clauses, clauses[1:]):
            if 4 <= len(a) <= 12 and len(a) == len(b):
                balanced += 1
    else:
        clauses = [c.strip() for c in re.split(r"[,;:]", body) if c.strip()]
        for a, b in zip(clauses, clauses[1:]):
            la, lb = unit_len(a, "en"), unit_len(b, "en")
            if 3 <= la <= 10 and la == lb:
                balanced += 1

    return {
        "anaphora_groups": parallel,
        "balanced_clause_pairs": balanced,
        "questions": body.count("？") + body.count("?"),
        "exclamations": body.count("！") + body.count("!"),
        "colons": body.count("：") + body.count(":"),
        "quotes": body.count("“") + body.count('"') // 2,
        "dashes": body.count("——") + len(re.findall(r"\s—\s|\s--\s", body)),
        "ellipses": body.count("……") + body.count("..."),
        "semicolons": body.count("；") + body.count(";"),
    }


def analyze(path: str, top: int) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()
    text = clean(raw)
    lang = detect_lang(text)
    body = body_only(text)
    body_raw = body_only(text, keep_emphasis=True)
    sents = split_sentences(body, lang)
    lens = [unit_len(s, lang) for s in sents] or [0]
    paras = [p for p in body.split("\n") if p.strip()]
    total = unit_len(body, lang)
    bold = re.findall(r"\*\*([^*\n]+)\*\*", body_raw)
    mode, freq, pairs = (tokenize_zh if lang == "zh" else tokenize_en)(body, top)
    hs = headings(text)

    # Length bands scale with the unit: characters run roughly 1.6x words.
    short_cap, long_cap = (12, 28) if lang == "zh" else (8, 20)
    short = sum(1 for l in lens if l <= short_cap)
    mid = sum(1 for l in lens if short_cap < l <= long_cap)
    long_ = sum(1 for l in lens if l > long_cap)

    return {
        "file": os.path.basename(path),
        "lang": lang,
        "unit": "chars" if lang == "zh" else "words",
        "scale": {"length": total, "paragraphs": len(paras),
                  "sentences": len(sents), "sub_headings": len(hs["subs"])},
        "headings": hs,
        "sentence_rhythm": {
            "median_len": statistics.median(lens),
            "mean_len": round(statistics.mean(lens), 1),
            "p90_len": sorted(lens)[int(len(lens) * 0.9) - 1] if lens else 0,
            "max_len": max(lens),
            "short": short, "mid": mid, "long": long_,
            "short_long_ratio": f"{short}:{long_}",
            "bands": f"short<={short_cap}, long>{long_cap}",
            "longest_sample": max(sents, key=lambda s: unit_len(s, lang))[:80] if sents else "",
        },
        "emphasis": {
            "bold_count": len(bold),
            "bold_per_1k": round(len(bold) / total * 1000, 1) if total else 0,
            "bold_samples": bold[:12],
        },
        "lexicon": {"mode": mode, "top_words": freq, "top_collocations": pairs},
        "rhetoric": rhetoric(sents, body, lang),
        "opening": {"first_sentence": sents[0][:100] if sents else "",
                    "first_para": paras[0][:150] if paras else ""},
        "ending": {"last_sentence": sents[-1][:100] if sents else "",
                   "last_para": paras[-1][:150] if paras else ""},
    }


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------

def collect(targets: list) -> list:
    files = []
    for t in targets:
        if os.path.isdir(t):
            for root, _, names in os.walk(t):
                files += [os.path.join(root, n) for n in sorted(names)
                          if n.endswith((".md", ".txt"))]
        elif t.endswith((".md", ".txt")):
            files.append(t)
    return files


def render(r: dict, top: int) -> str:
    s, sr, em = r["scale"], r["sentence_rhythm"], r["emphasis"]
    lx, rh, u = r["lexicon"], r["rhetoric"], r["unit"]
    out = ["\n" + "=" * 72, f"* {r['file']}   [{r['lang']}]", "=" * 72]
    out.append(f"size          {s['length']} {u} / {s['paragraphs']} paras / "
               f"{s['sentences']} sentences / {s['sub_headings']} sub-headings")
    if r["headings"]["h1"]:
        h = r["headings"]["h1"][0]
        out.append(f"title         {h['text']}  ({h['len']} {h['unit']})")
    if r["headings"]["subs"]:
        out.append("sub-headings")
        for x in r["headings"]["subs"]:
            out.append(f"              H{x['level']} [{x['len']}] {x['text']}")
    out.append(f"sentence len  median {sr['median_len']} / mean {sr['mean_len']} / "
               f"p90 {sr['p90_len']} / max {sr['max_len']}   ({u})")
    out.append(f"length mix    short {sr['short']} · mid {sr['mid']} · long {sr['long']}"
               f"   ratio {sr['short_long_ratio']}   [{sr['bands']}]")
    out.append(f"longest       {sr['longest_sample']}")
    out.append(f"bold          {em['bold_count']} ({em['bold_per_1k']} per 1k {u})"
               + (f"   e.g. {' | '.join(em['bold_samples'][:4])}" if em["bold_samples"] else ""))
    out.append(f"punctuation   ? {rh['questions']} · ! {rh['exclamations']} · "
               f": {rh['colons']} · ; {rh['semicolons']} · \" {rh['quotes']} · "
               f"— {rh['dashes']} · … {rh['ellipses']}")
    out.append(f"rhetoric      {rh['balanced_clause_pairs']} balanced-clause pairs, "
               f"{len(rh['anaphora_groups'])} anaphora groups")
    for p in rh["anaphora_groups"][:5]:
        out.append(f"              \"{p['opening']}...\" x{p['count']}   {p['sample']}")
    out.append(f"top words     [{lx['mode']}]")
    out.append("              " + ("  ".join(f"{w} x{c}" for w, c in lx["top_words"]) or "-"))
    out.append("collocations  " + ("  ".join(f"{w} x{c}" for w, c in lx["top_collocations"]) or "-"))
    out.append(f"opens with    {r['opening']['first_sentence']}")
    out.append(f"ends with     {r['ending']['last_sentence']}")
    return "\n".join(out)


def render_compare(rs: list) -> str:
    head = (f"{'file':<38}{'lang':>5}{'len':>7}{'para':>6}{'sent':>6}"
            f"{'median':>8}{'short:long':>12}{'bold/1k':>9}{'?/1k':>7}")
    lines = ["\nside-by-side", "-" * len(head), head, "-" * len(head)]
    for r in rs:
        q = r["rhetoric"]["questions"] / r["scale"]["length"] * 1000 if r["scale"]["length"] else 0
        lines.append(f"{r['file'][:36]:<38}{r['lang']:>5}{r['scale']['length']:>7}"
                     f"{r['scale']['paragraphs']:>6}{r['scale']['sentences']:>6}"
                     f"{r['sentence_rhythm']['median_len']:>8}"
                     f"{r['sentence_rhythm']['short_long_ratio']:>12}"
                     f"{r['emphasis']['bold_per_1k']:>9}{round(q, 1):>7}")
    lines.append("-" * len(head))
    lines.append("Units differ by language: Chinese is measured in characters, "
                 "English in words. Do not compare across languages.")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(
        description="Quantitative style measurements (read-only).")
    ap.add_argument("targets", nargs="+", help=".md/.txt files or directories")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--top", type=int, default=20, help="top N words/collocations")
    ap.add_argument("--compare", action="store_true", help="side-by-side table only")
    a = ap.parse_args()

    files = collect(a.targets)
    if not files:
        print("No .md or .txt files found.", file=sys.stderr)
        return 1
    rs = [analyze(f, a.top) for f in files]

    if a.json:
        print(json.dumps(rs, ensure_ascii=False, indent=2))
        return 0
    if a.compare:
        print(render_compare(rs))
        return 0
    for r in rs:
        print(render(r, a.top))
    if len(rs) > 1:
        print(render_compare(rs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
