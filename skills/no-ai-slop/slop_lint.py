#!/usr/bin/env python3
"""no-slop linter — deterministic prose-quality scanner.

Scans prose for the patterns that mark machine-generated text: emdashes, AI verbs
/adjectives/transitions, filler phrases, intensifiers, hedging overload, dramatic
headings, contrasting parallelism, and hallucinated citation markup.

SCOPE: prose only — tables and code are exempt. This linter honors that: fenced code
blocks, indented code, inline `code`, and markdown table rows (lines beginning `|`) are
skipped, as are blockquoted lines (`>` — quoted source text) and URLs/paths.

Deterministic, stdlib-only, off-API, host-agnostic. Report-only; never mutates.

The rule set and banned lexicon are reimplemented from Louis Rossmann's
`no_ai_slop_writing_rules` (https://github.com/realrossmanngroup/no_ai_slop_writing_rules):
methods and word-lists are facts, reused freely; this implementation is original.

Usage:
  slop_lint.py <file|glob> [<file> ...]   # human report
  slop_lint.py --json <file> [...]        # machine JSON
  cat draft.md | slop_lint.py -           # stdin
  slop_lint.py --check                    # self-smoke (lints a known-bad + known-good
                                          #   fixture; exits 0 if the linter works)
Exit: 0 = clean (or --check ok); 1 = violations found; 2 = usage error.
"""
import glob
import json
import re
import sys

# ── banned lexicon (mirror of the canon doc) ──────────────────────────────────
VERBS = ["delve", "leverage", "utilize", "utilise", "facilitate", "foster", "bolster",
         "underscore", "unveil", "streamline", "endeavour", "endeavor", "ascertain",
         "elucidate", "optimise"]
ADJECTIVES = ["robust", "comprehensive", "pivotal", "crucial", "vital", "transformative",
              "cutting-edge", "groundbreaking", "innovative", "seamless", "intricate",
              "nuanced", "multifaceted", "holistic", "paramount"]
INTENSIFIERS = ["significantly", "dramatically", "extremely", "exceptionally", "incredibly",
                "remarkably", "truly", "absolutely", "literally", "undoubtedly", "surely",
                "vitally"]
TRANSITIONS = ["furthermore", "moreover", "notwithstanding", "that being said",
               "at its core", "in essence", "to put it simply", "in the realm of",
               "in the landscape of"]
# multi-word phrase tells (opening / filler / academic / inflated symbolism)
PHRASES = [
    "in today's world", "in today's fast-paced", "in today's digital age", "in an era of",
    "in the ever-evolving", "it's important to note", "it is important to note",
    "it's worth noting", "it is worth noting", "it should be noted", "when it comes to",
    "at the end of the day", "it goes without saying", "this is where", "look no further",
    "our team of experts", "let's delve into", "let's dive in", "shed light on",
    "pave the way for", "a myriad of", "a plethora of", "pertaining to", "prior to",
    "subsequent to", "in light of", "with respect to", "in terms of", "the fact that",
    "provide a valuable insight", "left an indelible mark", "play a significant role in shaping",
    "an unwavering commitment", "open a new avenue", "a stark reminder",
    "gain a comprehensive understanding", "serves as a testament", "watershed moment",
    "this begs the question",
]
# metaphorical-noun tells (flagged plainly; literal uses may false-positive — low severity)
META_NOUNS = ["tapestry", "symphony", "beacon", "testament", "realm"]
# hallucinated AI citation markup — zero tolerance, 100% confidence
MARKUP = ["oaicite", "contentReference", "grok_card", "attributableIndex", "turn0search",
          "【", "】"]  # 【 】 citation brackets
# hedging markers (counted; threshold = >8 per 1000 words in declarative prose)
HEDGES = ["may", "might", "could", "potentially", "probably", "generally", "usually",
          "arguably", "likely", "it seems", "it appears", "remains to be seen"]

EMDASH = "—"
WHETHER_YOURE = re.compile(r"\bwhether you(?:'re| are)\b", re.I)
# "It's not X, it's Y" / "not about X, it's about Y" / "isn't X. ... is Y"
PARALLELISM = re.compile(r"\b(?:it'?s not|it is not|isn'?t|not just|not about)\b.{0,60}?\bit'?s\b", re.I)
# dramatic heading: "The <Word> Trap/Cost/Truth/Secret/..." or "The <Adj> <Noun>"
DRAMA_HEAD = re.compile(r"^#{1,6}\s+(the\s+\w+\s+(trap|cost|truth|secret|danger|killer|myth|"
                        r"reality|problem|catch|kicker|hidden)\b|the\s+hidden\b|why\s+\w+\s+"
                        r"(destroys?|kills?|ruins?|breaks?)\b)", re.I)

WORD_BOUNDARY = "\\b{}\\b"


def _strip_scannable(text):
    """Yield (lineno, line) for lines that ARE prose — skip code/tables/quotes."""
    in_fence = False
    for i, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if s.startswith("```") or s.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if s.startswith("|"):            # markdown table row
            continue
        if s.startswith(">"):            # blockquote = quoted source (rule 23 exempt)
            continue
        if raw.startswith("    ") or raw.startswith("\t"):  # indented code block
            continue
        # strip inline `code` spans and URLs so they don't trip lexical scans
        line = re.sub(r"`[^`]*`", " ", raw)
        line = re.sub(r"https?://\S+", " ", line)
        yield i, line


def lint_text(text, source="<stdin>"):
    findings = []
    prose_words = 0
    hedge_hits = 0

    def add(lineno, rule, sev, snippet):
        findings.append({"file": source, "line": lineno, "rule": rule,
                         "severity": sev, "snippet": snippet.strip()[:120]})

    for lineno, line in _strip_scannable(text):
        low = line.lower()
        prose_words += len(line.split())
        if EMDASH in line:
            add(lineno, "emdash", "high", line)
        for w in VERBS:
            if re.search(WORD_BOUNDARY.format(re.escape(w)), low):
                add(lineno, f"ai-verb:{w}", "high", line)
        for w in ADJECTIVES:
            if re.search(WORD_BOUNDARY.format(re.escape(w)), low):
                add(lineno, f"ai-adjective:{w}", "med", line)
        for w in INTENSIFIERS:
            if re.search(WORD_BOUNDARY.format(re.escape(w)), low):
                add(lineno, f"intensifier:{w}", "med", line)
        for w in TRANSITIONS:
            if w in low:
                add(lineno, f"ai-transition:{w}", "high", line)
        for w in PHRASES:
            if w in low:
                add(lineno, f"filler-phrase:{w}", "high", line)
        for w in META_NOUNS:
            if re.search(WORD_BOUNDARY.format(re.escape(w)), low):
                add(lineno, f"metaphor-noun:{w}", "low", line)
        for w in MARKUP:
            if w.lower() in low:
                add(lineno, f"ai-markup:{w}", "high", line)
        if WHETHER_YOURE.search(line):
            add(lineno, "whether-youre", "high", line)
        if PARALLELISM.search(line):
            add(lineno, "contrast-parallelism", "med", line)
        if DRAMA_HEAD.search(line):
            add(lineno, "dramatic-heading", "high", line)
        for h in HEDGES:
            hedge_hits += len(re.findall(WORD_BOUNDARY.format(re.escape(h)), low))

    # hedging density: >8 per 1000 words
    if prose_words >= 200:
        per_1k = hedge_hits * 1000 / prose_words
        if per_1k > 8:
            findings.append({"file": source, "line": 0, "rule": "hedging-density",
                             "severity": "med",
                             "snippet": f"{hedge_hits} hedges / {prose_words} words = "
                                        f"{per_1k:.1f} per 1k (>8)"})
    return findings


def _self_check():
    bad = ("It's important to note that we must delve into this comprehensive, "
           "significantly robust approach" + EMDASH + "it's not a tool, it's a revolution.")
    good = ("The linter flags emdashes, AI verbs, and filler. It ran on 3 files today "
            "and found 12 issues.")
    bad_f = lint_text(bad, "bad")
    good_f = lint_text(good, "good")
    ok = len(bad_f) >= 5 and len(good_f) == 0
    print(f"slop-lint: --check {'ok' if ok else 'FAIL'} "
          f"(bad={len(bad_f)} findings, good={len(good_f)} findings)")
    return 0 if ok else 1


def main(argv):
    if "--check" in argv:
        return _self_check()
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__.split("Usage:")[1], file=sys.stderr)
        return 2
    targets = []
    if args == ["-"]:
        data = sys.stdin.read()
        all_findings = lint_text(data, "<stdin>")
    else:
        for a in args:
            targets.extend(glob.glob(a, recursive=True) or [a])
        all_findings = []
        for t in targets:
            try:
                with open(t, encoding="utf-8", errors="replace") as fh:
                    all_findings.extend(lint_text(fh.read(), t))
            except OSError as e:
                print(f"skip {t}: {e}", file=sys.stderr)

    if as_json:
        print(json.dumps({"findings": all_findings, "count": len(all_findings)}, indent=2))
    else:
        if not all_findings:
            print("slop-lint: clean")
        else:
            for f in all_findings:
                print(f"{f['file']}:{f['line']} [{f['severity']}] {f['rule']} — {f['snippet']}")
            print(f"\nslop-lint: {len(all_findings)} finding(s)")
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
