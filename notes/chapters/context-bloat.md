# Context Bloat — study guide

[← Study guides](README.md) · [Lesson log](../README.md)

> Every enabled MCP server ships its whole tool catalog to the model on every call. A tool you
> never use is a tax you pay on every turn.

Based on the Chapter 10 curriculum supplied on 2026-12-18. Companion to
[`token-economics.md`](token-economics.md) (why context costs money) and the
[10.5 lesson entry](../README.md#chapter-10) (what the exercise changed).

## The mental model: a toolbox you carry, not a toolbox in the garage

An MCP server is a toolbox. **Enabling** it means carrying that toolbox on your back for the
entire session — the model sees the name, description, and parameter schema of every tool in it,
whether or not it ever reaches for one. **Disabling** it leaves the toolbox in the garage: the
config stays, the weight goes.

Two consequences follow directly:

- **Tool bloat is context bloat.** The catalog is input tokens on every model call, before any
  work happens. Ten servers with ten tools each is a permanent tax on every turn.
- **Too many tools confuse the model.** Beyond the token cost, a long catalog makes tool
  selection harder — similar-sounding tools compete, and the model picks wrong or wastes a step
  deciding. Fewer, sharper tools are easier to choose between.

The OpenCode team's own practice is the calibration: very few MCPs, and the ones they keep are
personal to their work (PostHog for product metrics, a marketing API for budgets) — not a
company-wide pile of integrations. **Add a server when the agent needs it; don't pre-install
everything you might ever use.**

## Cheat sheet

| Goal | Where | Shape |
| --- | --- | --- |
| Turn a whole server off, keep its config | `opencode.jsonc` → `mcp.servers.<name>` | `"disabled": true` |
| Turn it back on | same entry | remove `disabled` (or set `false`) |
| Deny one tool from a server | `opencode.jsonc` → `permissions` | `{ "action": "<mcp>_<tool>", "resource": "*", "effect": "deny" }` |
| Find the exact tool name | ask the agent | "List all tool names currently available to you, one per line." |

MCP tool actions use the format **`<mcp-name>_<tool-name>`**. OpenCode normalizes unsupported
characters to underscores, so a tool called `query-docs` on server `context7` becomes
`context7_query-docs`. If you're unsure of the exact name, ask the agent — the catalog is already
in its context.

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "context7": {
        "type": "remote",
        "url": "https://mcp.context7.com/mcp",
        "disabled": true
      }
    }
  }
}
```

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "permissions": [
    { "action": "context7_query-docs", "resource": "*", "effect": "deny" }
  ]
}
```

## Deep notes

### Disabled vs. deleted vs. denied

Three different states, and the difference matters:

| State | Config entry | Tools in context | Re-enable cost |
| --- | --- | --- | --- |
| Enabled | present, no `disabled` | all of them | — |
| Disabled | present, `"disabled": true` | none | flip one field |
| Deleted | absent | none | re-add URL, headers, OAuth |
| Tool denied | present + permission rule | all *except* the denied one | remove the rule |

`disabled: true` is the middle ground: it **keeps the configuration but prevents OpenCode from
connecting**. That preserves the URL, headers, and OAuth setup so re-enabling is one field, not a
re-onboarding. Deleting the entry throws that away.

A permission rule is narrower: the server still connects and its other tools still load, but the
named tool is blocked. Use it when a server is mostly useful but one tool is dangerous or noisy.

### Absent is not disabled

A check that asserts a server is disabled expects the entry to **exist** with `disabled: true`.
Deleting the entry fails it. This bit the 10.5 exercise: the first submission had no `celesketch`
entry at all, and the check wanted it present and switched off. The lesson's intent is "keep the
config, drop the weight" — which only makes sense if the config is still there.

### The catalog is already in the agent's context

You don't need to guess tool names from docs. The model can see every tool currently loaded, so
"list all tool names currently available to you, one per line" is a reliable way to get the exact
`<mcp>_<tool>` strings for a permission rule. This is also a quick way to *audit* bloat: if the
list is long and you don't recognize half of it, some server is costing you tokens for nothing.

### Why "just a few tools" adds up

Each tool's schema is a name, a description, and a parameter list — often a few hundred tokens.
A server with ten tools can be a few thousand tokens, carried on every call. Multiply by the
number of calls in a session (see [`token-economics.md`](token-economics.md): one turn can be
many calls) and an unused server is a steady drain. Caching may discount the repeated prefix, but
it does not remove it from the context window.

### The right number of MCPs

There's no fixed cap, but the test is the same as for context generally: **does the next task
need it?** If a server is for a workflow you run weekly, disable it and flip it on for that
session. If it's for something you've never asked the agent to do, delete it. The OpenCode team
running two personal servers is the signal: keep the set small and specific to your actual work.

## Pitfalls

1. **Pre-installing every integration "just in case."** Each one taxes every turn whether used or
   not.
2. **Deleting instead of disabling.** You lose the URL, headers, and OAuth setup; re-enabling
   becomes re-onboarding.
3. **Assuming absent passes a "disabled" check.** The entry must exist with `disabled: true`.
4. **Guessing the tool action name.** Use `<mcp>_<tool>` with underscores; ask the agent for the
   exact string if unsure.
5. **Denying a tool when you meant to disable the server.** A deny rule leaves the rest of the
   catalog loaded; `disabled: true` removes all of it.
6. **Forgetting that a denied tool still shows in the catalog.** The permission blocks the call,
   not the description — so it still costs tokens.
7. **Ignoring tool-selection confusion.** Too many similar tools make the model pick wrong, not
   just pay more.

## Retention plan

- **Today:** explain the toolbox-on-your-back model and the three states (enabled / disabled /
  deleted) without looking.
- **Day 3:** from memory, write the `disabled: true` snippet and the permission-rule snippet, and
  say what `<mcp>_<tool>` looks like for a hyphenated tool name.
- **Day 7:** audit your own `opencode.jsonc`. For each server, ask "did I use this in the last
  week?" Disable the ones you didn't. Ask the agent to list its current tools and see how long
  the list is.
- **3-2-1 before you close:** three servers you'd disable today, two differences between
  disabling and denying, one sentence on why absent ≠ disabled.

## Active recall

<details><summary>1. Why does an unused MCP server still cost you?</summary>
OpenCode describes all of its tools to the model on every call. That catalog is input tokens
whether or not any tool is invoked.</details>

<details><summary>2. What does <code>"disabled": true</code> do, and what does it preserve?</summary>
It prevents OpenCode from connecting to the server, so its tools don't load — while keeping the
configuration (URL, headers, OAuth) so you can re-enable it later.</details>

<details><summary>3. What's the difference between disabling a server and denying one of its tools?</summary>
Disabling removes the whole catalog and stops the connection. Denying one tool blocks just that
call; the server still connects and the other tools (and the denied tool's description) still
load.</details>

<details><summary>4. What's the action name for the <code>query-docs</code> tool on the <code>context7</code> server?</summary>
<code>context7_query-docs</code> — <code>&lt;mcp-name&gt;_&lt;tool-name&gt;</code>, with unsupported
characters normalized to underscores.</details>

<details><summary>5. How do you find the exact tool names currently loaded?</summary>
Ask the agent: "List all tool names currently available to you, one per line." The catalog is
already in its context.</details>

<details><summary>6. Why can too many tools hurt beyond the token cost?</summary>
A long catalog makes tool selection harder — similar tools compete and the model can pick wrong
or waste steps deciding. Fewer, sharper tools are easier to choose between.</details>

<details><summary>7. A check says a server must be disabled, but the entry is missing. Why does it fail?</summary>
Absent ≠ disabled. The check expects the entry to exist with <code>disabled: true</code>; deleting
it removes the config the lesson wants preserved.</details>

<details><summary>8. What's the OpenCode team's calibration for how many MCPs to run?</summary>
Very few — two personal ones (PostHog, a marketing API), not shared across the team. Add a server
when the agent needs it; don't pre-install everything you might use.</details>

## 中文摘要

这一章讲 **context bloat（上下文膨胀）**：每个启用的 MCP 伺服器都会把它的工具目录
（名称、描述、参数结构）在每次模型调用时送进上下文，不管模型有没有真的调用。所以
**工具膨胀就是上下文膨胀**，而且工具太多还会让模型选错工具。OpenCode 团队自己只开
两个个人用的 MCP（PostHog 和行销 API），原则是「需要时才加，不要预先装一堆」。

关闭整个伺服器：在 `opencode.jsonc` 的 `mcp.servers.<name>` 加 `"disabled": true`，
设定会保留（URL、headers、OAuth 都还在），只是不再连线，之后改回来只要一个栏位。
只关单个工具：在 `permissions` 加
`{ "action": "<mcp>_<tool>", "resource": "*", "effect": "deny" }`，工具动作名称格式是
`<伺服器名>_<工具名>`，不支援的字元会转成底线（例如 `context7_query-docs`）。不确定
确切名称时，直接问 agent「列出目前可用的所有工具名称」——目录本来就在它的上下文里。

三个状态要分清：**启用**（工具全部载入）、**停用**（设定留着、工具不载入）、**删除**
（设定没了，重新启用要重新设定）。另外「不存在」不等于「已停用」：检查会要求条目存在
且 `disabled: true`，直接删掉反而会失败。

**Mnemonic:** Disable the server, don't delete it; deny the tool, don't guess its name.

**口诀：** 停用伺服器、别删设定；封锁工具、先问名称。
