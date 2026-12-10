# Repo conventions

Invoke the `writing-for-agents` skill before you write or edit a skill or this file.

Each plugin is a folder at `plugins/<plugin>/`, with one folder per skill at
`plugins/<plugin>/skills/<name>/SKILL.md`. Plugins split by audience, the people who would install
them. Add a plugin only when a skill's audience matches none of the existing ones.

## Names

- Name a skill that does a task by the task, verb first, with no prefix: `open-pr`,
  `send-slack-message`, `walk-through-pr`. Name a skill that holds a standard by its topic:
  `principles`, `technical-writing`.
- The skill folder name and the `name` in frontmatter match.
- Skill names stay unique across this repo and `hubermjonathan/skills-work`, whose skills install
  beside these. `npx skills` installs skills flat by name, and a bare `/<name>` runs a skill, so a
  reused name hides another.
- Name a plugin for its audience, in kebab-case: `engineering`, `design-profile`.

## Agent agnostic

Every skill works in any agent that loads `SKILL.md` files. Skill text names no agent's tools,
models, or file paths: say "invoke the `x` skill", "spawn a background subagent", "run it as a
background process", not an agent's tool names. When a script needs to know about specific agents,
such as where each one stores session logs, the script holds that list with an env var override,
and the skill text stays generic.

To ask the user set questions, such as which source to mine or which steps need them, a skill
invokes `ask-me`. It invokes `grill-me` only to interview the user in rounds until open decisions
are settled.

## Waiting

When a skill waits on CI, a deploy, or a bot, say how to tell it's done from a signal the agent can
check, such as a check run, a run's status, or the live version, and what failure looks like. Leave
out how long it usually takes: CI load and service size change that, so a duration goes stale. A
polling interval or a soak time the user chose is fine.

## Stages

A stage skill, such as `open-pr` or `push-pr`, does its one stage, reports what it finished, and
stops. Only a factory skill, which runs every stage of a change, starts the next stage. A stage
skill may still invoke another skill for work its own stage needs, the way `open-pr` gets its
evidence from `verify`.

## Invocation

A skill that needs another skill's work invokes it by name at the step that needs it, as in
"invoke the `brief` skill". It never counts on the other skill's description to trigger.
Dependencies can't form a cycle, so `agents` names no `engineering` skill.
`communication` stands alone: its skills invoke only `communication` skills, so it needs no other
plugin.

A skill whose work a company may add its own rules to invokes `<topic>-conventions` first, if one is installed, as `send-slack-message` does with `slack-conventions`. Its callers name only the skill. The hook adds no dependency. A plugin here may ship its own conventions skill beside the skill it covers, as `engineering` does with `walk-through-pr-conventions`, and that skill defers to any other installed conventions skill of the same name.

Choose model-invoked or user-invoked as `writing-for-agents` describes. Mirror the choice in both
harnesses, so it never differs by agent:

| | `SKILL.md` frontmatter | `agents/openai.yaml` | `description` |
|---|---|---|---|
| Model-invoked, the default | `name`, `description` | `interface` only | Model-facing: when to use the skill, written as `writing-for-agents` describes |
| User-invoked | adds `disable-model-invocation: true` | adds `policy.allow_implicit_invocation: false` | Human-facing: a one-line summary read while browsing slash commands |

`agents/openai.yaml` holds Codex-only presentation metadata, `interface.display_name` and
`interface.short_description`, plus the policy for a user-invoked skill. The short description is
a few plain words on what the skill does. Every other agent ignores the file, so nothing else goes
there.

## Manifests

`.claude-plugin/marketplace.json` is the only manifest, and it lists every folder under
`plugins/`. Claude Code and Codex both read it, and each reads a plugin's entry as that plugin's
manifest, so no plugin has a manifest of its own. Don't add a Codex
marketplace at `.agents/plugins/marketplace.json`, because Codex reads that file ahead of this one.

- A plugin's `description` says what the plugin is for in a few words. Its README table lists the
  skills.
- A plugin's `dependencies` list each plugin whose skills it tells the agent to invoke by name,
  and each plugin whose skill one of its skills overlays, such as a `<topic>-conventions` skill
  that adds a company's rules to a public skill.
- Leave `version` out of the manifest, so each commit counts as a new version and an update always
  pulls it.
- To rename a plugin, map its old name to its new name in `renames`, so existing installs follow
  it. To remove a plugin, map its old name to `null`. `renames` is append-only, so keep every entry.

## README

Every skill has one row in its plugin's table in `README.md`, and its **User invoked** cell matches
`disable-model-invocation`. A new plugin gets its own table.

## After a change

A merged skill change reaches Claude Code and Codex on their own. Each refreshes the marketplace in
the background during a session, and the next session loads the new skills. Claude Code does this
only with auto-update on, which dot turns on. For an agent set up with `npx skills`, run
`npx -y skills update`.
