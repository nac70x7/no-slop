---
name: no-ai-slop
description: Lint AI-written prose for slop before publishing or sending it. Flags emdashes, filler phrases, AI verbs and adjectives, fake enthusiasm, dramatic headings, and hallucinated citation markup. Report-only; run it on any draft, message, doc, or copy that an AI helped write.
---

# No-AI-Slop

Catch the tells that mark machine-written text, then fix them. Run the linter, read the findings, apply each rule's fix.

## Run the linter

The bundled scanner is deterministic and stdlib-only. It reports; it never edits.

```
python3 "${CLAUDE_PLUGIN_ROOT}/skills/no-ai-slop/slop_lint.py" <file-or-glob>
python3 "${CLAUDE_PLUGIN_ROOT}/skills/no-ai-slop/slop_lint.py" --json <file>
cat draft.md | python3 "${CLAUDE_PLUGIN_ROOT}/skills/no-ai-slop/slop_lint.py" -
```

Exit code 0 means clean, 1 means findings, 2 means a usage error. Each finding prints as `file:line [severity] rule — snippet`, so you can jump straight to the offending line.

## Fix what it flags

The one move behind every rule: replace the vague claim with a specific, checkable fact. Apply the fix column for each finding.

| # | Rule | The fix |
|---|------|---------|
| 1 | No emdashes. The `—` character is banned. | Semicolon, period, comma, parentheses, or restructure. |
| 2 | No unsourced statistics. | If you cannot point to where a number comes from, cut it. |
| 3 | No parenthetical clarifications in headings. | Trust the reader. |
| 4 | No intensifiers (extremely, dramatically, significantly, truly, literally). | Prove it with a fact or cut the word. |
| 5 | No hollow statements. Every claim ends on a concrete detail. | If it cannot, delete the sentence. |
| 6 | No repeated talking points. Say it once. | Duplicates are padding. |
| 7 | Vary structure. Three sections of identical shape is a pattern. | Break it: vary paragraph count, sentence rhythm, how each opens. |
| 8 | Reference without narrating the reference. | No "as discussed above" or "as we will see". Make the connection and move on. |
| 9 | No performative urgency without a reason. | "Act now" needs a real deadline or penalty in the same sentence, or cut it. |
| 10 | No scare quotes on normal words. | Quotation marks only for actual quotations from a named source. |
| 11 | No filler phrases (In today's world, It's important to note, When it comes to). | Open on the fact. |
| 12 | Never start a sentence with "Whether you're". | Rewrite. |
| 13 | Write like a researcher, not a copywriter. | If a sentence could sit on any generic site unchanged, anchor it to a fact, name, date, or detail. |
| 14 | No synthetic enthusiasm. | No exclamation marks or cheerleading. The evidence carries the weight. |
| 15 | No weasel words (helps ensure, may be able to, can potentially). | Either it does or it does not. Commit or cut. |
| 16 | No dramatic, clickbait, or vague headings. | A heading names what the section contains, not what it means. |
| 17 | No fabricated case studies or scenarios. | Only describe a specific, documented incident you can point to. |
| 18 | No fabricated history or milestones. | Every date and event must be real. |
| 19 | No fabricated attributions. | Never put a position in a named person's mouth by inference. Trace every quote to a real source. |
| 20 | No AI transition phrases (Furthermore, Moreover, That being said, At its core). | Plain connectors: also, and, but, however, still. |
| 21 | No AI verbs (delve, leverage, utilize, facilitate, foster, bolster, underscore, unveil, streamline). | explore, use, help, encourage, strengthen, highlight, reveal, simplify. |
| 22 | No academic AI tells (shed light on, a myriad of, paramount, prior to, the fact that). | clarify, many, key, before, "that". |
| 23 | Quote sources accurately; set off long ones. | Verbatim inside quotes; mark edits with `[brackets]`; block-set quotes over about 15 words with a named attribution. |
| 24 | No research-process narration. | Report what you can support; silently omit what you cannot. |

## Scope

Prose only. Code, tables, config, markup, and verbatim quoted source text are exempt, and the linter skips them. The structural checks apply to essays and paragraphs, never to purpose-built tables or specs.

## Credit

The rule set and banned lexicon are reimplemented from Louis Rossmann's [`no_ai_slop_writing_rules`](https://github.com/realrossmanngroup/no_ai_slop_writing_rules). The word-lists and methods are facts, reused freely; this linter and skill are original work.
