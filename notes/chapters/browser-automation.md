# Browser Automation — study guide

[← Study guides](README.md) · [Lesson log](../README.md)

> A browser is a GUI, but it's a GUI built on structured text. That's why a text-only agent can
> drive it: it reads the DOM, not the pixels.

Based on the Chapter 10 curriculum supplied on 2026-12-19. Companion to
[`feedback-loops.md`](feedback-loops.md) (the general loop this specializes) and
[`context-bloat.md`](context-bloat.md) (the other Chapter 10 topic).

## The mental model: the browser is a document, not a picture

A native desktop app exposes almost nothing to a text agent — you'd need vision to find a button.
A web app is different: everything on screen is derived from structured text the browser already
holds. So a text-first agent can inspect, by name and by value:

| What it can read | Why it matters |
| --- | --- |
| Document structure (DOM) | Find elements by role, label, or text — not by pixel coordinates |
| Accessibility tree | The same tree screen readers use; the most stable way to address controls |
| Console messages | JS errors and warnings the user never sees |
| Network requests | Status codes, payloads, cache headers, failed calls |
| Layout measurements | Element sizes and positions, when geometry actually matters |

That means the agent can fill the **Company** field by its label, click **Add application**, and
then assert that a new row appeared — without an image model guessing where the button's pixels
are. The structure *is* the interface.

## The browser feedback loop

This is the chapter's core recipe, and it's just the feedback loop from Chapter 8 with a browser
as the observer:

1. **Start the application** (here: `uv run playground/server.py`).
2. **Open the page** in a browser — usually headless.
3. **Reproduce the bug** with the same clicks a user would make.
4. **Inspect** the DOM, the developer console, and network activity.
5. **Fix the code**, then **run the flow again**.

The value is that steps 3–4 give the agent *evidence* instead of a guess. A one-shot fix is a
hypothesis; a reproduced-then-reverified flow is a test. That's why results are much better than
"model writes a patch, human checks it later."

## Cheat sheet

| Goal | What to ask for |
| --- | --- |
| Reproduce | "Open the page, do these clicks, show the output before and after the edit." |
| Inspect structure | "Show the DOM/accessibility tree for the form; list the controls by role and label." |
| Inspect console | "Show all console messages from the run, including errors." |
| Inspect network | "Show each request: method, URL, status, and `Cache-Control`/`ETag` headers." |
| Verify a fix | "Re-run the exact flow and show the new output plus the diff you made." |
| Prove it's not a workaround | "Which layer did you change — client, server, or both? Show the diff." |

## Deep notes

### Text-first beats pixel-guessing for most bugs

Addressing a control by its accessible name is stable across layout changes, themes, and window
sizes. Pixel coordinates are not. So for functional bugs — wrong output, broken submit, missing
row — the text path is both cheaper and more reliable. Vision is the fallback, not the default.

### The three inspection surfaces catch different bugs

- **DOM** catches "the element isn't there / has the wrong value."
- **Console** catches "the JS threw and the handler never ran."
- **Network** catches "the request was cached / returned 500 / never left the browser."

A stale-output bug like the playground's is usually a *network* finding (cached `POST /run`), not a
DOM one. If the agent only looks at the screen, it can "fix" the symptom while the cause remains.

### Headless is the default, not a limitation

Headless browsers run the same engine; they just don't paint to a window. Everything in the table
above is available headless. You only need a visible browser when a human must watch or take over
(login, 2FA, captcha).

### Vision models catch more, but still not everything

A vision-enabled model that can actually use the computer will catch visual bugs a text model
misses — overlapping elements, unreadable contrast, a modal covering the button. But it won't catch
everything, and it **lacks taste**: it can't tell you the layout is technically correct but ugly,
or that the flow is confusing. Judgment stays with you.

### The loop is not a substitute for manual checking

The chapter is explicit: this works incredibly well for exploration and debugging, and you still
need to check manually. The agent can demonstrate the symptom is gone; you verify *why* it's gone
and that nothing else regressed.

## Pitfalls

1. **Accepting "it's fixed" without a reproduction.** Demand the before/after in the same flow.
2. **Only looking at the screen.** Console and network are where the cause usually lives.
3. **Letting the agent change the wrong layer.** "Fixed in sloperator's code" may actually be a
   client-side cache-bust — read the diff.
4. **Skipping the regression check.** A browser fix should come with a test or a documented manual
   flow; otherwise it's a one-off.
5. **Trusting a single browser.** If it only works in the agent's browser, suspect local cache.
6. **Assuming vision replaces judgment.** It catches more visual bugs, not taste or intent.
7. **Forgetting the app must be running.** The loop starts with "start the application" — a
   headless run against a dead server proves nothing.

## Retention plan

- **Today:** explain why a text agent can drive a browser, and name the five inspection surfaces.
- **Day 3:** from memory, write the five steps of the browser feedback loop and one bug each
  surface would catch.
- **Day 7:** run the loop on this repo's playground — reproduce a stale-output bug, inspect the
  network headers, fix, re-run. A guide you haven't used is a rumour.
- **3-2-1 before you close:** three things to ask the agent, two things to check yourself, one
  sentence on why vision doesn't replace taste.

## Active recall

<details><summary>1. Why can a text-only agent drive a browser at all?</summary>
Web apps are built on structured text. The DOM, accessibility tree, console, and network are all
readable as text, so the agent addresses controls by role/label instead of guessing pixels.</details>

<details><summary>2. Name the five things a text-based browser tool can inspect.</summary>
Document structure, the accessibility tree, console messages, network requests, and page layout
measurements.</details>

<details><summary>3. What are the five steps of the browser feedback loop?</summary>
Start the app → open the page (usually headless) → reproduce the bug with real clicks → inspect
DOM/console/network → fix and re-run the flow.</details>

<details><summary>4. Why is the loop better than a one-shot fix?</summary>
It gives the agent evidence from a reproduction instead of a hypothesis, and the re-run proves the
symptom is gone rather than assuming it.</details>

<details><summary>5. A stale-output bug appears after clicking Run twice. Which surface finds the cause?</summary>
Usually the network panel — a cached <code>POST /run</code> response or cacheable headers. The DOM
only shows the symptom.</details>

<details><summary>6. What does a vision-enabled model catch that a text model misses, and what does it still lack?</summary>
It catches visual bugs (overlap, contrast, occlusion) but still lacks taste — it can't judge whether
the result is good or the flow is clear.</details>

<details><summary>7. Does headless mode limit what the agent can inspect?</summary>
No. Headless runs the same engine; DOM, console, network, and layout are all available. A visible
browser is only needed when a human must watch or take over.</details>

<details><summary>8. What must you still do after the agent says the browser flow passes?</summary>
Check it manually: read the diff, confirm which layer changed, run the test suite, and verify the
fix isn't a workaround.</details>

## 中文摘要

这一章讲 **浏览器自动化**。浏览器虽然是图形界面，但网页是用结构化文字搭起来的，所以纯文字
的 agent 也能操作它：它可以读取 DOM、无障碍树（accessibility tree）、console 讯息、网络请求
和版面尺寸。因此 agent 可以按标签填「Company」栏位、点「Add application」按钮，再检查新的一列
是否出现，完全不需要用图像模型去猜按钮的像素位置。

**浏览器回馈循环**：启动应用 → 用（通常无头的）浏览器打开页面 → 用和用户一样的点击重现 bug →
检查 DOM、console 与网络活动 → 修好代码后再跑一次同样的流程。这比「模型一次写完、人工事后
检查」好得多，因为 agent 拿到的是重现出来的证据，而不是猜测。但课程也强调：**你仍然必须自己
手动检查**。能操作电脑的视觉模型会抓到更多视觉 bug，但抓不全，而且**没有品味**——它无法判断
结果好不好看、流程顺不顺畅。

**Mnemonic:** Read the tree, not the pixels; reproduce, inspect, fix, re-run — then check it yourself.

**口诀：** 读结构不读像素；重现、检查、修复、重跑，最后自己再看一遍。
