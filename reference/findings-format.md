# Findings registry format (v1)

> This file is shared, word for word, by story-forge, story-audit and story-verify (`reference/findings-format.md` in each plugin). Each repository checks that its copy matches the others (`tools/check_shared_contracts.py`, run in CI). Change every copy or none.

The findings registry is the memory that connects auditing, verifying and writing (see `reference/ecosystem.md`). Audits, verifications, sprint retros and the Product Owner's own corrections add **candidate** lessons; the Product Owner approves them; writers read the **approved** lessons that apply before drafting the next story. A lesson that repeats is promoted to a rule of the market's knowledge base.

## Where it lives

One registry per market, set in the team profile:

```yaml
markets:
  - id: main
    findings:
      storage: wiki          # wiki | repo | local
      location: ""           # wiki page id/URL, or a path to a markdown file
```

- `wiki`: one page next to the market's knowledge base, so the team and every session can read it.
- `repo` or `local`: a markdown file built from the findings template that ships with story-audit in a git repository or a shared folder.
- Empty `location`: no registry; skills work as before and say once that lessons are not being kept.

Never read or write another market's registry.

## Columns

| Column | Content |
| --- | --- |
| Code | `L-<market>-NNN`, never reused |
| Lesson | One sentence, at most ~30 words, with no ticket keys, screen names or people: it must read as a general rule |
| Applies when | Market · channel (`mobile`, `web`, `all`) · the situation, e.g. "the story shows accounts, products or aliases" |
| Level | `story` · `feature` · `channels` |
| Type | `syntactic` (format, structure) · `pragmatic` (ambiguity, gap, vague word) · `semantic` (contradiction, scope) · `market-data` · `channel` |
| Source | `audit` · `verify` · `qa-review` · `bug` · `po-correction` · `retro` |
| Evidence | Ticket keys and the point or criterion, e.g. "ABC-512 point 1; ABC-515 point 2" |
| Before / after | The text that failed and the corrected text, one short line each |
| Repeats | How many times the same lesson has been seen |
| Status | `candidate` → `approved` → `rule` → `retired`; or `rejected` |
| Decision | Date, who decided, and the reason when rejected or retired |

## Lifecycle

1. **Inbox.** Audits, retros and correction logs only ever add `candidate` rows. Before adding, search for an existing row with the same lesson: if found, add the evidence and increase `Repeats` instead.
2. **Approval.** Only the Product Owner (or the approver in `governance`) moves a row to `approved` or `rejected`. A rejected lesson stays in the registry so the same candidate is not proposed again.
3. **Genericity test.** If the lesson cannot be written without project names, it is a one-off: fix the story and do not register it.
4. **Promotion.** When an approved lesson reaches `audit.promote_after` repeats (default 3), or earlier if the Product Owner decides, propose it as a rule of the knowledge base (writing rule or standard behavior) and as a lint check. Once added there, set the row to `rule` with the rule's name.
5. **Retirement.** A lesson covered by a newer rule, or no longer valid, moves to `retired`; writers stop reading it.

## How writers use it

Before drafting, the writer reads the market's learning brief (`reference/ecosystem.md`) when it exists; otherwise the source reader loads the `approved` rows whose **Applies when** matches the story's market, channel and situation, and passes them to the writer with the context package. The draft carries a short table "Previous findings applied" (lesson code → criterion where it was handled); this table is part of the draft for the Product Owner and is not published to the tracker. The lint step checks that every applicable approved lesson is handled.

## Writing to the registry

- Read the page or file first and keep every other row unchanged.
- Add rows at the end of the table; never renumber codes.
- Change `Status` only with the Product Owner's decision in the conversation.
- If `ai_mentions_allowed` is false, nothing written mentions Claude or AI tools.
