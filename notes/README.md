# Course Notes

Notes and key takeaways from Boot.dev's **Learn AI Coding** course.

## Start here

- **Review a topic:** open the [study guide index](chapters/README.md).
- **Find a completed lesson:** use the chapter links below.
- **Latest lesson:** [12.1 — Plugins](#chapter-12).

## Lesson log

Sorted by chapter and lesson number, **newest first**. Each entry includes the
assignment, repository changes, English takeaways, and a short 中文摘要.
Only recorded lessons are listed; gaps in numbering are intentional.

**Quick review:** look at each lesson's diagram, read its bilingual **Remember**
sentence, then try explaining the idea without looking. Diagrams render on GitHub;
no image downloads or plugins are required.

- [Chapter 12 — Plugins](#chapter-12) · 12.1
- [Chapter 11](#chapter-11) · 11.6–11.4
- [Chapter 10 — MCP](#chapter-10) · 10.5–10.2
- [Chapter 8 — Feedback Loops](#chapter-8) · 8.4–8.1
- [Chapter 7](#chapter-7) · 7.2–7.1
- [Chapter 6](#chapter-6) · 6.12–6.2
- [Chapter 5 — Agents](#chapter-5) · 5.6–5.2
- [Chapter 4](#chapter-4) · 4.8–4.1
- [Chapter 3](#chapter-3) · 3.6–3.5

Workflow: after every passing lesson run, a new section is added here and pushed.
See `AGENTS.md` for the rule, or run `/lesson-notes` to do it on demand.

---

<a id="chapter-12"></a>

## 12.1 — Plugins · 2026-12-24

**What the lesson asked:** Understand what OpenCode plugins are, how they differ
from tools that the model chooses to call, and how a plugin is defined and
hooked into tool execution.

**What changed:** No repository file changes for this lesson. The lesson
introduced plugins as harness-level code that runs automatically at startup or
on lifecycle events, with the `Plugin.define` API and an audit-log example
attached to the `execute.after` tool hook.

**Key takeaways**

- Plugins extend OpenCode itself, like editor extensions for VS Code or Neovim.
  The model does not decide to call them; they run automatically at startup or
  in response to specific events.
- Plugins can hook into tool execution, modify model context before a model
  call, add a new authentication flow, and register new agents, commands,
  skills, or tools.
- Example uses: save all TODOs the agent generates to a GitHub issue tracker,
  keep a local audit log of tool calls, or force an initialize script to run
  before each new session.
- For personal workflow tweaks, configuring OpenCode's default experience is
  usually enough. Plugins shine when sharing a specific experience across a
  team or publicly.
- Each plugin has a unique `id` and typically a `setup` function, exported as
  `Plugin.define({ id, setup })` from `@opencode/plugin`.
- `ctx.tool.hook("execute.after", handler)` runs after a tool call succeeds or
  fails. The example opens `audit.jsonl` under `ctx.location.directory` and
  appends `timestamp`, `sessionID`, `tool`, and `status` for each call.
- Hook callbacks should handle their own errors (for example, `try/catch`
  around the file append) so a failed audit write does not break the tool
  execution path.

```mermaid
flowchart LR
    A["OpenCode harness"] --> B["Plugin.define({ id, setup })"]
    B --> C["Loads automatically (no model decision)"]
    C --> D["Hook: execute.after"]
    C --> E["Hooks: transforms, context, auth"]
    C --> F["Register agents, commands, skills, tools"]
    D --> G["Audit log / issue tracker / init script"]
```

**Remember:** Plugins are harness-executed extensions that run on lifecycle
events, not tools the model chooses to call. /
外掛是代理框架自動執行的擴充功能，會依生命週期事件觸發，而不是模型自行決定要呼叫的工具。

**中文摘要**

本章介紹 OpenCode 的 Plugins：它們是代理框架（harness）會自動執行的程式，就像 VS Code
或 Neovim 的擴充功能，模型不會自行決定呼叫，而是在啟動時或特定事件發生時執行。外掛可以
攔截工具執行、在模型呼叫前修改上下文、新增驗證流程，或註冊新的 agents、commands、skills
與 tools；常見用途包括將 agent 產生的 TODO 寫入 GitHub issue tracker、記錄本機工具呼叫
審計日誌，或在每個新 session 開始前執行初始化腳本。個人使用時通常只需調整 OpenCode 的
預設設定，但若要在團隊或公開分享特定體驗，外掛就很適合。每個外掛有唯一的 `id` 與
`setup` 函式，以 `Plugin.define({ id, setup })` 從 `@opencode/plugin` 匯出；範例透過
`ctx.tool.hook("execute.after", ...)` 在工具成功或失敗後，將 timestamp、sessionID、tool
與 status 寫入專案目錄下的 `audit.jsonl`，並以 try/catch 保護寫檔錯誤。

---

<a id="chapter-11"></a>

## 11.6 — Chrome DevTools MCP · 2026-12-24 · +216 XP

**What the lesson asked:** Fix the playground's missing output when a program
fails. Running `hallucinate(“before the crash”)✨` followed by
`hallucinate(1 / 0)✨` should show `before the crash` and the division-by-zero
runtime error, but the pane showed neither. Disable the Playwright MCP server,
configure Chrome DevTools MCP, start the playground on port 8080 if needed, run
the program through the browser, compare the `/run` network response with the
blank output pane before editing, then fix the page and repeat the flow to verify
the rendered result.

**What changed:** `opencode.jsonc` — set `"disabled": true` on
`mcp.servers.playwright` and added a local `chrome-devtools` server with command
`["bunx", "--bun", "chrome-devtools-mcp@latest", "--isolated"]`.
`playground/index.html` — removed the early-return block that cleared the output
whenever `result.stderr` was truthy. Stdout is now rendered first and stderr is
appended into the red `.err` span, so failed programs show earlier output and
the error. Before editing, Chrome DevTools MCP showed an empty output snapshot
and `evaluate_script` returned `outputText: ""`, while the network request
`POST /run` returned `200` with
`{"stdout": "before the crash\n", "stderr": "SlopLang runtime error at line 2: division by zero\n", "exit_code": 1}`.
After the fix, the snapshot and `evaluate_script` showed both lines, the error
span rendered in red (`rgb(255, 138, 128)`), and `logs/runs.log` recorded
matching entries. The run awarded 180 lesson XP and 36 streak XP.

**Key takeaways**

- Chrome DevTools MCP can navigate, click, fill forms, inspect semantic page
  snapshots, and take screenshots. That overlaps with Playwright MCP, but Chrome
  DevTools goes deeper into Chrome itself.
- It also inspects console messages and source-mapped errors, network requests
  and responses, Lighthouse audits, performance traces, and JavaScript memory
  usage (enabled with the `--memory-debugging` flag).
- The OpenCode config adds a local `chrome-devtools` server with
  `["bunx", "--bun", "chrome-devtools-mcp@latest", "--isolated"]`; Bun and
  Google Chrome must be installed. Disable Playwright MCP first when swapping
  to it so the agent isn't carrying two overlapping tool sets.
- Which to use: Playwright MCP for user flows and cross-browser automation;
  Chrome DevTools MCP to dig into browser internals such as network requests,
  console messages, and performance traces.
- Chrome DevTools also offers optional coordinate-based tools behind the
  `--experimental-vision` flag, but prefer semantic targets when the browser
  provides them.
- In this bug, the server was correct: `POST /run` returned `stdout`, `stderr`,
  and `exit_code: 1`. The frontend threw both away because an early `if
  (result.stderr) { output.textContent = ""; return; }` exited before rendering.
  Comparing the network response and the rendered snapshot before editing
  isolated the frontend bug.
- Never drop `stdout` when `stderr` is present. Render stdout, then append the
  error in its own styled span so both earlier output and the runtime error stay
  visible, while error-only and no-output cases still display correctly.

```mermaid
flowchart LR
    A[Playwright MCP] --> B[User flows + cross-browser automation]
    C[Chrome DevTools MCP] --> D[Console + source-mapped errors]
    C --> E[Network requests + responses]
    C --> F[Lighthouse + performance traces]
    C --> G["JS memory (--memory-debugging)"]
    C --> H[Snapshots, clicks, forms, screenshots]
    E --> I["POST /run 200: stdout + stderr + exit_code 1"]
    I --> J["Blank pane: remove early return; render stdout + red stderr"]
```

**Remember:** Use Playwright MCP for user flows and Chrome DevTools MCP for
browser internals; compare network with the rendered pane, and never discard
stdout just because stderr exists. /
用 Playwright MCP 處理使用者流程、用 Chrome DevTools MCP 深入瀏覽器內部；比對網路回應
與畫面，且不要因為有 stderr 就丟掉 stdout。

**中文摘要**

本課介紹 Chrome DevTools MCP 與 Playwright MCP 的差異：兩者都能導覽、點擊、填表單、
檢視語意頁面快照與截圖，但 Chrome DevTools MCP 能更深入 Chrome 本身，額外檢查 console
訊息與 source-mapped 錯誤、網路請求和回應、Lighthouse 稽核、效能追蹤，以及加上
`--memory-debugging` 旗標後的 JavaScript 記憶體用量。設定是在 `opencode.jsonc` 新增
`chrome-devtools` 本機伺服器，指令為
`["bunx", "--bun", "chrome-devtools-mcp@latest", "--isolated"]`，需要安裝 Bun 與
Google Chrome。選擇上，Playwright MCP 適合使用者流程與跨瀏覽器自動化，Chrome DevTools
MCP 適合深入網路、console 與效能等瀏覽器內部細節；它也有 `--experimental-vision` 的
座標式工具，但瀏覽器提供語意目標時應優先使用語意目標。實作上，本課先停用 Playwright
MCP，並用 Chrome DevTools MCP 執行 `hallucinate(“before the crash”)✨` 與
`hallucinate(1 / 0)✨`：畫面輸出面板是空的，但 `POST /run` 回應其實有
`{"stdout": "before the crash\n", "stderr": "SlopLang runtime error at line 2: division by zero\n", "exit_code": 1}`，
問題出在 `playground/index.html` 遇到 `result.stderr` 就清空輸出並提前 return。移除該段
後重新執行同一流程，快照與輸出都同時包含 stdout 與紅色錯誤訊息，`logs/runs.log` 也新增
相等紀錄。本次獲得 216 XP。

---

## 11.5 — Playwright MCP · 2026-12-24 · +216 XP

**What the lesson asked:** Configure the Playwright MCP server with Bun and
`--browser chrome`, add `.playwright-mcp/` to `.gitignore`, start the playground
if needed, use Playwright MCP to open the playground, enter
`hallucinate(“browser slop”, 42)✨`, click Run, confirm the page displays
`browser slop 42`, and verify the new `logs/runs.log` entry.

**What changed:** `opencode.jsonc` — added a local `playwright` server under
`mcp.servers` with command
`["bunx", "--bun", "@playwright/mcp@0.0.80", "--isolated", "--browser", "chrome"]`.
The first submission failed because the check required `--bun` and `--isolated`
in addition to `bunx`, the `@playwright/mcp` package, and the `--browser chrome`
pair; adding them passed. The package is pinned to `@playwright/mcp@0.0.80` as
shown in the lesson. `.gitignore` — added `.playwright-mcp/` so local Playwright
MCP snapshots, screenshots, and console logs stay untracked. The playground was
already listening on port 8080. Playwright MCP navigated to `http://localhost:8080`,
typed the program into `#source`, clicked `#run`, and confirmed the snapshot
output was `browser slop 42` (evaluate returned `browser slop 42\n`). The new
final line of `logs/runs.log` was
`{"stdout": "browser slop 42\n", "stderr": "", "exit_code": 0}`. The run awarded
180 lesson XP and 36 streak XP.

**Key takeaways**

- Playwright MCP gives an agent control of a real browser through the Model
  Context Protocol: navigate pages, inspect accessibility snapshots, fill forms,
  click controls, and capture screenshots.
- OpenCode local MCP servers live under `mcp.servers.<name>` with `type: "local"`
  and a `command` array. The Playwright entry uses `bunx --bun` to run the pinned
  `@playwright/mcp@0.0.80` package on Bun, `--isolated` to start with a temporary
  in-memory profile, and `--browser chrome` to select installed Google Chrome.
- `--isolated` makes tests repeatable and private: cookies and local storage
  disappear when the session closes instead of persisting between runs or on
  disk.
- With `--browser chrome`, Chrome's sandbox is on by default.
- Playwright MCP uses accessibility snapshots by default, so even a text-only
  model can locate a button by role and name, click it, and inspect the updated
  page. Coordinate-based vision tools are optional and require an
  image-capable model plus `--caps=vision`.
- Add `.playwright-mcp/` to `.gitignore`; the server writes local snapshots,
  screenshots, and console logs there. Verify both the page output
  (`browser slop 42`) and the server-side record in `logs/runs.log`.

```mermaid
flowchart LR
    A[opencode.jsonc] --> B["mcp.servers.playwright"]
    B --> C["bunx --bun @playwright/mcp@0.0.80"]
    C --> D["--isolated --browser chrome"]
    D --> E["Chrome: temporary profile + sandbox"]
    E --> F[Accessibility snapshots]
    F --> G["Type hallucinate(...)✨ and click Run"]
    G --> H["Page output: browser slop 42"]
    H --> I["logs/runs.log entry confirmed"]
```

**Remember:** Use Playwright MCP with a temporary isolated profile in sandboxed
Chrome, operate controls via accessibility snapshots, and verify both the page
output and the run log. /
用 Playwright MCP 搭配沙箱 Chrome 中的暫時隔離設定檔，透過無障礙快照操作控制項，
並同時確認頁面輸出與執行紀錄。

**中文摘要**

本課介紹 Playwright MCP：透過 Model Context Protocol 讓代理控制真實瀏覽器，可導覽頁面、
檢視無障礙快照、填寫表單、點擊控制項與擷取截圖。設定是在 `opencode.jsonc` 的
`mcp.servers` 新增本機 `playwright` 伺服器，指令為
`["bunx", "--bun", "@playwright/mcp@0.0.80", "--isolated", "--browser", "chrome"]`。
第一次提交失敗，因為檢查要求指令包含 `--bun` 與 `--isolated`；補上後通過。
`--isolated` 會以暫時的記憶體設定檔啟動瀏覽器，工作階段結束後 cookie 與 local storage
就會消失，適合可重複的本機測試；`--browser chrome` 選用本機安裝的 Google Chrome，
且預設開啟 Chrome 沙箱。Playwright MCP 預設使用無障礙快照，因此純文字模型也能依角色與
名稱找到按鈕、點擊並檢視更新後的頁面；座標式視覺工具是選用的，需要支援圖片的模型並加上
`--caps=vision`。另將 `.playwright-mcp/` 加入 `.gitignore`，避免本機快照、截圖與 console
紀錄進入版本控制。playground 已在 8080 埠執行；透過 Playwright MCP 開啟、輸入
`hallucinate(“browser slop”, 42)✨` 並按下 Run，頁面顯示 `browser slop 42`，而
`logs/runs.log` 新增 `{"stdout": "browser slop 42\n", "stderr": "", "exit_code": 0}`，
兩邊都確認成功。本次獲得 216 XP。

---

## 11.4 — Vision Models · 2026-12-24 · +560 XP

**What the lesson asked:** Fix the playground's output pane at narrow screen
widths so the text stays readable without making the page wider than the browser
window, using Playwright with installed Google Chrome to reproduce the overflow
at 375px, capture a screenshot, fix `playground/index.html`, and compare narrow
and desktop widths after reloading.

**What changed:** `.opencode/package.json` and `.opencode/bun.lock` — added
`playwright@1.63.0` with `bun add playwright@1.63.0` from `.opencode`.
`playground/index.html` — replaced the `pre` rule's `min-width: 800px` with
`max-width: 100%`, letting the output pane shrink with the page while keeping
`white-space: pre-wrap` and `overflow-wrap: anywhere` for wrapping. Playwright
drove system Chrome at `http://localhost:8080` and captured before/after
screenshots in ignored `logs/screenshots/`. Before: at 375px the output pane was
800px wide (right edge 824px), and document `scrollWidth` was 824px versus
`clientWidth` 375px. After: `scrollWidth == clientWidth` at both 375px (output
327px wide, right edge 351px) and 1280px (output 1232px wide, right edge
1256px). The run awarded 300 lesson XP, 60 streak XP, and a 200 XP daily bonus.

**Key takeaways**

- A vision model accepts image input alongside text. Instead of reading a
  semantic description of a page, it can inspect a screenshot's pixels. OpenCode
  supports image attachments and passes image results from tools to models that
  can accept them, so check a model's capabilities before paying for tokens or a
  subscription.
- Pixels expose problems structured browser data can miss: awkward spacing,
  clipped or overlapping content, broken responsive layouts, charts/canvases,
  and pages that technically work but look broken.
- Pixels are bad selectors. Coordinate clicks are brittle and slow compared
  with structured browser data; let the accessibility tree find and operate
  normal controls, then have the vision model answer "does this page look
  right?"
- Use an up-to-date installed Google Chrome with its sandbox enabled for browser
  automation. Playwright's bundled Chromium can lag behind security updates:
  fine for testing trusted local apps, risky on unfamiliar sites. Keep Chrome
  updated and leave the sandbox on.
- A fixed `min-width` on a block overrides `width: 100%` and forces horizontal
  overflow; `max-width: 100%` is the constraint you want for a responsive pane.
  Wrapping also needs `white-space: pre-wrap` for line breaks and
  `overflow-wrap: anywhere` for unbroken tokens.
- Verify overflow numerically with `document.documentElement.scrollWidth`
  against `clientWidth`, not only by eyeballing a screenshot, and compare narrow
  and desktop viewports after the fix.

```mermaid
flowchart LR
    A[Page] --> B[Accessibility tree / DOM]
    B --> C[Find and click controls]
    A --> D[Screenshot pixels]
    D --> E[Vision model]
    E --> F{Looks right?}
    F -->|"no: overflow at 375px"| G["Fix pre: max-width 100%"]
    G --> H[Reload and compare 375px + 1280px]
```

**Remember:** Let structured browser data click the controls and a vision model
judge the rendered pixels, with Chrome updated and sandboxed. /
用結構化瀏覽器資料操作控制項，用視覺模型判斷畫面是否正確，並保持 Chrome 更新與沙箱開啟。

**中文摘要**

本課介紹視覺模型（vision models）：除了文字，也能接收圖片輸入，直接檢視截圖像素，
因此能發現結構化資料看不到的視覺問題，例如間距怪異、內容被裁切或重疊、響應式版面
破損、圖表與 canvas 顯示異常。不過像素不適合當作操作頁面的選擇器——用座標點擊既慢又
脆弱；正確分工是用 accessibility tree 等結構化資料尋找與操作控制項，再讓視覺模型判斷
「畫面看起來對不對」。另外，Playwright 內建 Chromium 可能落後安全更新，測試可信的
本地應用尚可，瀏覽陌生網站應使用已更新且開啟沙箱的 Google Chrome。實作上，我們在
`.opencode` 以 Bun 安裝 `playwright@1.63.0`，啟動 8080 埠 playground，用 Chrome 在
375px 視窗執行 `hallucinate(“the slop must flow”)✨`，重現 `pre { min-width: 800px; }`
造成的水平溢出（文件 scrollWidth 824px 對 clientWidth 375px），改為
`max-width: 100%` 後，375px 與 1280px 兩種寬度都 scrollWidth 等於 clientWidth，
輸出完整可讀。本次獲得 560 XP。

---

<a id="chapter-10"></a>

## 10.5 — Context Bloat · 2026-12-18 · +344 XP

**What the lesson asked:** Disable the Celesketch MCP server while keeping
Context7 enabled, so the agent's tool list stops carrying a server it isn't using.

**What changed:** `opencode.jsonc` — added a `celesketch` entry under
`mcp.servers` with `type: "remote"`, `url: "https://www.celesketch.com/mcp"`,
and `"disabled": true`. `context7` is untouched (no `disabled` key, so it stays
on). The first submission failed because `celesketch` was missing from the config
entirely; the check wants the server present *and* disabled, not absent. The run
awarded 120 lesson XP, 24 streak XP, and a 200 XP daily bonus.

**Key takeaways**

- Every enabled MCP server's tools are injected into the model's context on every
  turn. Unused servers are pure token overhead — that's context bloat.
- `"disabled": true` keeps the server's config (URL, headers, OAuth) in the file
  so you can flip it back on later, while removing its tools from the session.
- Absent ≠ disabled. A check that asserts a server is disabled expects the entry
  to exist with `disabled: true`; deleting the entry fails it.
- The same idea applies to the tool list itself: if a namespace isn't showing up
  in `search`, check whether its server is disabled or failed to connect.

```mermaid
flowchart LR
    A[opencode.jsonc] --> B[mcp.servers]
    B --> C["context7 (enabled)"]
    B --> D["celesketch (disabled: true)"]
    C --> E[tools in context]
    D --> F[no tools loaded]
```

**Remember:** Disable a server, don't delete it — the config stays, the tools go. /
停用伺服器而不是刪除它：設定留著，工具不載入。

**中文摘要**

本課處理 context bloat：每個啟用的 MCP 伺服器都會把工具清單塞進模型的上下文，
沒在用的伺服器只是浪費 token。做法是在 `opencode.jsonc` 的 `mcp.servers` 補上
`celesketch`（`type: "remote"`、`url: "https://www.celesketch.com/mcp"`），並加上
`"disabled": true`，而 `context7` 保持啟用。第一次提交失敗是因為設定檔裡根本沒有
`celesketch`——檢查要求的是「存在且停用」，不是「不存在」。本次獲得 344 XP。

---

## 10.4 — Code Mode · 2026-12-16 · +380 XP

**What the lesson asked:** Use Code Mode to drive the GitHub REST API through
Context7, find the issue filed by `theodore-s-beers` about variable names
containing digits, fix the behavior, and add regression tests.

**What changed:** `sloperator/lexer/scanner.py` — `is_identifier_char` now returns
`is_identifier_start(ch) or is_digit(ch)`, so identifiers match the spec's
`[A-Za-z_][A-Za-z0-9_]*`. `is_identifier_start` is untouched, so a leading digit
still tokenizes as a number and is rejected as a name. The parser and evaluator
needed no changes. Regression tests were added to `tests/test_lexer.py` (digits
after the first character; `2x` still splits into `NUMBER` + `IDENTIFIER`) and
`tests/test_evaluator.py` (the issue's `score2` program prints `42`; a
`clanker add2(a1, b2)` covers function and parameter names; `slop 2x = 1✨` still
raises the syntax error). The run awarded 120 lesson XP, 36 Boots Aura XP, 24
streak XP, and a 200 XP daily bonus.

**Key takeaways**

- The bug was a one-line mismatch between the spec and the lexer: the spec allowed
  digits in identifiers, but `is_identifier_char` only accepted start characters.
  When a spec and an implementation disagree, the spec is the contract.
- `score2` tokenized as `IDENTIFIER("score")` + `NUMBER("2")`, so the parser failed
  with `expected '=' after variable name ... found '2'`. The error pointed at the
  parser, but the cause was upstream in the lexer.
- Keeping `is_identifier_start` separate from `is_identifier_char` is what makes
  "digits allowed, but not first" a one-line change instead of a special case.
- Fetch issues with the REST API (`/repos/{owner}/{repo}/issues?state=all`) and
  filter by `user.login`; the issue body's acceptance criteria become the test
  list.
- Run the full suite plus format, lint, and type checks before calling a fix done.

```mermaid
flowchart LR
    A["score2"] --> B{is_identifier_start?}
    B -->|s| C[identifier loop]
    C --> D{is_identifier_char?}
    D -->|"letter, _, or digit"| C
    D -->|no| E["IDENTIFIER score2"]
    F["2x"] --> G{is_identifier_start?}
    G -->|no| H["NUMBER 2, then IDENTIFIER x"]
```

**Remember:** Digits belong after the first character, not before it. /
數字可以出現在識別字中，但不能放在開頭。

**中文摘要**

本課用 Code Mode 透過 Context7 查 GitHub REST API，找出 `theodore-s-beers` 回報的
變數命名問題：規格允許識別字含數字（`[A-Za-z_][A-Za-z0-9_]*`），但 lexer 的
`is_identifier_char` 只接受起始字元，導致 `score2` 被切成 `score` 與 `2` 而產生語法錯誤。
修正只需一行：讓 `is_identifier_char` 也接受數字，同時保留 `is_identifier_start`
不含數字，因此識別字仍不能以數字開頭。parser 與 evaluator 無需修改。另補上
lexer 與 evaluator 的迴歸測試，涵蓋變數、函式與參數名稱含數字的情況。全套測試、
格式、lint 與型別檢查皆通過，本次獲得 380 XP。

---

## 10.3 — OAuth · 2026-12-10 · +373 XP

**What the lesson asked:** Configure Notion as an MCP server with OAuth enabled,
then confirm it connects after you authorize it in the browser.

**What changed:** `opencode.jsonc` gained a `notion` entry under `mcp.servers` with
`type: "remote"` and `url: "https://mcp.notion.com/mcp"`. No `headers` and no
`oauth` block are stored: Notion supports Dynamic Client Registration, so OpenCode
detects the auth requirement, runs the flow, and keeps the tokens outside the
project config. The first step passed on the config alone; the second passed after
authorizing in the browser. The run awarded 180 lesson XP, 157 Boots Aura XP, and
36 streak XP.

**Key takeaways**

- OAuth is negotiated, not configured. A remote MCP server that supports Dynamic
  Client Registration needs only `type` and `url`; OpenCode discovers the
  authorization endpoints and stores the tokens itself, so no secret ever lands in
  `opencode.jsonc`.
- Servers without Dynamic Client Registration (GitHub MCP is the example) are the
  exception: they need an `oauth` block with `client_id` and `client_secret`, which
  you register yourself. Keep those out of the file with `{env:VAR}` references.
- Authorization is a one-time browser step per server. The token is cached, which
  is why later sessions connect without prompting.
- The same `mcp.servers` shape from 10.2 covers both cases: a public endpoint
  (Context7) and an OAuth-protected one (Notion) differ only in what the server
  asks for during the handshake.
- Debug with `opencode mcp list` (shows each server's auth status), `opencode mcp
  auth <name>` to start a flow, and `opencode mcp logout <name>` to clear stored
  credentials. An expired or revoked token shows up as a connection failure, not a
  config error, so re-authorize before editing the JSON.

```mermaid
flowchart LR
    A[opencode.jsonc] --> B["mcp.servers.notion"]
    B --> C[type: remote]
    B --> D[url: mcp.notion.com/mcp]
    C --> E{Server supports OAuth?}
    D --> E
    E -->|yes| F[Browser authorize]
    F --> G[Token cached by OpenCode]
    G --> H[Connected]
```

**Remember:** With OAuth, the config holds only the URL; the browser holds the
permission. / 使用 OAuth 時，設定檔只放網址，授權則由瀏覽器完成。

**中文摘要**

本課把 Notion 設為 MCP 伺服器並啟用 OAuth。`opencode.jsonc` 的 `mcp.servers`
下新增 `notion`，只設定 `type: "remote"` 與 `url`，不存放任何 client secret。
因為 Notion 支援 Dynamic Client Registration，OpenCode 會自動偵測授權需求、
完成流程並自行保存 token，所以只要在瀏覽器授權一次，之後就能直接連線。
若伺服器不支援動態註冊（例如 GitHub MCP），才需要在 `oauth` 區塊提供
`client_id` 與 `client_secret`，並可用 `{env:VAR}` 避免寫死在檔案裡。
可用 `opencode mcp list` 檢查狀態、`opencode mcp auth <name>` 重新授權、
`opencode mcp logout <name>` 清除憑證。兩項檢查皆通過，本次獲得 373 XP。

---

## 10.2 — Configure MCP · 2026-12-10 · +520 XP

**What the lesson asked:** Add a project-level remote MCP server named `context7`
at `https://mcp.context7.com/mcp`, using its public rate-limited connection with
no API-key header. Then use Context7 to look up how pytest runs the same test with
different inputs via `parametrize`, and confirm the linked source describes it.

**What changed:** `opencode.jsonc` gained an `mcp.servers.context7` entry with
`type: "remote"` and the URL, and no `headers`, so it uses the public connection.
The first submission failed because the entry was written as `mcp.context7` with
`enabled: true`; the correct V2 shape nests servers under `mcp.servers` and uses
`disabled` (default `false`) instead of `enabled`. After the fix both steps passed.
Context7 resolved `/pytest-dev/pytest` and returned pytest's own
`doc/en/how-to/parametrize.rst`, which shows one test function running three times
from three `(input, expected)` tuples. The run awarded 180 lesson XP, 104 Boots
Aura XP, 36 streak XP, and a 200 XP daily bonus.

**Key takeaways**

- V2 nests MCP servers under `mcp.servers`; server names do not sit directly under
  `mcp`. The field is `disabled`, not `enabled`.
- A remote server needs only `type` and `url`. Omit `headers` for a public,
  rate-limited endpoint; add them only when the service requires a key.
- Context7 answers cite the upstream source, so you can check the claim against
  the library's own docs rather than trusting a summary.
- `@pytest.mark.parametrize` runs one test function once per parameter tuple, and
  the values appear in the test ID, such as `test_eval[6*9-42]`.

```mermaid
flowchart LR
    A[opencode.jsonc] --> B["mcp.servers.context7"]
    B --> C[type: remote]
    B --> D[url: mcp.context7.com/mcp]
    C --> E[Connected]
    D --> E
    E --> F[resolve-library-id]
    F --> G[query-docs]
```

**Remember:** MCP servers live under `mcp.servers` and use `disabled`, not
`enabled`. / MCP 伺服器放在 `mcp.servers` 之下，並使用 `disabled` 而非 `enabled`。

**中文摘要**

本課在 `opencode.jsonc` 加入專案層級的遠端 MCP 伺服器 `context7`，
只設定 `type` 與 `url`，不帶 API key 標頭，使用公開的限流連線。
第一次提交失敗，因為寫成 `mcp.context7` 並使用 `enabled: true`；
V2 正確格式是放在 `mcp.servers` 之下，並以 `disabled`（預設 `false`）控制。
修正後兩項檢查通過。接著用 Context7 查詢 pytest 的 `parametrize`，
回傳 pytest 官方 `parametrize.rst`，說明同一個測試函式會依參數組執行多次。
本次獲得 520 XP。

---

## 9.8 — Dynamic Prompts · 2026-12-09 · +416 XP

**What the lesson asked:** Create `.opencode/commands/playground.md` that takes a
port via `$ARGUMENTS` (default 8080), injects the output of
`lsof -nP -iTCP -sTCP:LISTEN` into the prompt, and checks for an existing
Sloperator server before starting `uv run playground/server.py <port>` in the
background. Invoke it twice and confirm the second run reuses the server.

**What changed:** `.opencode/commands/playground.md` uses a `!`...`` block to
inject the live listener list, with the port kept outside that block so the
argument is never interpolated into a shell command. The first `/playground 8080`
found no Python listener and started the server (PID 66316, HTTP 200). The second
invocation's injected list showed that server on 8080, so it reused it instead of
starting a duplicate; exactly one listener remained. Both Boot.dev steps passed,
awarding 180 lesson XP plus 36 streak XP and a 200 XP daily bonus.

**Key takeaways**

- A `!`...`` block in a command runs a shell command and injects its output into
  the prompt, so the agent reasons over live state instead of guessing.
- Keep user arguments outside injection blocks. Interpolating `$ARGUMENTS` into a
  shell command is an injection risk; pass it in prose and in the final command.
- Injecting the listener list turns "is a server running?" from a guess into an
  observation, which is what makes reuse reliable.
- Give the command an explicit reuse rule and a "never kill without asking" rule,
  so a second invocation is idempotent.

```mermaid
flowchart LR
    A["/playground 8080"] --> B["Inject lsof output"]
    B --> C{Server on port?}
    C -- yes --> D[Reuse it]
    C -- no --> E[Start in background]
    D --> F[Report URL]
    E --> F
```

**Remember:** Inject live state with `!`...`` so the agent observes instead of
guessing, and keep `$ARGUMENTS` out of the shell block. / 用 `!`...`` 注入即時狀態讓 agent 觀察而非猜測，並把 `$ARGUMENTS` 放在 shell 區塊之外。

**中文摘要**

本課建立 `playground.md` 指令，以 `$ARGUMENTS` 接收連接埠（預設 8080），
並用 `!`...`` 區塊注入 `lsof` 的即時監聽清單，讓 agent 依實際狀態判斷是否已有伺服器。
連接埠刻意放在注入區塊之外，避免參數被拼進 shell 指令造成注入風險。
第一次執行啟動伺服器（PID 66316，HTTP 200），第二次從注入清單看到伺服器已在 8080，
因此直接沿用而未重複啟動。兩項課程檢查通過，獲得 416 XP。

---

## 9.7 — Custom Commands · 2026-12-07 · +416 XP

**What the lesson asked:** Create `.opencode/commands/commit.md`, a command that
reviews the diff, stages and commits the project changes using `$ARGUMENTS` as the
message, then runs `git pull --rebase origin main`. Invoke it with
`/commit Add reusable project workflows.` and inspect the commit and rebase output.

**What changed:** `.opencode/commands/commit.md` has frontmatter with a
`description` and five steps: review `git status` and `git diff`, stage files
explicitly, commit with `$ARGUMENTS`, rebase onto `origin/main`, and report the
hash, files, and rebase result. It also says to stop on conflicts rather than
resolving or force-pushing. Invoking it produced commit `55db9b9 Add reusable
project workflows.` with one file changed, and the rebase reported the branch was
already up to date. Both Boot.dev steps passed, awarding 180 lesson XP plus 36
streak XP and a 200 XP daily bonus.

**Key takeaways**

- A custom command is a Markdown file in `.opencode/commands/`; its filename
  becomes the slash command, and `$ARGUMENTS` receives the text after it.
- Frontmatter `description` tells the agent when the command applies, the same way
  a skill's description does.
- Stage files explicitly instead of `git add -A` when the repo has untracked local
  artifacts. `graphify-out/` is not gitignored here, so a blanket add would commit it.
- `git pull --rebase` syncs but does not push. A command that ends there leaves the
  commit local, so say so in the report.

```mermaid
flowchart LR
    A["/commit message"] --> B[Review diff]
    B --> C[Stage files]
    C --> D[Commit with message]
    D --> E[git pull --rebase]
    E --> F[Report hash and result]
```

**Remember:** A command is a saved prompt with `$ARGUMENTS`, and `git pull
--rebase` syncs without pushing. / 指令是帶 `$ARGUMENTS` 的存檔提示，而 `git pull --rebase` 只同步、不會推送。

**中文摘要**

自訂指令是 `.opencode/commands/` 下的 Markdown 檔，檔名即為斜線指令名稱，
`$ARGUMENTS` 接收指令後的文字。本課建立 `commit.md`：先檢視 diff、明確指定要提交的檔案、
以 `$ARGUMENTS` 作為訊息提交，最後執行 `git pull --rebase origin main`。
實際執行產生提交 `55db9b9`，rebase 顯示分支已是最新。兩項課程檢查通過，獲得 416 XP。
`git pull --rebase` 不會推送，因此提交仍留在本機。

---

## 9.5 — Composable Skills · 2026-12-05 · +344 XP

**What the lesson asked:** Create a `create-and-validate` skill that loads
`create-test-program` and then `validate`, referencing those skills instead of
copying their instructions. Invoke it to add `examples/short-circuit.slop`
printing `❌ && 1 / 0 == 0` and `✅ || 1 / 0 == 0`.

**What changed:** `.agents/skills/create-and-validate/SKILL.md` is three steps:
follow `create-test-program`, follow `validate`, report results. Its rules say to
stop if either skill is missing and never to skip validation.
`examples/short-circuit.slop` prints `❌` then `✅`, proving the right operand
never evaluates. `tests/test_example_outputs.py` gained
`test_short_circuit_output` asserting `"❌\n✅\n"`.

The first two submissions failed step 3 on a stale untracked
`tests/test_comparisons.py`, which asserted `1 < 2 == ✅` prints `✅`. Under the
current precedence that parses as `1 < (2 == ✅)` and is a runtime error. The test
was rewritten to assert that error, plus a second test showing
`(1 < 2) == ✅` prints `✅`. All 167 tests, formatting, lint, and type checks then
passed, and the resubmission awarded 120 lesson XP plus 24 streak XP and a 200 XP
daily bonus.

**Key takeaways**

- A composed skill should name the skills it depends on and let them own their
  instructions. Duplicating steps means fixing the same bug in several places.
- Delegation needs a failure rule: if a dependency is missing, stop and say so
  rather than improvising its steps.
- Composition does not remove the need to validate. The wrapper's last step is
  still the full check suite.
- A stale test can block an unrelated lesson. Fix the test's premise, not the
  code, when the code matches the spec.

```mermaid
flowchart LR
    A[create-and-validate] --> B[create-test-program]
    B --> C[examples + exact-output test]
    A --> D[validate]
    D --> E[tests, format, lint, types]
```

**Remember:** Compose skills by referencing them, not by copying them, and keep
the final validation step. / 組合 skill 時要「引用」而非「複製」，並保留最後的驗證步驟。

**中文摘要**

本課建立 `create-and-validate` skill，只寫三個步驟：先依 `create-test-program`
建立範例與精確輸出測試，再依 `validate` 執行全部檢查，最後回報結果。
`examples/short-circuit.slop` 輸出 `❌`、`✅`，證明右運算元不會被求值。
前兩次提交因一個過時的 `tests/test_comparisons.py` 而失敗，該測試假設
`1 < 2 == ✅` 會輸出 `✅`，但依現行優先順序會解析成 `1 < (2 == ✅)` 並產生執行錯誤。
改寫測試後 167 個測試與格式、lint、型別檢查全數通過，獲得 344 XP。

---

## 9.4 — Skill Permissions · 2026-12-04 · +344 XP

**What the lesson asked:** Make OpenCode require approval before loading the
`create-test-program` skill, then confirm the approval request appears when a new
session tries to use it.

**What changed:** `opencode.jsonc` gained a skill permission rule:

```jsonc
{ "action": "skill", "resource": "create-test-program", "effect": "ask" }
```

A background session then invoked the skill to review `examples/equality.slop`
and `test_equality_output`; the review found both compliant and the program's
output matched the asserted string exactly. The Boot.dev check passed, awarding
120 lesson XP plus 24 streak XP and a 200 XP daily bonus.

**Key takeaways**

- Skill permissions use the same `action`/`resource`/`effect` shape as tool
  permissions. The action is `skill` and the resource is the skill ID.
- `allow` loads immediately, `ask` prompts first, and `deny` hides the skill from
  the agent entirely, so it cannot even see that it exists.
- Rules are ordered and the last match wins, so a broad rule plus narrow
  exceptions is the usual pattern: allow `*`, then deny or ask for specific IDs.
- Per-agent rules go under `agents.<id>.permissions` and are appended after the
  global rules rather than replacing them.

```mermaid
flowchart LR
    A[Agent wants a skill] --> B{Skill rule}
    B -- allow --> C[Load immediately]
    B -- ask --> D[Prompt the user]
    B -- deny --> E[Hidden and inaccessible]
```

**Remember:** `deny` hides a skill completely while `ask` only gates loading it,
and the last matching rule wins. / `deny` 會讓 skill 完全隱藏，`ask` 只是載入前詢問，且最後符合的規則生效。

**中文摘要**

Skill 權限與工具權限使用相同的 `action`/`resource`/`effect` 結構，action 為 `skill`，
resource 是 skill ID。`allow` 直接載入、`ask` 先詢問、`deny` 則讓 agent 完全看不到該 skill。
規則依序比對，最後符合者生效，因此常見做法是先允許 `*`，再針對特定 ID 設 deny 或 ask。
本課在 `opencode.jsonc` 為 `create-test-program` 加上 `ask` 規則，課程檢查通過，獲得 344 XP。

---

## 9.2 — Writing Skills · 2026-12-03 · +344 XP

**What the lesson asked:** Create a `create-test-program` skill that, given a
language feature, reads `docs/spec.md`, writes an example in `examples/`, and adds
an exact-output test in `tests/test_example_outputs.py`. Then invoke it to build
`examples/equality.slop` comparing `1 == 1`, `1 == “1”`, and `✅ == 1`.

**What changed:** `.agents/skills/create-test-program/SKILL.md` defines the
workflow: read the spec, write a short example, run it to capture real output,
add an exact-stdout test, and run that test. `examples/equality.slop` prints
`✅`, `❌`, `❌`, matching the spec's rule that different types are never equal.
`tests/test_example_outputs.py` asserts that exact stdout. The skill's first
template passed a path to `run_source()`, which takes source text; the test failed
with `TypeError: object of type 'PosixPath' has no len()`, so the template now
reads the file first. All three Boot.dev steps passed, awarding 120 lesson XP
plus 24 streak XP and a 200 XP daily bonus.

**Key takeaways**

- A skill needs discovery metadata: a `name` and a `description` that says when
  to use it. The agent matches on the description, so vague wording means the
  skill never loads.
- Write the workflow as ordered steps with a concrete template. The template is
  the part that gets copied, so a wrong call signature there produces broken code
  every time the skill runs.
- Encode the non-obvious rules explicitly: assert exact output, never guess the
  expected value, and stop when the spec doesn't define the feature.
- Test the skill by invoking it. Reading it is not enough; running it surfaced
  the `run_source()` bug immediately.

```mermaid
flowchart LR
    A[Feature request] --> B[Read docs/spec.md]
    B --> C[Write examples/feature.slop]
    C --> D[Run it, capture real output]
    D --> E[Add exact-output test]
    E --> F[Run the test]
```

**Remember:** A skill is a prompt with a workflow and a template, so test it by
running it, not by reading it. / Skill 是可重複使用的提示加流程與範本，要用「實際執行」來驗證，而不是只讀一遍。

**中文摘要**

本課建立 `create-test-program` skill：給定語言特性，先讀 `docs/spec.md`，
在 `examples/` 寫範例，再於 `tests/test_example_outputs.py` 加入精確輸出的測試。
用它產生 `examples/equality.slop`，輸出 `✅`、`❌`、`❌`，符合規格中「不同型別不相等」。
範本原本把路徑傳給只接受原始碼字串的 `run_source()`，測試因此失敗，修正為先讀檔再傳入。
三項課程檢查全數通過，獲得 344 XP。

---

## 9.1 — Skills · 2026-12-02 · +412 XP

**What the lesson asked:** Add `uv run ty check` as a fourth check to the
`validate` skill, after the tests, formatting check, and linter, and update the
skill's description to mention type checking. Then invoke the skill and confirm
all four checks run.

**What changed:** `.agents/skills/validate/SKILL.md` now lists `uv run ty check`
as step 4 and its frontmatter description reads "tests, formatting check, linter,
and type checking". Invoking `@validate` ran all four checks clean: 162 tests
passed, 44 files already formatted, Ruff lint passed, and ty passed. Both Boot.dev
steps passed on the first run, awarding 180 lesson XP plus 32 streak XP and a
200 XP daily bonus.

**Key takeaways**

- A skill is mostly a reusable prompt: a directory with a Markdown file and
  optional assets such as scripts or resources.
- Skills fill the gap between retyping a long prompt and putting everything in
  `AGENTS.md`. They are prompts you reuse often, but not in every session.
- An agent can load a skill automatically or you can invoke it manually, so the
  same instructions stay available without costing context every session.
- Keep the skill's description accurate: it is what the agent matches against
  when deciding whether to load the skill.

```mermaid
flowchart LR
    A[Repeated prompt] --> B{Every session?}
    B -- yes --> C[AGENTS.md]
    B -- no --> D[Skill directory]
    D --> E[SKILL.md + assets]
    E --> F[Auto or manual load]
```

**Remember:** Put always-on rules in `AGENTS.md` and reusable, occasional
prompts in skills. / 常駐規則放進 `AGENTS.md`，可重複但非每次都用的提示放進 skill。

**中文摘要**

Skill 本質上就是可重複使用的提示，以目錄形式存放 Markdown 檔與選用的腳本或資源。
它介於「每次重打長提示」與「把所有指令塞進 `AGENTS.md`」之間：常用但非每次都需要。
本課在 `validate` skill 加入第四項 `uv run ty check`，並更新描述提及型別檢查；
實際呼叫後四項檢查全數通過（162 個測試、格式、lint、型別檢查），獲得 412 XP。

---

<a id="chapter-8"></a>

## 8.4 — Tests · 2026-11-30 · +140 XP

```mermaid
flowchart LR
    A["Write regression test"] --> B["See it fail"]
    B --> C["Fix the cause"]
    C --> D["Rerun test and full suite"]
```

**Remember:** See the test catch the bug before trusting the fix. /
先看測試抓到錯誤，再確認修正有效。

**What the lesson asked:** Add a test proving that `ralph ❌` never executes its
body. Run it and show the failure before changing the interpreter, then fix the
loop and rerun the tests.

**What changed:** The new `tests/test_loops.py` runs the example through
`run_source()` and checks empty stdout, empty stderr, and exit code `0`.
Before the fix, it failed with actual stdout `'never\n'` instead of `''`.
`sloperator/evaluator/interpreter.py` executed the body unconditionally before
checking the condition. Removing that one execution restores the documented
check-before-each-iteration behavior.
The focused test then passed. All 162 tests in the project working tree,
Ruff formatting, lint, and type checks passed. Boot.dev passed all three checks,
awarding 140 XP.

**Key takeaways**

- A failing regression test proves the test detects the reported bug. A test
  written only after the fix might pass without protecting the intended behavior.
- Show the actual failure before editing implementation code. Here, successful
  exit and empty stderr were not enough: exact stdout exposed the extra iteration.
- Fix the cause, not the symptom. Suppressing output would hide the bug;
  checking the condition before executing the body prevents every body side effect.
- Rerun the focused test for quick feedback, then the full suite to catch
  unintended effects on existing loops and functions.
- This restores the existing spec, rather than introducing new language behavior.
- Linters and type checks check structural properties; tests check the behavior
  you expect. Passing one kind of check does not replace the others.
- Unit tests give fast, local feedback. Integration tests exercise realistic
  interactions across components. This regression uses the public runner to
  cover the lexer, parser, and interpreter together.
- Repeatedly fixing one bug while creating another can signal thin coverage or
  a slow test loop. Fast full-suite commands such as `pytest` or `go test ./...`
  help agents self-correct; this project uses `uv run pytest -q`.

**中文摘要**

先新增回歸測試，確認初始條件為假的迴圈完全不執行，再修改實作。
測試先失敗，顯示實際輸出為 `never\n`，證明它確實抓到了錯誤。
原因是直譯器在檢查條件前無條件執行一次迴圈內容；移除該行後，
單項測試與完整測試皆通過。重點是修正執行順序，而不是隱藏輸出。
三項課程檢查全數通過，獲得 140 XP。
Lint 與型別檢查偏向結構正確性，測試則驗證實際行為；單元測試追求快速、局部的回饋，
整合測試驗證元件之間的配合。若修一個 bug 又產生另一個，要檢查覆蓋率是否不足，
或測試迴圈是否太慢，並維持能快速反覆執行的完整測試指令。

---

## 8.3 — Automatic Formatting · 2026-11-30 · +408 XP

```mermaid
flowchart LR
    A["Finish logic edits"] --> B["Run formatter once"]
    B --> C["Check formatting"]
    C --> D["Run tests"]
```

**Remember:** Finish the logic, then let the formatter handle style. /
先完成邏輯，再讓格式器統一風格。

**What the lesson asked:** Add an `AGENTS.md` rule to run the Ruff formatter after
any code changes, then add string-addition tests and observe whether the agent
formats the code without another reminder.

**What changed:** `AGENTS.md` now requires `uv run ruff format` after code edits,
followed by `uv run ruff format --check`. The new `tests/test_string_addition.py`
uses three parametrized cases to confirm that adding an empty string on either
side preserves `slop`, and joining `café` with `✨` prints `café✨`.
Every case checks stdout, stderr, and the exit code through `run_source()`.
The formatter ran immediately after the edit, without a second prompt, and
reported no changes needed. In the project working tree, all 161 tests,
formatting, lint, and type checks passed. All three Boot.dev checks passed,
awarding 408 XP.

**Key takeaways**

- Strict formatters remove decisions about indentation, trailing commas, and
  line length. That saves agent tokens and keeps formatting consistent.
- Finish the logic changes first; format as a final cleanup step rather than
  repeatedly formatting while the implementation is still changing.
- Examples from the lesson: `oxfmt` for JavaScript/TypeScript and other formats,
  `ruff` for Python, and `gofmt` for Go. This project uses Ruff.
- Put recurring workflow steps in project rules so new tasks do not depend on
  the user remembering to request them.
- `ruff format` applies formatting; `ruff format --check` only verifies it.
  Run the formatter first, then the check to confirm the result.
- A formatter handles layout, not correctness. Keep tests for actual behavior.
- Empty strings are an identity for string concatenation on either side.
  Include Unicode and emoji to check more than plain ASCII text.
- No interpreter change was needed: these tests pin existing behavior.

**中文摘要**

本課把「完成邏輯修改後，最後執行 Ruff 格式化，再檢查格式」寫入 `AGENTS.md`，
避免在編輯途中反覆格式化而拖慢進度。格式器統一縮排、逗號與行長，節省 token，
也讓風格一致，不必每次由使用者提醒。新增三個字串相加測試，
確認左右兩邊加空字串皆不改變原字串，且重音字母與 emoji 能正確串接。
Agent 在編輯後立即執行格式器，不需再次提醒；三項課程檢查全數通過，獲得 408 XP。

---

## 8.2 — Static Typing · 2026-11-29 · +139 XP

```mermaid
flowchart LR
    A["Change a type contract"] --> B["Run type checker"]
    B --> C["Fix affected code"]
    C --> D["Test runtime behavior"]
```

**Remember:** Types catch broken contracts before execution; tests confirm behavior. /
型別先抓契約錯誤，測試再確認執行行為。

**What the lesson asked:** Change built-in callbacks from a Python list of evaluated
arguments to a tuple, use the type checker to find affected code, and preserve
SlopLang's output. The lesson frames static typing as fast feedback for AI agents.

**What changed:**

- `sloperator/evaluator/values.py` — `Builtin.call` now has the callback contract
  `Callable[[tuple[Value, ...], int], Value]`.
- The first `uv run ty check` identified two mismatches: the list passed at the
  built-in call site and `hallucinate`'s list-typed callback parameter.
- `sloperator/evaluator/interpreter.py` — converts evaluated arguments to a tuple
  at the built-in boundary and updates `hallucinate`'s annotation. User-defined
  function calls still use their existing internal list.
- `tests/test_evaluator.py` — verifies that built-ins receive `(3, True)` and `()`,
  and that the example's exact stdout remains `"3 ✅\n\n"`.
- Validation in the project working tree: 158 tests, type checking, Ruff formatting,
  and lint passed. All three submitted Boot.dev checks passed, awarding 139 XP.

**Key takeaways**

- Static analysis can catch wrong argument types, wrong return types, missing
  fields, and downstream interface mismatches without executing the program.
- For AI coding, short feedback loops prevent a mistaken assumption from spreading
  across files, reducing rework, time, and token cost.
- Start by changing the contract, then let the type checker identify affected
  code. Here, its two precise diagnostics guided two small fixes.
- A tuple prevents callbacks from adding, removing, or replacing argument slots.
  It does not make every object referenced by a tuple deeply immutable.
- Arguments are already values when a built-in receives them: `1 + 2` becomes
  `3`, not source text. An empty call receives an empty tuple.
- Passing type checks is not proof of correct output. Keep behavioral tests:
  the example prints `3 ✅`, then a blank line.
- Python remains dynamically typed at runtime; its annotations plus `ty` provide
  static analysis. The lesson's Rust comment is an aside, not a reason to rewrite
  this project.

**中文摘要**

靜態型別是 agent 的快速護欄：不必執行程式，就能發現參數、回傳值、欄位與介面契約的錯誤，
避免錯誤假設擴散到多個檔案，浪費時間與 token。本課先把內建函式的參數契約改成 tuple，
型別檢查立即指出兩個不相容的位置，再依診斷修正。tuple 禁止新增、刪除或替換參數欄位，
但不代表深層不可變。實際輸出仍為 `3 ✅` 加一個空白行；三項課程檢查全數通過，獲得 139 XP。

---


## 8.1 — Feedback Loops · 2026-11-29 · +408 XP

```mermaid
flowchart LR
    A["Change"] --> B["Run checks"]
    B --> C{"Pass?"}
    C -->|No| D["Inspect and fix"]
    D --> B
    C -->|Yes| E["Submit"]
```

**Remember:** Checks turn guesses into evidence. / 用檢查取代猜測。

**What the lesson asked:** Add boolean-only unary `!`, tests, and a spec update.
Run Ruff formatting, fix any formatting issues, rerun the check, and submit the CLI tests.
Chapter 8 is **Feedback Loops**.
Study guide: [CH8: Feedback Loops](chapters/feedback-loops.md).

**What changed:** `sloperator/evaluator/interpreter.py` now flips booleans and rejects
non-booleans with a SlopLang runtime error. `tests/test_evaluator.py` covers the exact
`hallucinate(!✅, !❌, !!✅)✨` output (`❌ ✅ ✅`), repeated negation, precedence,
and invalid types. `docs/spec.md` documents the operator, precedence, and grammar.
Ruff reformatted one test; the repeated formatting check passed. All 156 tests,
lint, and type checks passed. Boot.dev initially could not launch pytest because
`.venv/bin/pytest` referenced the project's old directory. Running
`uv sync --group dev --reinstall-package pytest` repaired the launcher.
The resubmission passed all four steps and awarded 408 XP.

**Key takeaways**

- The loop is **attempt a change → run a check → inspect results → repeat**.
  Keep checks fast, accurate, and automated so agents can correct themselves.
- Good checks catch bad changes before more work builds on them and give precise
  failure details. Tests, formatters, linters, type checkers, and compilers provide
  different kinds of feedback; one passing check does not replace the others.
- Do not stop at reporting a fixable failure. Apply the correction and rerun the
  failing check, then verify the complete assignment.
- Match the actual submission command. `python -m pytest` passed, but that did not
  prove `uv run pytest -q` worked; its relocated virtual-environment launcher was broken.
- The lexer and parser already supported `!`; inspecting the existing path kept
  the implementation focused on the evaluator.

**中文摘要**

第八章的核心是「修改 → 執行檢查 → 閱讀結果 → 重複」。
快速、準確且自動化的測試、格式器、lint 與型別檢查，能讓 agent 根據明確的錯誤自行修正。
本課新增只接受布林值的 `!`、回歸測試與規格更新，修正格式後再次驗證。
提交時發現 pytest 啟動器仍指向搬移前的目錄，重新安裝 pytest 後四項課程檢查全數通過，
獲得 408 XP。不能只確認替代指令成功，還要驗證實際提交使用的指令。

---

<a id="chapter-7"></a>

## 7.2 — Rule Precedence · 2026-11-28 · +207 XP

```mermaid
flowchart LR
    A["Global rules"] --> D["Combined guidance"]
    B["Project rules"] --> D
    C["Relevant folder rules"] --> D
```

**Remember:** Keep specific guidance close to the code it governs. / 特定規則放在相關程式旁。

**What the lesson asked:** Add parser-specific rules for grammar methods and
syntax errors, then apply them without changing parser behavior.

**What changed:** `sloperator/parser/AGENTS.md` calls for one method per grammar
rule and syntax errors that describe the token found, including end of input.
`sloperator/parser/parser.py` folds `factor_tail()` into `factor()`, preserving
multiplication and division precedence, left associativity, and error messages.
All three Boot.dev checks passed, earning 180 lesson XP and 27 streak XP.

**Key takeaways**

- OpenCode combines global, repo-root, and relevant nested `AGENTS.md` files.
  Package rules add to the broader guidance.
- The root rules load at session start. A nested file loads when OpenCode first
  successfully reads a file or lists a directory in that subtree, and its rules
  stay in context for the rest of the conversation.
- Keep package-specific conventions near the code they govern so unrelated
  sessions don't spend context on them.

**中文摘要**

OpenCode 會合併全域、專案根目錄與相關子目錄的規則。首次成功讀取子目錄內的檔案或列出目錄時，
才載入該處的規則，並保留到對話結束。本課將 `factor_tail()` 併入 `factor()`，維持解析行為不變。

---

## 7.1 — AGENTS.md · 2026-11-28 · +207 XP

```mermaid
flowchart LR
    A["Repeated instructions"] --> B["AGENTS.md"]
    B --> C["Context for new sessions"]
```

**Remember:** Write down what you would otherwise repeat. / 把常重複的指示寫成規則。

**What the lesson asked:** Put recurring project instructions in `AGENTS.md` so
OpenCode loads them at the start of new sessions.

**What changed:** Condensed the existing `AGENTS.md` and verified its guidance
against the repo. It now includes focused test and type-check commands, the
runner API, the playground log path, and the OpenCode `run_slop` entry point.
It retains the Boot.dev submission and notes workflow. Boot.dev confirmed the
project instructions exist and awarded 207 XP. All 142 local tests and the
formatting, lint, and type checks passed.

**Key takeaways**

- Put shared project instructions in the repo and personal defaults in
  `~/.config/opencode/AGENTS.md`. OpenCode combines discovered instructions
  from the working directory's ancestors with global guidance.
- Use short, concrete instructions tied to the repo. Add good and bad examples
  when they clarify a rule an agent would otherwise misread.
- `CLAUDE.md` imports `AGENTS.md` here so the project guidance has one source.

**中文摘要**

將專案的常用指示放在 `AGENTS.md`，個人偏好則放在全域設定。這次精簡專案指示，
補上單項測試指令、執行入口及日誌路徑，並保留課程提交流程。課程檢查通過，獲得 207 XP。

---

<a id="chapter-6"></a>

## 6.12 — Secrets in Context · 2026-11-28 · +138 XP

```mermaid
flowchart LR
    A["Read secret file"] --> B["Permission check"]
    B --> C["Denied: no contents returned"]
```

**Remember:** Verify the boundary without revealing the secret. / 驗證阻擋效果，不揭露秘密。

**What the lesson asked:** Block reads of environment files and verify that
OpenCode denies a `read` tool request for `.env`.

**What changed:** Appended a `read` permission with resource `*.env` and
effect `deny` in `opencode.jsonc`. The `read` tool returned `Permission denied:
read` without returning file contents. Boot.dev passed its check and awarded
138 XP.

**Key takeaways**

- OpenCode uses the last matching permission rule. Putting the specific deny
  at the end of the project list gives it precedence over earlier matching rules.
- This rule applies to the `read` tool for paths ending in `.env`. Verify
  enforcement by checking the tool's response without printing the file.

**中文摘要**

在 `opencode.jsonc` 新增規則，拒絕 `read` 工具讀取符合 `*.env` 的路徑。
測試讀取 `.env` 時確認權限遭拒，未回傳檔案內容；課程檢查通過，獲得 138 XP。

---

## 6.11 — Forking · 2026-11-28 · +138 XP

```mermaid
flowchart LR
    A["Conversation checkpoint"] --> B["Original session"]
    A --> C["Forked session"]
    B --> D["Same working directory by default"]
    C --> D
```

**Remember:** A conversation fork is not filesystem isolation. / 對話分岔不代表檔案隔離。

**What the lesson asked:** Continue from a forked session and add a regression test
for a call used directly as an argument to another call.

**What changed:** `tests/test_nested_calls.py` runs `increment(double(20))` and
checks that the program prints `41` with no errors. All 142 local tests passed,
and the Boot.dev submission passed its nested-call check and awarded 138 XP.

**Key takeaways**

- Use `/fork` and choose a point in recent message history. The new session
  inherits context up to that point, so you can try a different approach
  without rebuilding context or adding the experiment to the original session.
- Both sessions share the working directory by default. Returning to the
  original session leaves the fork's file changes in place. Use a separate
  Git worktree when the experiment needs filesystem isolation.

**中文摘要**

分岔會複製截至分岔點的對話，之後兩個會話各自進行，但仍共用工作檔案。
本課新增巢狀呼叫的回歸測試，確認內層呼叫的結果可直接傳給外層，並輸出 `41`。
課程檢查通過，獲得 138 XP。

---

## 6.10 — Undo and Redo · 2026-11-28 · +138 XP

```mermaid
flowchart LR
    A["Before response"] -->|Change| B["After response"]
    B -->|Undo| A
    A -->|Redo| B
```

**Remember:** Verify the files after undo or redo; snapshots have limits. / 復原後仍要確認檔案。

**What the lesson asked:** Add a unary-minus regression test, undo the addition,
then redo it and verify that the restored test passes.

**What changed:** `tests/test_unary_minus.py` checks that unary minus rejects both
boolean literals with the expected runtime error. After undo, the file was absent
and Git reported no changes under `tests/`. After redo, both cases passed.
Boot.dev passed the restored-test check and awarded 138 XP.

**Key takeaways**

- `/undo` rolls back the last model response. OpenCode can also restore files
  changed by that response if it captured a matching filesystem snapshot.
- `/redo` restores the conversation and files after an undo. Use it before sending
  a new prompt, which makes the undo permanent.
- Snapshots require a Git repository and are best effort. They can't reliably
  reverse database writes, changes outside the repo, effects on running processes,
  or network operations. Keep using Git and backups.
- If a bad prompt led to a bad response, undoing and rephrasing can be quicker than
  trying to correct course in the same conversation.
- Verify undo and redo against the working tree: check that the file is gone
  after undo and rerun the test after redo.
- Checking the runtime diagnostic as well as the exit code confirms that unary
  minus rejected the boolean for the intended reason.

**中文摘要**

本課新增回歸測試，確認一元負號會拒絕兩種布林值並回報預期的執行錯誤。
復原後確認測試檔已移除，重做後兩個案例皆通過，課程獲得 138 XP。
`/undo` 會回退上一則模型回覆，有對應快照時也能還原檔案；送出新提示後就不能再 `/redo`。
快照需要 Git 儲存庫，無法可靠還原資料庫、儲存庫外的檔案變更、程序或網路操作。

---

## 6.9 — Configure Compaction · 2026-11-28 · +336 XP

```mermaid
flowchart LR
    A["auto: enable compaction"] --> D["Compacted context"]
    B["keep.tokens: retain recent context"] --> D
    C["buffer: reserve headroom"] --> D
```

**Remember:** Keep recent detail and leave room for the next turn. / 保留近期細節，也預留空間。

**What the lesson asked:** Enable automatic compaction, retain 10,000 recent tokens,
and reserve a 20,000-token buffer.

**What changed:** `opencode.jsonc` now sets `compaction.auto` to `true`,
`compaction.keep.tokens` to `10000`, and `compaction.buffer` to `20000`.
The Boot.dev submission passed and awarded 336 XP.

**Key takeaways**

- `auto` defaults to `true`; the lesson recommends leaving it enabled.
- `keep.tokens` is the approximate number of recent tokens kept alongside the summary.
- `buffer` is the number of tokens to leave free below the model's context limit.
  A larger buffer can trigger automatic compaction earlier.

**中文摘要**

本課在 `opencode.jsonc` 啟用自動濃縮，讓摘要保留約 10,000 個 token 的近期對話，
並預留 20,000 個 token 的上下文空間。課程檢查通過，獲得 336 XP。

---

## 6.8 — Compaction · 2026-11-27

```mermaid
flowchart LR
    A["Long conversation"] --> B["Summary and recent context"]
    B --> C["Continue with less detail"]
```

**Remember:** Compaction saves space, not every detail. / 濃縮省空間，但會遺失細節。

**What the lesson asked:** Understand how OpenCode keeps long sessions going. A raw
model API can reject an oversized request; OpenCode automatically compacts the
session as it approaches the model's context limit.

**What changed:** Added these notes in `notes/README.md`; this lesson did not require
an interpreter or configuration change.

**Key takeaways**

- Compaction is lossy. OpenCode continues with a summary and some recent context.
  Earlier messages are still saved on disk, but details omitted from the summary
  may no longer be in the model's active context.
- Use `/compact` to compact manually at a natural checkpoint, such as after finishing
  a task. Tell it what to preserve: the goal, key files, constraints, decisions,
  failed attempts, and the next step.

**中文摘要**

OpenCode 接近模型的上下文上限時，會自動將對話濃縮成摘要，並保留部分近期內容。
舊訊息仍存在磁碟上，但省略的細節可能不再出現在模型的上下文中。完成一個階段後，
可用 `/compact` 手動濃縮，並指定要保留的目標、限制、決策與下一步。

---

## 6.7 — Lost in the Middle · 2026-11-27 · +136 XP

```mermaid
flowchart LR
    A["Goal and constraints first"] --> B["Supporting detail"]
    B --> C["Short reminder if needed"]
```

**Remember:** Put critical information where it is easier to retrieve. / 關鍵資訊放在容易找回的位置。

**What the lesson asked:** Put the goal and key constraints up front. The *Lost in the
Middle* study found that models often retrieve information better from the beginning or
end of a long context than from its middle.

**What changed:** `README.md` is now 32 lines, with all `uv run` commands on lines
8–19. It links to `docs/spec.md` for the language specification. The example ran and
passed syntax checking; all 139 tests, formatting, lint, and type checks passed.
The submitted lesson passed all three README checks and awarded 136 XP.

**Key takeaways**

- A large context window doesn't guarantee that every part gets used equally well.
  The effect varies by model and task, and fact retrieval differs from instruction following.
- In long prompts and reusable templates, state the goal and must-follow constraints
  first. Put supporting material after them, and consider a short reminder at the end.

**中文摘要**

模型在長上下文中，通常較容易找回開頭或結尾的資訊；效果因模型與任務而異，找資料也不同於遵循指令。
撰寫長提示時，先列目標和關鍵限制，必要時在結尾簡短提醒。本次將執行與驗證指令移到 README 前 20 行，
語言規格則直接連到 `docs/spec.md`。課程三項檢查全部通過，獲得 136 XP。

---

## 6.5 — File Watcher · 2026-11-27 · +136 XP

```mermaid
flowchart LR
    A["File changes"] --> B["Watcher filter"]
    B -->|Relevant| C["Reload watched components"]
    B -->|Ignored| D["Skip event"]
```

**Remember:** Ignoring watcher events does not block file reads. / 忽略監視事件不等於禁止讀取。

**What the lesson asked:** understand that OpenCode watches the filesystem so it can reload
watched skills and plugins while running, that watching cannot merge conflicting edits, and that
`watcher.ignore` in `opencode.jsonc` suppresses events for matching paths without stopping the
agent from searching or reading them. The lesson also advises leaving the option alone unless
watcher noise is actually a problem.

**What changed:**

- `opencode.jsonc` — added `"watcher": { "ignore": ["logs/**"] }` so playground run logs stop
  producing filesystem events. The pattern is root-relative, matching where the playground writes
  (`<root>/logs/runs.log`).
- Validation: the file still parses as JSONC after stripping comments, and the `watcher` block
  reads back as `{"ignore": ["logs/**"]}`. The submitted lesson passed its check (playground logs
  are excluded from the file watcher) and awarded 136 XP.

**Key takeaways**

- The watcher is a live-reload mechanism for skills and plugins, not a safety net for edits. Two
  writers touching the same file can still conflict, and edit tools fail when their expected text
  has moved — review the diff whenever you and an agent share a file.
- `watcher.ignore` is orthogonal to `.gitignore` and `.ignore`: it filters filesystem events only.
  The agent can still search and read those paths, so it is not a privacy or context control.
- Patterns are globs relative to the project root, and `**` is needed to cover nested files.
- Config is read at startup, so a watcher change applies on the next session, not immediately.
- Default to not touching this option. Add entries only for paths that genuinely churn, like
  rebuild artifacts or append-only logs.

**中文摘要**

本课讲 OpenCode 的文件监视器：它监听文件变化以便热重载 skills 和插件，但无法合并冲突编辑，
所以与 agent 同时改同一文件时要看 diff。`opencode.jsonc` 里的 `watcher.ignore` 只屏蔽文件系统
事件，不影响 agent 搜索或读取这些文件，因此不是隐私或上下文控制手段。本次为 playground 日志
加入 `logs/**`。配置在启动时读取，需重启会话生效；除非确实遇到监视噪音，否则不建议改动此项。
课程检查通过，获得 136 XP。

---

## 6.4 — Ignoring Files · 2026-11-27 · +405 XP

```mermaid
flowchart LR
    A["Noisy files"] --> B[".gitignore: Git and normal search"]
    A --> C[".ignore: search only"]
```

**Remember:** Choose whether to affect Git, search, or both. / 先分清要影響 Git、搜尋，還是兩者。

**What the lesson asked:** keep noisy files out of the agent's context. OpenCode's content
searches use ripgrep, which honors `.gitignore` by default, so generated output, dependency
trees, large logs, and binary blobs should be ignored the normal way. When a path needs to be
searchable despite `.gitignore`, or excluded without changing what Git tracks, add a `.ignore`
file at the project root.

**What changed:**

- `.gitignore` — added `logs/`. The playground writes run history to `<project root>/logs/runs.log`
  (`playground/server.py`), so the entry sits at the repo root rather than under `playground/`.
- `.ignore` — new file containing `uv.lock`, so ripgrep-based searches skip the ~16 KB lockfile
  while Git keeps tracking it.
- Validation: `git check-ignore -v logs/runs.log` reports the new rule, and `git ls-files uv.lock`
  still lists the lockfile. The submitted lesson passed all three checks (Git ignores playground
  logs, the lockfile is excluded from ordinary search, Git still tracks the lockfile) and awarded
  405 XP.

**Key takeaways**

- `.gitignore` is the default lever: it shapes both what Git tracks and what ripgrep searches,
  so ordinary hygiene (`.venv/`, caches, logs) covers most context bloat.
- `.ignore` is the escape hatch. It only affects search tools, never Git, which makes it the right
  place for files that must stay committed but are noise to read.
- Ignoring is a hint, not a wall: explicit file patterns can override exclusions, and the agent
  can still open an ignored file directly when it genuinely needs to.
- Put the pattern where the file actually lives. The playground's log path resolves to the project
  root, so `logs/` at the root is correct and `playground/logs/` would have been wrong.

**中文摘要**

本课讲如何避免无关文件撑爆上下文：ripgrep 默认遵守 `.gitignore`，所以构建产物、依赖目录、
大日志和二进制文件照常忽略即可。若想让被 `.gitignore` 覆盖的路径仍可被搜索，或想排除某文件
但不影响 Git 跟踪，就在项目根目录建 `.ignore`。本次在 `.gitignore` 加入 `logs/`（playground
的日志实际写在项目根目录），并新建 `.ignore` 写入 `uv.lock`，让搜索跳过锁文件而 Git 继续跟踪。
课程三项检查全部通过，获得 405 XP。

---

## 6.3 — New Sessions · 2026-11-26 · +335 XP

```mermaid
flowchart LR
    A["Fresh session"] --> B["Read relevant files and constraints"]
    B --> C["Implement and verify"]
```

**Remember:** A new session needs a brief, not the whole history. / 新對話需要重點交接，不是全部歷史。

**What the lesson asked:** allow `hallucinate` to accept any number of arguments, print
them separated by spaces with a final newline, and print a blank line when called without
arguments. Update the tests and language specification.

**What changed:**

- `sloperator/evaluator/interpreter.py` — replaced the one-argument restriction with a
  space-joined sequence of stringified arguments followed by a newline.
- `tests/test_evaluator.py` — covered zero, one, and multiple arguments, mixed value types,
  empty strings, and the unchanged `nil` return value.
- `docs/spec.md` — documented variadic output and the blank-line case with examples.
- `README.md` — updated the quick-reference description of `hallucinate`.
- Validation: all 139 tests, formatting, and lint passed. The submitted lesson passed all
  three checks and awarded 335 XP.

**Key takeaways**

- A focused task can be verified from the current files without relying on earlier session
  history; inspect existing changes before overwriting or duplicating work.
- Joining stringified values with `" "` preserves existing value formatting and adds no
  trailing separator. Joining an empty list naturally produces the blank-line case.
- Test exact output, including spaces and newlines, and preserve return-value behavior when
  changing a built-in's accepted arguments.

**中文摘要**

本课让 `hallucinate` 支持任意数量参数：参数之间用一个空格分隔，最后换行；
没有参数时输出空行，返回值仍为 `nil`。测试涵盖混合类型、空字符串及返回值，
并同步更新规范与 README。139 项测试、格式和 lint 检查通过，课程提交获得 335 XP。

---

## 6.2 — Context As RAM · 2026-11-25 · +333 XP

```mermaid
flowchart LR
    A["Task"] --> B["Select relevant context"]
    B --> C["Working memory for this task"]
```

**Remember:** Context is working memory, not an archive. / 上下文是工作記憶，不是資料倉庫。

**What the lesson asked:** treat the model's context window as working memory, like RAM: give the
agent relevant task details without bloating its input with unrelated information. The practical
exercise was to fix comment-related line tracking and add a regression test so `— a comment\n@`
reports a lexical error on line 2, not line 1.

**What changed:**

- `sloperator/lexer/scanner.py` — removed the comment branch's newline consumption. The regular
  newline handler now increments the line counter, including after consecutive comments.
- `tests/test_lexer.py` — added the exact reproducer to the lexical-error cases, checking the
  line number, message, and formatted error. Confirmed it failed before the fix.
- Validation: all 133 tests, formatting, lint, and type checks passed. The submitted lesson
  passed all three checks, including consecutive comments and blank lines.

**Key takeaways**

- **Context is working memory, not an archive.** Like hoarding browser tabs, retaining unrelated
  information uses capacity without helping the current task.
- The lesson's token-generation model is `input tokens → model → next token`. Irrelevant input
  can make inference slower and more expensive, confuse the model, and increase bad responses.
- Reading files, fetching web content, and using tools add data—or sometimes summaries—to
  context. Tool output is part of the memory budget, not free background activity.
- In the lesson's OpenCode interface, the right-hand sidebar's **Context** section shows usage
  in tokens and as a percentage of the model's maximum context window.
- **Optimize relevance, not just brevity.** Agents can discover files and folders, but a useful
  prompt still supplies the details needed for the task, just as when briefing a coworker.
  Here, the reproducer, expected line number, scanner path, and regression-test path were relevant.
- Exercise-specific lesson: keep newline accounting in one place and assert diagnostic locations
  in regression tests. Watching the new test fail before the fix established that it caught the bug.

**中文摘要**

把 context window 当作 RAM：它是当前任务的工作记忆，不是所有资料的仓库。读文件、抓网页、
使用工具都会把内容或摘要放进上下文；无关信息会增加延迟和成本，也可能干扰回答。课程中的
OpenCode 右侧 Context 区显示 token 用量及占上限的百分比。提示词要追求相关性，而不只是短：
像交代任务给同事一样，给足复现步骤、预期行为和相关路径，省略无关故事。本次练习修复了注释
吞掉换行导致行号错误的问题，并用回归测试验证；提交通过，获得 333 XP。

---

<a id="chapter-5"></a>

## 5.6 — Task Permissions · 2026-11-23 · +132 XP

```mermaid
flowchart LR
    A["Requested action"] --> B["Last matching permission rule"]
    B --> C["Allow, ask, or deny"]
```

**Remember:** Put broad rules first and narrow exceptions last. / 廣泛規則在前，特定例外在後。

**What the lesson asked:** add a project-level permission rule that denies the `subagent` action for
the `explore` resource, then confirm the child agent can no longer be launched. The lesson's fuller
example shows the general shape: a catch-all `subagent` deny, then narrower exceptions — a glob
resource like `orchestrator-*` to allow a family of subagents, and `code-reviewer` with `effect: "ask"`
to require approval.

**What changed:**

- `opencode.jsonc` — appended `{ "action": "subagent", "resource": "explore", "effect": "deny" }` to
  the `permissions` array, after the existing `shell` and `run_slop` rules.

**Key takeaways**

- Permissions are last-match-wins, so the deny has to sit *after* any broader allow that would cover it.
  Appending is the safe default; inserting above a wildcard allow silently does nothing. The lesson's
  example depends on this: the `"*"` deny comes first, then the exceptions override it.
- `resource` is a pattern, not just a name. `orchestrator-*` matches any subagent ID with that prefix,
  which is how you allow a whole family without listing each one.
- `effect` has three values, and `ask` is the middle ground: `deny` blocks outright, `allow` runs
  silently, `ask` pauses for approval. Use `ask` when the subagent is legitimate but expensive or
  consequential.
- These rules govern what an agent can invoke *automatically*. They do not stop you from launching a
  subagent yourself through the UI — so a deny is a guardrail on the model, not a hard security
  boundary against the human.
- The failure mode is clean: the tool call returns `Permission denied: subagent` and no child session
  starts. Worth verifying by actually attempting the call rather than trusting the config file — a
  typo'd action name would leave the file looking correct and the permission open.
- Denying a subagent is a context-budget decision as much as a safety one. `explore` is cheap and
  read-only, so the usual reason to block it is to force the work into the main session where you can
  see it, not to prevent damage.

**中文摘要**

在 `opencode.jsonc` 的 `permissions` 数组末尾追加
`{ "action": "subagent", "resource": "explore", "effect": "deny" }`，禁止 `explore` 子 agent。
课程示例展示了完整写法：先一条 `"*"` 的 deny 兜底，再用 `orchestrator-*` 这样的通配 resource
放行一族子 agent，用 `code-reviewer` + `effect: "ask"` 要求审批。权限规则是**最后匹配生效**，
所以 deny 必须放在更宽的 allow 之前、例外放在之后。`effect` 有三种：`deny` 直接拒绝、`allow`
静默放行、`ask` 暂停等待批准。这些规则只约束 agent 的**自动**调用，不阻止你在 UI 里手动启动
subagent——所以它是给模型的护栏，不是对人的安全边界。实际调用一次确认返回
`Permission denied: subagent`、子会话没有启动——只看配置文件不够，action 名字打错的话文件看起来
依然正确。禁止 subagent 往往是为了把工作留在主会话里可见，而不只是出于安全考虑。

---

## 5.5 — Subagents · 2026-11-23 · +198 XP

```mermaid
flowchart LR
    A["Parent gives focused brief"] --> B["Child investigates separately"]
    B --> C["Summary returns to parent"]
```

**Remember:** Delegate a bounded task, then verify the summary. / 委派明確小任務，再驗證摘要。

**What the lesson asked:** use a subagent to find a `LexicalError` path with no regression test, then
add that test in a new file. The lesson frames subagents as isolated child sessions that the primary
agent can spin off concurrently — built-in `general` (multi-step research and execution) and `explore`
(fast, read-only codebase/web search) — invoked autonomously as a tool or manually with `@explore …`.

**What changed:**

- `tests/test_lexer_regression.py` — new file with two tests for the `unterminated string` error raised
  at `scanner.py:127` (trailing backslash at EOF): one at the `tokenize` level, one end-to-end through
  `run_source` asserting the exact stderr line and exit code 1.

**Key takeaways**

- The point of a subagent is **isolation**, not delegation for its own sake. Every search, command, and
  intermediate thought stays in the child session; only the summary comes back. That is what keeps the
  parent's context clean enough to reason with.
- The three benefits are separable and you should pick the subagent type for the one you want:
  isolation (context hygiene), cost (the child can run a cheaper model), and speed (background calls run
  in parallel while the parent keeps working; foreground calls block).
- `explore` is read-only by design, so it is the right default for "go find X and summarize". Reach for
  `general` only when the child must actually change something.
- The subagent's headline answer was wrong: it reported "uncovered messages: none", which contradicted
  the task premise. Its own caveats section contained the real finding. Read the caveats, not just the
  summary — a subagent that answers "nothing to do" is a signal to check its reasoning, not to stop.
- The gap was not a missing *message* but a missing *site*. `unterminated string` is raised from two
  places in the scanner; only the EOF/newline one was tested through the runner. Coverage by message
  string hides duplicate raise sites.
- Test at the boundary the user sees. A lexer-level test proves the exception is raised; a
  `run_source` test proves it is caught and formatted instead of escaping as a traceback. Both are
  cheap, so keep both.
- Delegating the search was still worth it: enumerating 12 raise sites and cross-checking every test
  file is mechanical work that would have eaten main-context budget.

**中文摘要**

subagent 是主 agent 可以并发派生的专用子会话，内置 `general`（多步研究与执行）和 `explore`
（快速只读的代码库/网页探索），既能由主 agent 自动调用，也能用 `@explore …` 手动触发。核心价值是
**隔离**：搜索、命令、中间思考都留在子会话里，只有结论回到主会话，主上下文因此保持干净。三个好处
可以分开看——隔离（上下文卫生）、成本（子会话可用更便宜的模型）、速度（后台调用并行，前台调用阻塞）。
本课用 subagent 找出没有回归测试的 `LexicalError` 路径，再新建测试文件补上。subagent 的结论
"没有未覆盖的消息" 与任务前提矛盾，真正的线索藏在它自己的 caveats 里：`unterminated string`
在 scanner 里有两个抛出点，只有 EOF/换行那个有端到端测试，行尾反斜杠那个没有。所以新建
`tests/test_lexer_regression.py`，一个测 `tokenize` 层，一个测 `run_source` 层（断言 stderr 和
退出码）。教训：按消息字符串统计覆盖率会掩盖重复的抛出点；subagent 说"没事可做"时要看它的推理过程。

---

## 5.4 — Max Steps · 2026-11-23 · +330 XP

```mermaid
flowchart LR
    A["Set step budget"] --> B["Agent works within budget"]
    B --> C["Final summary without tools"]
```

**Remember:** A step limit bounds drift, not intelligence. / 步數限制控制偏離範圍，不代表能力。

**What the lesson asked:** cap how many agentic steps a custom agent can take by setting `steps` in
its frontmatter, so a runaway agent stops instead of looping.

**What changed:**

- `.opencode/agents/review.md` — added `steps: 2` to the frontmatter, directly after `mode: primary`.
  The review agent now gets two steps (one tool call plus the final answer) before it is cut off.

**Key takeaways**

- `steps` is a per-agent budget on agentic turns, not on tool calls inside a turn. A step is one
  model turn that may issue tool calls; the final text answer is the last step. So `steps: 2` means
  "one round of tools, then answer" — enough for a single read, not enough for a multi-file sweep.
- The budget is a guardrail against loops, not a quality setting. Too low and the agent answers from
  partial context; too high and a confused agent can burn tokens wandering. Pick it from the shape of
  the task, not from a default.
- It pairs naturally with the read-only permission set from 5.3: a review agent that can't edit and
  can't loop is cheap to run and safe to leave unattended.
- The lesson's check is behavioral, not textual — it verifies the agent actually stops after two
  steps, so a typo'd key would fail even though the file "looks" right.

**中文摘要**

在 `.opencode/agents/review.md` 的 frontmatter 里加上 `steps: 2`，限制这个 agent 最多走两步。
`steps` 限制的是 agent 的轮次（一次模型回合，可以包含工具调用），不是工具调用次数；最后输出答案
也算一步。所以 `steps: 2` 等于"先调一轮工具，再给结论"。它是防止 agent 死循环的护栏，不是质量
旋钮：设太小会基于不完整上下文作答，设太大则可能空转烧 token。配合 5.3 的只读权限，这个评审
agent 既不能改代码也不会无限循环。

---

## 5.3 — Custom Agents · 2026-11-22 · +461 XP

```mermaid
flowchart LR
    A["Role instructions"] --> D["Focused agent"]
    B["Model"] --> D
    C["Permissions"] --> D
```

**Remember:** Define the job and the boundaries together. / 同時定義任務與權限邊界。

**What the lesson asked:** create `.opencode/agents/review.md` as a new **primary** agent with a
review-focused system prompt and permissions that deny everything except `read`, `glob`, and `grep`.

**What changed:**

- `.opencode/agents/review.md` — frontmatter with `description`, `mode: primary`, and four permission
  rules; body is the review checklist (bugs, tradeoffs, suggestions without edits, quality,
  performance, security).
- Permissions start with a catch-all `action: "*"` deny, then allow `read`, `glob`, and `grep`.

**Key takeaways**

- The lesson's example only denied `edit` and `shell`, which still leaves `webfetch`, `websearch`,
  `skill`, and `subagent` open. "Deny all except three" needs an explicit `"*"` deny first — the
  example and the requirement are not the same thing, and the requirement wins.
- Order is the whole mechanism: rules are last-match-wins, so the broad deny must come first and the
  three allows after it. Same rule as the shell permissions in `opencode.jsonc`.
- `mode: primary` makes it a session you switch into, not something the main agent launches. A
  subagent version would be `mode: subagent` and would need a `description` the parent model can read
  to choose it.
- Denying `shell` also denies `git diff`, so this agent reviews the working tree as it stands, not
  uncommitted changes. If diff review matters, allow `git diff *` after the deny.
- A read-only agent is a *review* tool, not a *fix* tool: it can point at the bug but can't touch it,
  which keeps the review honest and the diff empty.

**中文摘要**

创建 `.opencode/agents/review.md` 作为新的 primary agent：系统提示词负责评审清单（bug、权衡、
只建议不修改、代码质量、性能、安全），权限只允许 `read`、`glob`、`grep`。课程示例只 deny 了
`edit` 和 `shell`，但那样 `webfetch`、`websearch`、`skill`、`subagent` 仍然可用，所以先加一条
`action: "*"` 的 deny，再放行三个只读动作——权限规则是**最后匹配生效**，顺序不能反。另外 deny
`shell` 也意味着不能用 `git diff`，这个 agent 只能看工作区现状。

---

## 5.2 — Temperature · 2026-11-21 · +394 XP

```mermaid
flowchart LR
    A["Same task"] --> B["Lower temperature: less variation"]
    A --> C["Higher temperature: more variation"]
```

**Remember:** Temperature changes variation, not guaranteed quality. / 溫度調整變化程度，不保證品質。

**What the lesson asked:** pick a model that accepts a temperature setting, set the model-level
`body.temperature` to `0.9`, brainstorm five Sloperator slogans into `SLOGANS.md`, then lower the
value to `0.1`. Then start a fresh session, ask for five more slogans, and compare.

**What changed:**

- `opencode.jsonc` — `model` already pointed at `opencode/deepseek-v4.1-flash-free`, so no model
  switch was needed; added `providers.opencode.models."deepseek-v4.1-flash-free".body.temperature`,
  set to `0.9` for the brainstorm and left at `0.1`.
- `SLOGANS.md` — batch 1 (this session, 0.9), batch 2 (fresh child session, 0.1), and a comparison.

**Key takeaways**

- The temperature override belongs on the **model**, not the agent and not the provider:
  `providers.<provider>.models.<id>.body` is what reaches the request. The agent-level
  `request.body` is preserved for later but not sent yet, which is a silent no-op if you put it
  there.
- Config changes land on **new requests**, not the turn already running — so the `0.1` applies from
  the next message, and the batch I generated at `0.9` never retroactively changes.
- The comparison didn't isolate temperature. Batch 2's brief listed the language keywords and it
  returned them; **prompt content dominated sampling settings**, which is the chapter-4 lesson
  restated.
- What low temperature actually changed was **form**: batch 2 kept one template (statement, comma,
  resolution, ✨ — three of five) while varying nouns, where batch 1 used four shapes across five
  lines. Diversity drops in structure before it drops in vocabulary.
- A fresh session is the clean way to remove conversational anchoring — and the reason its output
  needed a written brief. Isolation and amnesia are the same feature.

**中文摘要**

课程要求验证 temperature：把模型级 `body.temperature` 设为 0.9 生成五个口号，再降到 0.1 换新会话
生成五个并比较。配置位置容易记错——要写在 `providers.<provider>.models.<id>.body`，agent 级
`request.body` 目前不会真正发送。比较结果说明：低温度不只是"更保守"，更明显的表现是**结构趋同**
（五条里三条同一个句式，只换名词）；而两批风格差异主要来自提示词里给的词汇表，说明提示词内容
比采样参数更能决定输出。温度是方差旋钮，不是质量旋钮。

---

<a id="chapter-4"></a>

## 4.8 — Speech to Text · 2026-11-20 · +128 XP

```mermaid
flowchart LR
    A["Speak"] --> B["Review transcription"]
    B --> C["Send and test the result"]
```

**Remember:** A plausible word can still be the wrong word. / 看似合理的轉寫也可能聽錯。

**What the lesson asked:** create `examples/countdown.slop` from a *dictated* instruction —
SlopLang that prints 3, 2, 1 on separate lines, then prints `liftoff`. Review the transcription
before sending it.

**What changed:**

- `examples/countdown.slop` — `slop n = 3✨`, `ralph n > 0` printing then decrementing, and a final
  `hallucinate(“liftoff”)✨`.
- Initially committed with `later` as the last line (`682ae09`); the lesson's output check caught it,
  and `8e77b18` corrected the word.

**Key takeaways**

- Speech-to-text fails *quietly* on rare words: `liftoff` became `later` — a real English word, so
  nothing looked garbled and no spellcheck fired. The damage showed up only as wrong output.
- Reading the transcription back is not the same as trusting it. I flagged `later` as the one risky
  word and still shipped it; the honest move was to ask before sending, not after.
- The lesson check was the actual reviewer: it compared stdout against `3 / 2 / 1 / liftoff` and
  failed on a single word. Executable expected output catches transcription errors that prose
  review waves through.
- A countdown needs no `for` loop: a `slop` counter with `ralph n > 0` and `n = n - 1` is idiomatic
  here, and `hallucinate(number)` prints digits bare.
- A failing lesson step means stop — no notes, no push — then fix and resubmit. The second run
  passed both steps and gained the XP.

**中文摘要**

课程要求根据**语音转写**的指令创建 `examples/countdown.slop`：打印 3、2、1 再打印 `liftoff`。
转写把 `liftoff` 听成了 `later`，而 `later` 是合法英文单词，所以没有任何乱码或拼写提示，错误
只体现在输出上。第一次提交因此失败；改成 `liftoff` 后重新提交通过。教训：语音转写对生僻词是
**静默出错**，回读转写文本时要主动质疑可疑词，最好直接问；可执行的期望输出才是真正的校对。
实现上用 `ralph n > 0` 递减计数即可，不需要 `for`。

---

## 4.6 — Queueing · 2026-11-20 · +128 XP

```mermaid
flowchart LR
    A["New instruction while agent runs"] --> B["Enter: steer current work"]
    A --> C["Ctrl+X then Enter: queue next work"]
```

**Remember:** Decide whether to redirect now or wait your turn. / 分清現在轉向，還是排隊等待。

**What the lesson asked:** `hallucinate(1 / 0)✨` crashed with a Python traceback. It had to become a
SlopLang runtime error reading `division by zero`, keep the correct line number while preserving
output printed before the failure, and ship with a test. The lesson's prompt-box skill was
**queueing**: `Ctrl+X` then `Enter` holds a prompt until the running turn finishes, instead of
`Enter` alone, which steers it.

**What changed:**

- `sloperator/evaluator/interpreter.py` — the `TokenType.SLASH` branch now checks the right operand
  before calling `truncating_divide` and raises `SlopRuntimeError(operator.line, "division by
  zero")`.
- `tests/test_errors.py` — one parametrized row, `("hallucinate(1 / 0)✨", "runtime", 1, "division
  by zero")`; suite 128 → 129.

**Key takeaways**

- `ZeroDivisionError` is not a `SlopError`, so it slipped straight through `run_program`'s
  `except SlopError` and escaped as a traceback. The interpreter's contract is "only SlopLang
  errors leave the evaluator" — every new arithmetic path has to uphold it.
- The guard belongs in `binary`, not inside `truncating_divide`: only the caller holds the operator
  token, and the diagnostic needs that token's line.
- Ordering the guard after the numeric-operand check keeps `"a" / 0` a type error rather than
  mislabelling it as division by zero — the first invalid thing wins.
- A parametrized error-table test is the cheap way to pin kind, line, message, and exit code at
  once. Because the table runs through `run_source`, an escaping Python exception fails the test
  instead of hiding behind a caught error.
- `Enter` while the agent works **steers**; `Ctrl+X` then `Enter` **queues**. Same key, two
  intents — steering changes the current turn, queueing waits its turn.

**中文摘要**

`1 / 0` 之前抛出 Python 的 `ZeroDivisionError`，它不属于 `SlopError`，所以绕过 `run_program` 的
捕获变成 traceback。修复方式是在 `binary` 的除法分支里先检查除数为零，用运算符所在行号抛出
`SlopLang runtime error at line 1: division by zero`；放在调用处而不是 `truncating_divide`
内部，是因为只有调用方持有 token 的行号。参数化错误测试表一次性校验类型、行号、消息和退出码。
同时记住提示框的区别：agent 运行中按 `Enter` 是**转向**，`Ctrl+X` 再 `Enter` 才是**排队**。

---

## 4.5 — The Prompt Box · 2026-11-20 · +328 XP

```mermaid
flowchart LR
    A["Compose task and expected output"] --> B["Attach relevant files"]
    B --> C["Send and verify"]
```

**Remember:** Give the agent both the source and the success condition. / 提供參考資料，也說明成功條件。

**What the lesson asked:** create `examples/doubling.slop` that doubles the number 13 and prints
26, using the prompt box properly — attach `docs/spec.md` and `examples/hello.slop` with `@`,
write a multiline prompt with the task separated from its expected output, then verify with shell
mode.

**What changed:**

- `examples/doubling.slop` — `clanker double(number)` shipping `number * 2`, called once with 13.
- `notes/chapters/the-prompt-box.md` — the chapter study guide this lesson belongs to.
- Included in `notes: The Prompt Box chapter guide` (`b3feb63`).

**Key takeaways**

- Attaching exact sources beats describing them; `@docs/spec.md` removed any guesswork about
  terminators, comment syntax, or statement shape.
- The `Expected output: 26` block is what made verification possible. The sample snippet printed
  42 from 21, so without a written target it would have been easy to reproduce 42 by habit.
- Changing the input from 21 to 13 is deliberate: it forces you to understand the code rather than
  transcribe it.
- Shell mode (`!` command) turns a claim into evidence, and its output joins the session, so the
  next prompt can refer to the real result.
- `--check` first, then run, then the full suite — three cheap layers instead of one trusting one.

**中文摘要**

用 `@` 附加 `docs/spec.md` 与 `examples/hello.slop` 提供准确上下文，多行提示把任务与预期输出
（13 → 26）分开，再用 shell 模式运行确认输出。把示例里的 21 改成 13 是为了避免照抄，真正理解
`clanker` + `ship` 的组合；最后用 `--check`、实际运行和完整测试三层确认。

---

## 4.4 — Steering · 2026-11-19 · +326 XP

```mermaid
flowchart LR
    A["Agent working"] --> B["Clarify the requirement"]
    B --> C["Continue toward corrected goal"]
```

**Remember:** Correct direction early to avoid rework. / 越早修正方向，越少返工。

**What the lesson asked:** add a CLI flag that validates a file's syntax without executing it.
Partway through, the request was steered: use `--check` instead of the originally named
`--validate`.

**What changed:**

- `sloperator/runner.py` — new `check_program()` that tokenizes and parses without touching the
  interpreter, plus a shared `raise_recursion_limit()` so check mode is as safe as a real run.
- `sloperator.py` — parses `--check` before the path; exit `0` valid, `1` lexical/syntax error on
  stderr, `2` unreadable file or bad usage. Success prints nothing.
- `tests/test_cli.py` — four cases: valid file, syntax error proven not to execute, runtime error
  still accepted, missing filename.
- `docs/spec.md` and `README.md` — one line documenting the flag beside the run command.

**Key takeaways**

- Steering is cheap when it arrives before code is written: the flag name changed and nothing had
  to be undone. Read the steer as a correction to the requirement, not to the task.
- "Check" means lex and parse only. A program with an undefined variable is syntactically valid,
  so it must pass — mixing in runtime checks would make the flag a different feature.
- Silent success plus meaningful exit codes is what makes a validator usable in scripts and
  pre-commit hooks.
- Proving "does not execute" needs a program that prints *before* the syntax error, then asserting
  stdout is empty. Exit code alone can't distinguish "not run" from "ran and failed".
- Sharing the recursion guard kept check mode from being accidentally weaker than a real run on
  deeply nested input.

**中文摘要**

新增 `--check` 参数：只做词法与语法分析、不执行程序，语法正确返回 0，语法错误返回 1 并输出
原有错误格式。中途收到 steering 消息把 `--validate` 改名为 `--check`，因为当时还没写代码，
改名没有返工成本。验证「不执行」时必须用先打印再报错的程序，断言 stdout 为空。

---

## 4.2 — Plan Agent · 2026-11-18 · +387 XP

```mermaid
flowchart LR
    A["Inspect and clarify"] --> B["Plan scope and checks"]
    B --> C["Implement and validate"]
```

**Remember:** Reduce uncertainty before writing code. / 先減少不確定性，再寫程式。

**What the lesson asked:** add `loadbearing` to SlopLang — an immutable variable declaration
(`const`-like). It must require an initializer, share `slop`'s scoping rules, forbid
reassignment with `cannot assign to loadbearing '<name>'`, and forbid same-scope redeclaration.
Plan the work before touching code, and document it in the spec.

**What changed:**

- `lexer/tokens.py` — new `TokenType.LOADBEARING` and a `KEYWORDS` entry.
- `parser/parser.py` — `declaration()` matches either keyword and passes `mutable` into
  `var_decl`, so one code path serves both declarations.
- `evaluator/environment.py` — `Binding` gained a `loadbearing` flag; `assign` chooses the
  message between `cannot assign to loadbearing 'X'` and the existing immutable-binding text.
- `evaluator/interpreter.py` — `VarDecl` declares with `loadbearing=not mutable`.
- `docs/spec.md` — keyword table, Variables section, grammar rule, error example.
- `examples/loadbearing.slop` — runnable demo; `tests/` grew from 111 to 123 tests.

**Key takeaways**

- The `Environment` already enforced same-scope redeclaration, so a new declaration keyword
  reused that rule for free — check what the runtime already guarantees before adding checks.
- One `VarDecl` node with a `mutable` flag is cheaper than a parallel AST node; the distinction
  only matters where behavior differs (rebinding and the error message).
- Two kinds of immutability (loadbearing vs clanker/builtin) meant two messages. Reusing one
  generic message would have made `f = 2` claim it was a loadbearing.
- Shadowing an outer `loadbearing` in an inner scope is legal; assigning to it is not. Scope
  lookup decides which of those happens.
- Planning first surfaced the real open questions — message wording, redeclare behavior, doc
  scope — instead of inventing answers mid-implementation.

**中文摘要**

实现了 `loadbearing` 不可变变量：必须有初始值，作用域规则与 `slop` 相同，外层常量可以在内层
被遮蔽，但重新赋值会报 `cannot assign to loadbearing 'X'`，同作用域重复声明沿用原有错误信息。
关键点是复用已有的 `Environment.declare` 重声明检查，用 `VarDecl.mutable` 区分两种声明，
并让 `Binding` 记录类型以区分 loadbearing 与 clanker 的报错文案。

---

## 4.1 — Prompting · 2026-11-17 · +187 XP

```mermaid
flowchart LR
    A["Describe the bug"] --> B["Specify expected behavior"]
    B --> C["Fix and test exact output"]
```

**Remember:** A concrete expected result makes a prompt testable. / 明確的預期結果讓提示可以被驗證。

**What the lesson asked:** make `\t` in `examples/tab.slop` print a real tab instead of the
letter `t`, then prove it with tests.

**What changed:**

- `lexer/scanner.py` — `ESCAPES["t"]` was `"t"`; corrected to `"\t"`.
- `examples/tab.slop` — created the demo program `hallucinate(“name\tscore”)✨`.
- `tests/test_lexer.py` — one test covering all four escapes in a single assertion.

**Key takeaways**

- A hand-written escape table is a map from source characters to output characters; a typo in
  the value looks like valid code and silently emits the wrong character.
- The spec already documented `\t`, so the docs were the source of truth and the code was
  wrong — read the spec before assuming behavior is unspecified.
- Verify byte-level output (`od -c`) when the bug is about invisible characters; eyeballing
  terminal output hides tabs versus spaces.

**中文摘要**

转义表里 `"t": "t"` 写错，导致 `\t` 输出字母 t，改成 `"\t"` 即可。规范本来就写明支持 `\t`，
所以以文档为准。用 `od -c` 确认输出的是真正的制表符，并补充了覆盖四种转义的词法测试。

---

<a id="chapter-3"></a>

## 3.6 — Tool Permissions · 2026-11-17 · +124 XP

```mermaid
flowchart LR
    A["Tool request"] --> B["Broad rule then specific exceptions"]
    B --> C["Last match decides permission"]
```

**Remember:** Permission order is behavior, not decoration. / 權限順序會直接影響行為。

**What the lesson asked:** allow `run_slop` and `bootdev run` while requiring approval for every
other shell command, with the broad rule before the exceptions.

**What changed:**

- `opencode.jsonc` — `permissions` array: `shell *` → `ask`, then `bootdev run *` → `allow`, then
  `run_slop` → `allow`.

**Key takeaways**

- Permission rules are evaluated in order and **the last match wins**, so narrow exceptions must
  come after the broad rule they override.
- A plugin tool's permission action is its `options.permission` or, by default, its tool ID —
  a tool named `run_slop` is allowed with `{ "action": "run_slop" }`.
- A shell pattern ending in ` *` also matches the bare command, so `bootdev run *` covers
  `bootdev run` with no arguments.
- Approvals are per request unless the user picks "always"; saved approvals are project-scoped
  `allow` rules that never override a configured `deny`.

**中文摘要**

权限规则按顺序匹配、最后一条生效，所以先写宽泛的 `shell *` → `ask`，再写 `bootdev run *` 与
`run_slop` 的放行。插件工具的权限动作默认就是工具名。结尾带 ` *` 的模式也能匹配不带参数的命令。

---

## 3.5 — Create a Custom Tool · 2026-11-17 · +249 XP

```mermaid
flowchart LR
    A["Structured input"] --> B["Run SlopLang from project root"]
    B --> C["Return stdout, stderr, exit code"]
```

**Remember:** A reliable tool has a predictable input and output contract. / 穩定工具需要明確的輸入輸出格式。

**What the lesson asked:** build an OpenCode plugin tool that runs a SlopLang file with
Sloperator and returns stdout, stderr, and the exit code as JSON.

**What changed:**

- `.opencode/plugins/run-slop.ts` — `Plugin.define` plus `ctx.tool.transform(editor =>
  editor.add({ ... }))`, with a JSON-schema input of `{ path: string }`.
- `.opencode/package.json` + `bun.lock` — pinned `@opencode/plugin@2.0.3`.
- `.gitignore` — `node_modules/` so installed deps stay out of version control.

**Key takeaways**

- Any `.ts` file under `.opencode/plugins/` loads automatically; published packages need an
  entry in `plugins`.
- `options: { codemode: false }` keeps the tool a normal JSON tool call instead of exposing it
  through Code Mode.
- Run child processes with `cwd` set to `ctx.location.project.directory` so tools behave the
  same no matter where the caller's working directory points.
- Return the same JSON shape for failure and success (here `exitCode: -1` on spawn errors) so
  the model always gets parseable output.
- Verify a plugin outside OpenCode first: import the module in Bun, call `setup` with a stub
  context, and invoke the tool directly.

**中文摘要**

在 `.opencode/plugins/` 下写插件即可自动加载；用 `Plugin.define` + `ctx.tool.transform` 注册
工具，`codemode: false` 让模型直接调用。执行子进程时把 `cwd` 固定为项目根目录，成功和失败
返回相同的 JSON 结构，便于模型解析。先在 Bun 里用桩上下文验证，再交给 OpenCode 实测。
