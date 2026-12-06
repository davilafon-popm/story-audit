# Check catalog (v1)

> This file is shared, word for word, by story-forge and story-audit (`reference/check-catalog.md` in each plugin). Each repository (story-forge and story-audit) checks that its copy matches the other one (`tools/check_shared_contracts.py`, run in CI). Change both or neither. Check IDs are stable: never renumber or reuse an ID; retire it instead.

Every finding, lint result, lesson and audit record cites the check ID, so a finding from the writer's lint and one from the audit can be compared.

## Columns

- **ID** · **Check** · **Moment**: `draft` (can run on a draft before publishing — used by the writer's lint), `published` (needs the ticket: attachments, history, QA), `feature` (several stories of one feature in one channel), `channels` (mobile vs web) · **Default severity** · **Type** (as in `reference/findings-format.md`).

## Story checks

| ID | Check | Moment | Default severity | Type |
| --- | --- | --- | --- | --- |
| Q-01 | Template sections present and in order; criteria numbered as the profile says | draft | fix | syntactic |
| Q-02 | No struck-through, duplicated or broken-numbered criteria; no migration notes; no literal formatting symbols (`*`, `\n`) | draft | fix | syntactic |
| Q-03 | One trigger per criterion: more than one "when" → split, or merge into one criterion with a wider scope | draft | fix | syntactic |
| Q-04 | Keywords in order given → when → then; "given" is the state before the action, never the system's response (a service result belongs to "when … and the service responds …" or to "then") | draft | fix | syntactic |
| Q-05 | Size within the profile's thresholds (`audit.thresholds`: criteria per story, lines per "then") | draft | suggestion | pragmatic |
| Q-06 | No vague or optional words in a requirement (lists below) | draft | fix | pragmatic |
| Q-07 | No criterion contradicts another criterion, the description, the scope or the out-of-scope list (quote both sides) | draft | blocks | semantic |
| Q-08 | Reachability: every "then" can actually happen; no condition made impossible by another criterion (e.g. a button disabled until fields are complete, plus a message shown "when the user tries to continue" with empty fields) | draft | blocks | semantic |
| Q-09 | The actor and goal ("as a … I want … so that …") match the cases the criteria cover | draft | fix | semantic |
| Q-10 | Channel purity: actor, controls, gestures, design file and title prefix belong to the story's channel | draft | blocks | channel |
| Q-11 | The story does not exclude the very case it exists for | draft | blocks | semantic |
| Q-12 | Visual references: each criterion with a screen has its image from the channel's design; a criterion without a screen has no visual-reference line; the same image is never in two criteria — if two criteria need it, widen one criterion's scope so it covers both behaviors; several images in one criterion only when they show different states | draft | fix | syntactic |
| Q-13 | Services and catalogs: every validation, query and list names its service or catalog (inventory name or explicit pending); none invented | draft | blocks if invented · fix if missing | pragmatic |
| Q-14 | Knowledge-base rules: applicable active rules are cited by exact name; rules to be defined appear as explicit pending items with who decides; no citation of a rule that does not exist | draft | fix | pragmatic |
| Q-15 | Market data belong to the story's market (phone, ID document, currency, geographic catalogs, links, social networks) | draft | blocks | market-data |
| Q-16 | Every approved lesson of the findings registry whose "applies when" matches is handled | draft | fix | pragmatic |
| Q-17 | Every "then" is observable by QA: a visible text, state, navigation or service call; pending items say who decides | draft | fix | pragmatic |
| Q-18 | Every service or catalog that can fail has its error behavior | draft | blocks | semantic |
| Q-19 | Every message is a literal text or comes from the error catalog by code; never "the message received" and never a technical code on screen | draft | fix | pragmatic |
| Q-20 | Language: in a multilingual product the story cites the language rule, says where texts in the other languages come from (design, CMS) and what is not translated (names that come from the core system, aliases) | draft | fix | pragmatic |
| Q-21 | Input and output formats are defined: amounts (decimals, separators, maximum), text (accents, ñ, allowed characters), dates and times, timeouts | draft | fix | pragmatic |
| Q-22 | No filler lines ("related stories: none confirmed"); sentences still read well after an item was removed | draft | suggestion | syntactic |
| Q-23 | If AI mentions are not allowed, nothing mentions Claude or AI tools | draft | blocks | syntactic |
| Q-24 | Published ticket: every attachment embedded once, no loose attachments, images match their criteria | published | fix | syntactic |
| Q-25 | UI texts are quoted literally from the design | draft | fix | pragmatic |
| Q-26 | Sample data shown in the design are not turned into requirements | draft | fix | pragmatic |
| Q-27 | Minimum coverage: happy path, one more relevant behavior, and a validation or alternative path | draft | fix | pragmatic |
| Q-28 | Nothing confirms success without a real service response | draft | blocks | semantic |
| Q-29 | Scope matches the ticket title; related stories listed only when confirmed; elements visible in the design without behavior are in "out of scope" | draft | fix | pragmatic |

## Feature checks (one feature, one channel, across stories and sprints)

| ID | Check | Moment | Default severity | Type |
| --- | --- | --- | --- | --- |
| Q-30 | Gap: an item out of scope in one story that no sibling covers or explicitly defers | feature | blocks | semantic |
| Q-31 | Overlap: the same element defined in two stories with different texts, rules or limits | feature | blocks if behavior differs · fix if wording only | semantic |
| Q-32 | Shared-element drift: a reused component described differently; propose one canonical text and its owner story | feature | fix | semantic |
| Q-33 | Moved or lost scope: what left a story in a later sprint appears in another story or an explicit deferral; later additions do not contradict developed stories | feature | blocks if lost | semantic |
| Q-34 | Broken reference: "covered in KEY" that does not cover it, or points to a closed or cancelled ticket | feature | fix | pragmatic |

## Channel checks (one feature, mobile vs web)

| ID | Check | Moment | Default severity | Type |
| --- | --- | --- | --- | --- |
| Q-40 | A business rule (validation, limit, message, state, service, market data, session rule) differs without justification | channels | blocks | channel |
| Q-41 | A flow exists in one channel only (reported, not judged) | channels | suggestion | channel |

A difference explained by the nature of the channel AND shown in that channel's design, or listed in the accepted-differences table, is not a finding.

## Severity by impact

The default severity can be changed only with a one-line reason in the finding:

- **blocks** — QA cannot test it as written, or the main path behaves in contradictory ways, or wrong market data or invented sources.
- **fix** — ambiguous, but a reasonable reader would interpret it one way; or a missing element QA will ask about.
- **suggestion** — form, wording or size; no behavior changes.

## Confidence

- **high** — verified by quoting the text in the story and, when relevant, in the source (rule, design image, QA item).
- **medium** — one source, or a direct inference from the story text.
- **low** — the source was not available (no design access, no registry); goes to "To check" and does not count in the score.

## Vague and optional words (extend per language and domain)

- Spanish: adecuado, apropiado, correcto (sin decir cuál), rápido, ágil, amigable, intuitivo, según corresponda, en lo posible, si aplica, de ser necesario, etc., entre otros, y/o, varios, algunos, normalmente, eventualmente, debería poder, mensaje genérico, error correspondiente, el mensaje recibido, formato válido (sin definirlo), con el formato del diseño, "por ejemplo" dentro de una regla, flujo de … (sin nombrar la pantalla de llegada).
- English: appropriate, adequate, fast, user-friendly, intuitive, as needed, if applicable, where possible, etc., and/or, some, several, normally, eventually, should be able to, generic message, the message received, valid format (undefined), as designed (undefined), "for example" inside a rule.
