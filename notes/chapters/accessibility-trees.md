# Accessibility Trees — study guide

[← Study guides](README.md) · [Lesson log](../README.md)

> A screenshot shows what a page looks like. An accessibility tree says what its controls *mean*.

Based on the Chapter 10 curriculum supplied on 2026-12-19. Companion to
[`browser-automation.md`](browser-automation.md) (how the agent drives the browser) and
[`context-bloat.md`](context-bloat.md) (why concise text beats pixels in context).

## The mental model: a semantic index of the page

The browser builds the accessibility tree **straight from the DOM**. It's the same tree screen
readers use, so it carries ARIA semantics that assistive technology and browser tools both
understand. Each node answers four questions:

| Field | Example | Why it matters |
| --- | --- | --- |
| **Name** | `Add application` | How you address the control |
| **Role** | `button` | What kind of thing it is |
| **State** | `enabled` | Whether it can be used right now |
| **Description** | extra context | Fills in when the name isn't enough |

A snapshot is just concise plain text:

```text
- heading "Applications" [level=1]
- button "Add application"
- textbox "Company"
- combobox "Status" [value="Applied"]
```

That's the whole point: the agent targets controls **by meaning** — `button "Add application"` —
instead of estimating screen coordinates. For most use cases it's faster, more reliable, and works
with a text-only model.

## Cheat sheet

| Goal | What to ask for |
| --- | --- |
| See the page as the agent sees it | "Snapshot the accessibility tree of this page." |
| Find a control | "Which node has role `button` and name `Add application`?" |
| Check state | "Is the submit button enabled or disabled right now?" |
| Check a value | "What is the current value of the `Status` combobox?" |
| Diagnose a missing control | "Is this element in the accessibility tree? If not, why?" |

## Deep notes

### Why the tree beats a screenshot for most work

A screenshot is pixels: the model has to *guess* where the button is, and the guess breaks when
the layout shifts. The tree is text: `button "Add application"` is stable across themes, window
sizes, and reflows. It's also far cheaper in context — a few lines instead of an image — which is
the same argument as [`context-bloat.md`](context-bloat.md).

### The tree is derived, not authored

You don't write the accessibility tree; the browser computes it from your HTML and ARIA. That has
two consequences:

- **Good HTML gives a good tree for free.** `<button>`, `<input>`, `<label>`, `<h1>` all produce
  correct roles and names automatically.
- **Bad HTML gives a bad tree.** A page built from `<div>`s with click handlers has no roles, no
  names, and no states — the tree is nearly empty, and the agent is back to guessing.

### What the tree misses

The tree describes meaning, not geometry. It won't reliably tell the agent that:

- two buttons **overlap**,
- text is **clipped**,
- a mobile layout **overflows** the screen,
- a chart drawn on a **canvas** looks wrong.

Those are visual facts. A canvas chart in particular has no semantic nodes at all — the tree sees
one opaque element. This is exactly where a vision model earns its keep, and exactly why the
chapter says vision catches more but still lacks taste.

### Semantic HTML is an agent affordance

The chapter's closing point is the practical one: **if you write clean semantic HTML — and instruct
your agent to do so — agents have a much better time working on your project.** Accessibility
isn't just for screen readers; it's the interface your agent reads. A `<div>` soup front end is a
blind spot for every text-based tool.

## Pitfalls

1. **Using `<div>`s for everything.** No role, no name, no state — the tree can't describe it.
2. **Relying on the tree for visual bugs.** Overlap, clipping, and overflow are invisible to it.
3. **Forgetting canvas.** A chart on a canvas is one opaque node; the tree says nothing about it.
4. **Assuming a name exists.** An icon-only button with no `aria-label` has no accessible name.
5. **Ignoring state.** A disabled button still appears in the tree — check `enabled`/`disabled`.
6. **Treating the tree as a screenshot substitute everywhere.** It's the default for functional
   work, not a replacement for visual review.
7. **Not telling the agent to write semantic HTML.** If you don't ask, you get divs.

## Retention plan

- **Today:** name the four fields of an accessibility node and the four things the tree misses.
- **Day 3:** from memory, write a snapshot for a simple form (heading, textbox, combobox, button).
- **Day 7:** snapshot this repo's playground page and check whether its controls have proper roles
  and names. If they don't, that's a real improvement to make.
- **3-2-1 before you close:** three things the tree gives you, two things it misses, one sentence
  on why semantic HTML helps agents.

## Active recall

<details><summary>1. What four fields describe an accessibility node?</summary>
Name, role, state, and description.</details>

<details><summary>2. Where does the accessibility tree come from?</summary>
The browser builds it straight from the DOM, including ARIA semantics that assistive technology
and browser tools understand.</details>

<details><summary>3. Why is the tree better than a screenshot for most tasks?</summary>
It's concise plain text, so the agent targets controls by meaning instead of estimating
coordinates — faster, more reliable, and usable by a text-only model.</details>

<details><summary>4. Name four things the accessibility tree won't reliably tell you.</summary>
Overlapping buttons, clipped text, a mobile layout overflowing the screen, and a canvas chart
looking wrong.</details>

<details><summary>5. Why does bad HTML produce a bad accessibility tree?</summary>
The tree is derived from the DOM. Divs with click handlers have no roles, names, or states, so the
tree is nearly empty and the agent has nothing to target.</details>

<details><summary>6. What's the practical takeaway about writing front-end code?</summary>
Write clean semantic HTML and instruct your agent to do the same — accessibility is the interface
the agent reads, so it makes agents much more effective on your project.</details>

<details><summary>7. A chart on a canvas renders wrong. Will the tree catch it?</summary>
No. The canvas is one opaque node with no semantic children; only a visual check (or a vision
model) can catch it.</details>

<details><summary>8. An icon-only button has no accessible name. What's the fix?</summary>
Give it an <code>aria-label</code> (or visible text), so the tree exposes a name the agent can
target.</details>

## 中文摘要

这一章讲 **无障碍树（accessibility tree）**。截图只能告诉模型页面长什么样，无障碍树则告诉它
每个控件的**意义**。浏览器直接从 DOM 建立这棵树，包含 ARIA 语义，辅助技术和浏览器工具都能
理解。每个节点有四个栏位：**名称（Name）**、**角色（Role）**、**状态（State）**、**描述
（Description）**。快照出来就是简洁的纯文字，例如 `button "Add application"`、`textbox
"Company"`、`combobox "Status" [value="Applied"]`。因此 agent 可以按意义定位控件，而不必
估算屏幕座标——更快、更可靠，纯文字模型也能用。

但无障碍树**不描述每个像素**：它无法可靠地告诉你两个按钮重叠、文字被裁切、手机版面超出屏幕，
或画在 canvas 上的图表看起来不对。另外，**糟糕的 HTML 会产生糟糕的无障碍树**：如果前端全用
`div` 而不是语义化的 HTML5，树会漏掉大量重要资讯。结论是：写干净的语义化 HTML，并且要求
agent 也这么做，agent 在你的专案上会顺利得多。

**Mnemonic:** Name, role, state, description — read the meaning, not the pixels.

**口诀：** 名称、角色、状态、描述——读意义，不读像素。
