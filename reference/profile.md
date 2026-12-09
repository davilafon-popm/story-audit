# Team profile used by story-audit

story-audit reads the same team profile as story-forge, so a team that uses both configures them once. A team without story-forge copies `templates/profile.audit.template.yaml`, which has only the sections the audit needs.

## Finding the profile

In Claude desktop or Cowork the profile usually lives in a folder on the user's computer: read it with the computer tools (connected folders). Subagents cannot read it; the main conversation copies what they need into the audit package (`reference/audit-package.md`).

1. A path the user gives.
2. `story-forge.profile.yaml` in the working folder (or the folder the user connected).
3. Any other `*.profile.yaml` there (for example a private company profile). If several exist, ask once which one.
4. None found: ask the user for the essentials (tracker, project keys, channels, knowledge base location, findings registry) and offer to save them as a profile.

A real profile holds sites, project keys and page ids: it is private and is never committed to a public repository.

## Sections read

| Section | Used for |
| --- | --- |
| `story.language`, `story.criteria_style`, `story.ai_mentions_allowed` | Report language, scenario keywords, AI mentions |
| `markets[].detect_by` | Which market a ticket or epic belongs to |
| `markets[].tracker` | Site, connector, projects, story and epic types |
| `markets[].tracker.qa` | Issue types and title patterns of QA reviews and bugs (optional) |
| `markets[].channels` | How to tell mobile and web stories apart, and each channel's design file |
| `markets[].knowledge_base` | Writing rules, standard behaviors and the accepted-differences table |
| `markets[].findings` | Findings registry storage and location |
| `markets[].learning.brief` | The ecosystem's learning brief that writers read first (`reference/ecosystem.md`) |
| `markets[].data` | Market facts checked in the stories |
| `governance` | Who approves lessons and rules |
| `audit` | Mode (shadow/active), weights, thresholds, promotion threshold, records, QA ledger and report locations |
| `agents.routing` | Model per subagent (`audit_collector`, `story_auditor`, `story_auditor_batch`, `qa_classifier`) |

## Channels

```yaml
channels:
  - id: mobile
    detect_by: { component: "APP-MOBILE", title_prefix: "MO:" }
    design_file: ""          # key/URL of the mobile design file
  - id: web
    detect_by: { component: "APP-WEB", title_prefix: "WEB:" }
    design_file: ""
```

A story belongs to the first channel whose `component` or `title_prefix` matches. A story that matches none is reported as "channel unknown" and audited at level 1 only.
