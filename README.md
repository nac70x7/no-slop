# No-Slop Writing Kit

A Claude Code plugin that catches the tells of AI-written text before you publish or send it. It runs a deterministic linter over any draft and flags the patterns that make prose read like a machine wrote it: emdashes, filler phrases, AI verbs and adjectives, fake enthusiasm, dramatic headings, hedging overload, and hallucinated citation markup.

The linter reports; it never edits. You stay in control of every change.

## Why

AI drafts share a house style, and readers have learned to spot it. The fix is not a better prompt; it is a checklist applied every time. This plugin ships that checklist as a skill plus a scanner, so "make it not sound like AI" becomes a step you can run and verify instead of a vibe.

It is stdlib-only Python, off-API, and host-agnostic. No key, no network call, no cost per run.

## Install

```
/plugin marketplace add nac70x7/no-slop
/plugin install no-slop@nac70x7
```

Then invoke the skill on any draft:

```
/no-slop:no-ai-slop
```

Or run the scanner directly:

```
python3 slop_lint.py draft.md
python3 slop_lint.py --json draft.md
cat draft.md | python3 slop_lint.py -
```

Exit code 0 means clean, 1 means findings, 2 means a usage error.

## What it checks

24 rules across banned lexicon, filler phrases, structural uniformity, fabricated claims, and citation markup. The full table lives in `skills/no-ai-slop/SKILL.md`. Prose only: code, tables, config, and quoted source text are exempt, and the scanner skips them.

Run the scanner on itself to see it work:

```
python3 skills/no-ai-slop/slop_lint.py --check
```

## Credit

The rule set and banned lexicon are reimplemented from Louis Rossmann's [`no_ai_slop_writing_rules`](https://github.com/realrossmanngroup/no_ai_slop_writing_rules). The word-lists and methods are facts, reused freely; this linter, skill, and packaging are original work.

## License

AGPL-3.0-only. See `LICENSE`. Contributions require a Developer Certificate of Origin sign-off (`git commit -s`).
