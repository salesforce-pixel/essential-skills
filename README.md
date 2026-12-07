# essential-skills

A collection of [Claude Code](https://claude.com/claude-code) **Agent Skills** — reusable, self-contained capabilities you can drop into your local Claude Code setup. New skills get added here over time.

A *skill* is a folder containing a `SKILL.md` (instructions + metadata) and any supporting scripts or assets. Claude Code discovers skills placed under a `skills/` directory in your config and invokes them when a task matches their description.

## Available skills

| Skill | What it does |
|-------|--------------|
| [`afagent-metadata-helper`](skills/afagent-metadata-helper) | Retrieves, deploys, and versions **Agentforce agents** as metadata. Picks between the v68 types (`AiAgentDefinition` / `AiAgentDefinitionVersion`) and the v67-and-earlier types (`Bot`, `BotVersion`, `GenAiPlannerBundle`, `AiAuthoringBundle`), resolves version naming, builds `package.xml` manifests, and separates **draft** deploys from **publish** (which commits a permanent version). Includes verified workarounds for CLI/doc gaps and known retrieve/deploy errors. |
| [`agentforce-apis`](skills/agentforce-apis) | Connects to Agentforce agents from outside the Salesforce UI: the headless **Agent API** (External Client App + client-credentials token, agent ID lookup, sessions, sync and SSE streaming messages, variables, citations, feedback, error codes) — including **Employee Agents** (live-tested: `bypassUser: false`, shared Run As user vs per-user PKCE sign-in on one ECA) — **Enhanced Chat v2** inline mode for service agents, **custom connections** (`AiSurface` / `AiResponseFormat`) that return structured JSON for native UI components, and the **Session Trace OTel API** (beta) for exporting a session to OTLP tools. Ships a stdlib Python Agent API client (client credentials or browser sign-in). |
| [`agentforce-conversation-client`](skills/agentforce-conversation-client) | Embeds the **Agentforce Conversation Client** (Employee Agent chat UI) in external web apps via the `@salesforce/agentforce-conversation-client` Web SDK, or drives the native Agentforce side panel from an LWC via `lightning/accApi` (incl. opening Agentforce Coworker). Covers External Client App OAuth, trusted domains, token + frontdoor URL, agent ID lookup, rendering modes and style tokens. |
| [`agentforce-platform-tracing-stdm`](skills/agentforce-platform-tracing-stdm) | Data 360 SQL over the **Agentforce Session Trace Data Model** (`ssot__AiAgent*` DMOs + Agent Analytics tag/moment DMOs): list sessions, read transcripts, trace topic routing / actions / LLM calls per turn, find failing or slow steps, measure latency and token usage, count metered actions and Flex Credits, compute deflection/abandonment/escalation the way Agentforce Observability does, track Agentforce Coworker adoption, and join feedback, Trust Layer, RAG-quality and platform-trace spans. |
| [`agentforce-voice-partner-telephony-build`](skills/agentforce-voice-partner-telephony-build) | Builds an **Agentforce voice agent behind partner telephony** (Amazon Connect; same pattern for Vonage/Genesys) end to end, verified with real calls: convert a legacy Agent Builder agent to Agent Script, make it voice-ready (modality-aware replies, persona, keywords, fillers), wire the PSTN Agentforce Voice channel, inbound/escalation/rep RoutingFlows (with a screen pop of the agent call) and the Telephony connection, change the Amazon Connect inbound flow to transfer to the agent and resume on escalation, then prove each hop with `VoiceCall` records. Ships scripts to edit exported Amazon Connect flows and RoutingFlow templates. |
| [`agentscript`](skills/agentscript) | Authoritative Salesforce Agent Script (AgentScript) language reference — syntax, blocks, flow of control, model configuration, voice/modality configuration, patterns, complete example agents, and agent metadata/package.xml deployment reference (API v68 and v67-earlier). Grounds any `.agent` file you write or review against correct syntax instead of relying on memory. |
| [`building-data360-semantic-queries`](skills/building-data360-semantic-queries) | Builds and debugs **Data 360 semantic search SQL** — `vector_search()` / `hybrid_search()` — including the index → chunk → source join chain, join-key discovery, pre-filtering, fusion ranking (RRF/LFR/DFR), autodrop, and running it from Apex (`sfsqlquery`, `ConnectApi.CdpQuery`) as a prompt-template data provider. |
| [`calling-prompt-templates-apex`](skills/calling-prompt-templates-apex) | Calls **Prompt Templates from Apex** with `ConnectApi.EinsteinLLM.generateMessagesForPromptTemplate` — from `@AuraEnabled` controllers, `@InvocableMethod`s for Flow, or services — with ready-to-deploy service/controller/invocable/test classes. |
| [`clt-agentforce-actions`](skills/clt-agentforce-actions) | Builds **Custom Lightning Types** that replace the default Agentforce chat UI for agent action input/output with your own LWCs: `LightningTypeBundle` (`schema.json` + per-channel `editor.json` / `renderer.json`), the Apex classes the type projects from, editor/renderer/collection LWCs (`lightning__AgentforceInput`/`Output`, `valuechange`, global copy), and wiring via Input/Output Rendering or Agent Script `complex_data_type_name`. Ships a deployable example and a bundle validator. |
| [`crafting-demo-data`](skills/crafting-demo-data) | Populates and refreshes Salesforce **demo** orgs with realistic, story-coherent data. CREATE new narrative-coherent records (schema-first, dependency-ordered, idempotent via External ID + upsert) or REFRESH stale data in place (roll close dates forward, re-time activities). Org-safety check refuses to write to production; every created record is tagged for clean teardown. |
| [`fetching-salesforce-docs`](skills/fetching-salesforce-docs) | Reliably retrieves official Salesforce documentation (developer.salesforce.com, help.salesforce.com, architect/admin, Lightning Design System), including JS-heavy and shell-rendered pages, via a browser-rendered extractor. Self-provisions an isolated Python + Playwright runtime on first use. |
| [`generating-prompt-template`](skills/generating-prompt-template) | Authors and validates **`GenAiPromptTemplate`** metadata (Flex, Sales Email, Field Generation, Record Summary, Case Email) as deployable `.genAiPromptTemplate-meta.xml`: inputs, Apex/Flow data providers, merge expressions, models, versioning and `package.xml`. |
| [`hxl-widget-builder`](skills/hxl-widget-builder) | Builds **Headless Experience Layer (HXL)** widgets end to end — `UiWidgetBundle` composition/schema, custom Lightning types and renderers, the Apex invocable behind them, and the `McpServerDefinition` wiring that renders them in Claude, ChatGPT and Slackbot. Ships a validator and deployable templates. |
| [`sf-multiframework-development`](skills/sf-multiframework-development) | Builds, runs, deploys and packages **Salesforce Multi-Framework apps** — React/Angular SPAs deployed as `UIBundle` metadata — with the Data SDK (GraphQL query/mutate, cache control, extensions, i18n), styling, ACC embedding, testing and 2GP packaging, plus microfrontend embedding. |

## Install as a Claude Code plugin (recommended)

This repo is also a Claude Code plugin marketplace. Installing the `essential-skills` plugin adds **every skill** in the table above at once, works the same on macOS, Windows, and Linux, and can be updated later with one command — no zips, hidden folders, or copying.

Inside Claude Code, run:

```
/plugin marketplace add salesforce-pixel/essential-skills
/plugin install essential-skills@essential-skills
```

On Claude Code 2.1.275 or later this also works as one step:

```
/plugin install essential-skills --marketplace salesforce-pixel/essential-skills
```

Restart Claude Code and the skills are available. Plugin skills are namespaced, so the slash commands become e.g. `/essential-skills:agentscript`; they still trigger automatically when a request matches.

**Updating:** run `claude plugin marketplace update essential-skills` and then `claude plugin update essential-skills@essential-skills` from a terminal, then restart Claude Code.

> If you previously copied any of these skills into `~/.claude/skills/` by hand, delete those folders after installing the plugin so you don't end up with each skill twice.

## Installing a skill manually

If you'd rather copy skill folders yourself (or only want some of them), use the options below.

Skills live in your Claude Code skills directory:

- **Personal (all projects):** `~/.claude/skills/`
- **Per-project (shared via your repo):** `<your-project>/.claude/skills/`

Pick whichever scope you want, then copy the skill folder(s) into it. Each subfolder under `skills/` in this repo is one installable skill.

### Install all skills globally — one line

Drops every skill in this repo into your personal (`~/.claude/skills/`) directory, available in every project:

```bash
mkdir -p ~/.claude/skills && \
curl -fsSL https://github.com/salesforce-pixel/essential-skills/archive/refs/heads/main.tar.gz \
  | tar -xz --strip-components=2 -C ~/.claude/skills essential-skills-main/skills
```

### Install a single skill globally — one line

Same idea, scoped to one skill folder. Example: `agentscript`.

```bash
mkdir -p ~/.claude/skills && \
curl -fsSL https://github.com/salesforce-pixel/essential-skills/archive/refs/heads/main.tar.gz \
  | tar -xz --strip-components=2 -C ~/.claude/skills essential-skills-main/skills/agentscript
```

> Replace `agentscript` with any other skill folder name from the table above (e.g. `hxl-widget-builder`, `crafting-demo-data`, `fetching-salesforce-docs`).

Both one-liners are safe to re-run any time to update: they never touch other skills already in `~/.claude/skills/`, and they overwrite every file the new version ships with the latest content from `main`. The one thing plain `tar` extraction *doesn't* do is delete files a newer version removed — if a skill's file layout changes, a stale leftover file could remain alongside the new one. For a guaranteed byte-for-byte clean overwrite, use the `rsync --delete` option below instead.

### Other install options

<details>
<summary>Clone and copy with <code>rsync</code> (recommended if you're already cloning the repo)</summary>

```bash
# 1. Clone this repo somewhere
git clone https://github.com/salesforce-pixel/essential-skills.git
cd essential-skills

# 2. Make sure your skills directory exists
mkdir -p ~/.claude/skills

# 3. Copy the skill you want (example: agentscript)
#    --delete keeps the destination identical to the repo (clean install/overwrite)
rsync -a --delete --exclude='__pycache__' \
  skills/agentscript \
  ~/.claude/skills/
```

For a **per-project** install, swap the destination:

```bash
mkdir -p /path/to/your/project/.claude/skills
rsync -a --delete --exclude='__pycache__' \
  skills/agentscript \
  /path/to/your/project/.claude/skills/
```

To install **all** skills this way, loop over the skill folders so `--delete` only cleans inside each skill and never touches other skills you already have in `~/.claude/skills/`:

```bash
for s in skills/*/; do
  rsync -a --delete --exclude='__pycache__' "${s%/}" ~/.claude/skills/
done
```

> ⚠️ Don't run `rsync -a --delete skills/ ~/.claude/skills/` — with the trailing slash, `--delete` makes the destination mirror this repo and **removes every other skill** you have installed.
</details>

<details>
<summary>Manual copy</summary>

Download or clone the repo, then drag the desired folder(s) from `skills/` into `~/.claude/skills/` (or your project's `.claude/skills/`). Delete any `scripts/__pycache__` afterward — it's just generated bytecode.
</details>

For a **per-project** install with the one-liners above, swap `-C ~/.claude/skills` for `-C /path/to/your/project/.claude/skills` (after `mkdir -p`-ing it).

## Overwriting / updating an existing skill

If you already have an older copy of a skill, overwrite it so you get the latest version. Re-running either one-liner from above does this cleanly — it always pulls the current `main` and overwrites the destination. If you cloned the repo instead, `git pull` then re-run the `rsync ... --delete` command for the skill(s) you have installed, which removes stale files the new version dropped:

```bash
cd essential-skills && git pull
rsync -a --delete --exclude='__pycache__' skills/agentscript ~/.claude/skills/
```

**How to tell which version you have:** open the skill's `SKILL.md` and check `metadata.version` in the YAML frontmatter (e.g. `version: "2.0"` under `metadata:`). After overwriting, restart Claude Code so it re-reads the skill directory.

## Activating a skill in Claude Code

Once installed, Claude Code auto-discovers the skill and triggers it when your request matches its description. You can also invoke it explicitly with a slash command, e.g. `/agentscript` (or `/essential-skills:agentscript` when installed as a plugin).

## Requirements

Requirements are per-skill — see each skill's own `README.md` / `SKILL.md`. As a general note, skills that ship Python scripts (like `fetching-salesforce-docs`) provision their own isolated runtime under `~/.claude/` on first run and need `python3` plus internet access for that one-time setup; they do **not** touch your system or project Python.

## Keeping skills current (doc refresh)

Skills built from Salesforce documentation are refreshed against the live doc site by
[`tools/doc-refresh/`](tools/doc-refresh):

- **`sources.json`** lists every tracked skill and where its docs come from — a product
  `llms.txt` index (e.g. `https://developer.salesforce.com/docs/llms-genai.txt`) plus a
  page-name pattern, and/or explicit page URLs.
- **`refresh.py`** copy-replaces (no diffing). *Mirror* skills (`agentscript`) get their
  reference pages overwritten and their version bumped. *Curated* skills (hand-written
  `SKILL.md`) get raw source snapshots under `tools/doc-refresh/snapshots/<skill>/`, so
  `git diff` shows exactly what changed upstream.
- **`/refresh-skills`** (a project skill in `.claude/skills/`) is the fixed routine: pull,
  refresh, review snapshot changes and update affected skills, run `check.py`, commit and
  push to `main`. Open Claude Code in this repo and type `/refresh-skills`, or ask it to
  refresh the skills.
- **`tools/doc-refresh/run.sh`** runs that routine headless (`claude -p`).
  `install-schedule.sh` registers a macOS launchd job that runs it every other Sunday
  morning.

To track a doc set, give `--track` the skill and **any one page** of the docs. It finds
the product index that lists the page (through the master
[`llms.txt`](https://developer.salesforce.com/docs/llms.txt), which links all ~54 product
indexes) and adds an index source matching every page in that page's folder, so new
chapters are picked up automatically:

```bash
python3 tools/doc-refresh/refresh.py --track <skill> \
  https://developer.salesforce.com/docs/platform/multiframework/guide/multiframework-overview.md
python3 tools/doc-refresh/refresh.py --skill <skill>   # fetch the snapshots (baseline for a new skill)
```

- Works for an existing curated skill or a new one (the skill folder must exist). Mirror
  skills are refused.
- `--match '<regex>'` widens or narrows the page set (default: the page's folder, e.g.
  `^platform/multiframework/guide/`). `--index <llms-*.txt URL>` skips the lookup.
  `--dry-run` shows what it would add.
- It writes nothing if the skill's existing index sources already cover those pages.
- A folder or landing URL (e.g. `…/docs/platform/hosted-mcp-servers/guide/`) tracks
  every page under it.
- Only `developer.salesforce.com/docs/…` pages are in the indexes. Old-style atlas URLs
  (`…/docs/atlas.en-us.…/*.htm`) aren't, but most also exist under a new `.md` path that is
  (e.g. `apexref/apex_namespace_sfsqlquery.htm` →
  `platform/apex-ref/references/apex-ref/apex-namespace-sfsqlquery.md`): track that one.
  help.salesforce.com articles and GitHub files still go in a `urls` list in
  `sources.json` by hand.

## Contributing a new skill

1. Create a new folder under `skills/<your-skill-name>/`.
2. Add a `SKILL.md` with YAML frontmatter (`name`, `description`, and a `metadata.version`).
3. Keep scripts and assets inside that folder so the skill stays self-contained and portable (no hardcoded absolute paths).
4. Add the skill to the **Available skills** table above.
5. If it's built from Salesforce docs, add its sources to `tools/doc-refresh/sources.json`
   (`refresh.py --track <skill> <first-page-url>` does this for developer.salesforce.com docs).
6. Open a PR.

## License

[MIT](LICENSE).
