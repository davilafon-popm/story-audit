# Audit package (input of every subagent)

Subagents start with an empty context: they get only what the main conversation passes. Build this package once per run and give each subagent the parts it needs. Never send a subagent off with only a ticket key.

```
AUDIT PACKAGE v1
Plugin root: <absolute path of the installed story-audit folder>   (paths in the catalog are relative to it)
Mode: shadow | active                                              (audit.mode in the profile)
Market: <id, name> · Channel: <mobile | web | unknown> · Report language: <story.language>
Profile extract: tracker site and connector, project, story/epic types, channel detection, QA detection,
                 market data (phone, ID document, currencies, catalogs), template sections, thresholds, ai_mentions_allowed
Rules: one line per knowledge-base rule that may apply — exact name · status (active / to be defined) · literal text
Registry: every row of the market's findings registry (all statuses, so repeats and rejected lessons are visible)
Design evidence: per criterion, the image already embedded in the ticket (name), or the design summary,
                 or "no design access" (then traceability findings are low confidence)
Story: key, title, status, sprint, component, full description, attachments list, replies on the ticket
QA: each QA item linked to the story with its numbered points, labels and replies
Previous audit: the last audit record of this story (date, version, findings and decisions), if any
Verification: the latest story-verify record of this story, if any (result, defect code and observed text per criterion)
Checks to run: catalog IDs for this level
```

## Where each part comes from

- **Plugin root:** the folder that contains this file's `reference/` folder. When the skill is loaded, its base directory is `<plugin root>/skills/<skill>`; pass the parent of `skills/`.
- **Profile:** see `reference/profile.md`. In Claude desktop or Cowork the profile usually lives in a folder on the user's computer: read it with the computer tools (connected folders) and copy the needed sections into the package. Subagents do not read the user's computer.
- **Design evidence, in order:** (1) images already embedded in the ticket (attachments named per criterion); (2) the design reader of the writing plugin if installed (story-forge `sf-design-reader`, or the team's own); (3) the design link alone → mark traceability checks low confidence.
- **Registry, rules, QA:** read once per run; for a feature run, read them once and reuse for every story. Knowledge-base pages use the same cache as the writer: `<working folder>/kb-cache/<market>/<pageId>-v<version>.md`, read again only when the page version changes.
- **Verification evidence:** if story-verify left a verification record for the story (`verify.records.location`), add its latest results per criterion (result, defect code, observed text). It shows what the app really did and makes QA attribution sharper.
- **Previous audit:** from the audit records location (`reference/audit-record.md`).

## Size

Keep the package under ~6,000 words per story. For long stories, send the description and the QA items in full and summarize rules to the ones whose components appear in the story.
