# CH8: Feedback Loops

[← Study guides](README.md) · [Lesson log](../README.md)

> Give the agent a dashboard, not just a destination: fast, precise checks let it
> steer toward the goal without asking you at every turn.

## The mental model

A thermostat measures the temperature after changing the heat. Coding agents need
the same closed loop: **attempt → check → inspect → repeat**. Without checks,
an agent can build more work on an incorrect assumption.

Good feedback catches bad changes early and explains exactly what failed.
Automation makes that feedback repeatable for both humans and agents.

## Command cheat sheet

Run these from the project root:

- Behavior: `uv run pytest -q`.
- Formatting: `uv run ruff format --check`.
- Fix formatting: `uv run ruff format`, then repeat the format check.
- Lint: `uv run ruff check`.
- Types: `uv run ty check`.
- Submit this lesson: `bootdev run -s 0b48f8c5-bff1-459f-8b47-1aa87ba3f65f`.
  Only submit when requested; `-s` records the result.

Tests check behavior, formatters check layout, linters flag suspicious patterns,
and type checkers check type consistency. Compilers are another useful check in
compiled projects. None alone proves the whole task is correct.

## Lesson 8.1: boolean not

`hallucinate(!✅, !❌, !!✅)✨` must print `❌ ✅ ✅`.
Unary `!` accepts only booleans; numbers and strings must produce a SlopLang
runtime error, not a Python traceback or a truthiness conversion.

The lexer and parser already recognized `!`. The missing behavior was in
`sloperator/evaluator/interpreter.py`. Tests now cover exact output, repeated
negation, precedence, and invalid operand types. `docs/spec.md` records the contract.

## Pitfalls from this run

- **Stopping after a failed check:** inspect the diagnostic, fix it, and rerun.
  Ruff requested a formatting change; applying the formatter was not enough
  until the repeated check passed.
- **Guessing diagnostic vocabulary:** the runtime calls function values
  `clanker`, not `function`. Tests should match the actual language contract.
- **Confusing code failures with environment failures:** the pytest launcher
  referenced the project's old directory after a move. Reinstalling pytest with
  `uv sync --group dev --reinstall-package pytest` repaired it.
- **Using a different command as proof:** `python -m pytest` worked while
  `uv run pytest -q` failed. Verify the command the submission actually uses.
- **Assuming a local commit is published:** confirm the push succeeds before
  saying the notes are on GitHub.

## Lesson 8.2: static typing

Static analysis is a feedback loop that runs **before execution**:

```mermaid
flowchart LR
    A["Edit interface"] --> B["Type checker reports mismatches"]
    B --> C["Fix callers and callbacks"]
    C --> D["Tests confirm behavior"]
```

It can flag incorrect arguments, return types, nonexistent fields, and downstream
contract violations. For an agent, finding these early prevents a wrong assumption
from spreading and consuming more time and tokens.

In this repo, changing `Builtin.call` to accept `tuple[Value, ...]` produced two
type errors. Those diagnostics identified the callback annotation and the place
where the interpreter passed a list. After fixing both, tests confirmed that
evaluated values and printed output were unchanged.

**Remember:** Static checks enforce contracts; runtime tests verify behavior.
Python annotations need a checker such as `ty`; they do not enforce tuple arguments
at runtime by themselves.

## Lesson 8.3: automatic formatting

Make formatting part of the default workflow rather than a request to remember:

```mermaid
flowchart LR
    A["Finish logic edits"] --> B["Format once"]
    B --> C["Check formatting"]
    C --> D["Verify behavior with tests"]
```

`uv run ruff format` writes formatting changes.
`uv run ruff format --check` reports whether formatting is already clean.
Neither proves that the program works. Run formatting as a final cleanup step,
after the logic changes are finished, instead of repeatedly during implementation.

Strict formatting saves tokens otherwise spent choosing indentation, commas, and
line lengths, and keeps agent output consistent. The lesson's examples are `oxfmt`
for JavaScript/TypeScript and other formats, `ruff` for Python, and `gofmt` for Go.
If the agent skips formatting, steer its default workflow with `AGENTS.md`.

The exercise added three string-concatenation tests: empty strings on the left
and right preserve the other string, and Unicode plus emoji joins correctly.
The agent ran the formatter after editing without a second reminder.

**Remember:** Automate style decisions; spend review attention on behavior.

## Lesson 8.4: tests before fixes

```mermaid
flowchart LR
    A["Expected behavior"] --> B["Failing test"]
    B --> C["Small implementation fix"]
    C --> D["Passing test and full suite"]
```

The test for `ralph ❌` expected no output but initially received `never` plus a
newline. Seeing that failure before touching the interpreter established that
the regression test actually detected the bug.

The interpreter ran the body once before checking the condition. Removing that
unconditional execution fixed the cause, including any unwanted side effects,
not merely the printed symptom. No language-spec change was needed.

**Remember:** First prove the bug with a test; then prove the fix with the same test.
Check exact output as well as stderr and exit status.

Linters and type checkers examine structural properties. Tests verify expected
behavior. Use both:

- **Unit tests:** fast, local correctness checks.
- **Integration tests:** realistic behavior across interacting components.

This runner-level regression covers lexing, parsing, and interpretation together.
If fixes keep causing other failures, examine coverage and feedback speed.
An agent that can quickly rerun `pytest` or `go test ./...` has a better chance
of catching and correcting regressions before building on them.

## Retention plan

- **Day 1:** explain the four-step loop without looking.
- **Day 3:** name what each validation command can and cannot detect.
- **Day 7:** make a small, deliberate mistake on a disposable branch; predict
  which check will catch it, run that check, fix it, and rerun.

## Self-test

<details><summary>What makes a feedback loop useful?</summary>
Fast, accurate, automated checks that catch mistakes early and report precise
failures the agent can act on.
</details>

<details><summary>Ruff reformatted a file. Are you done?</summary>
No. Rerun the formatting check and any relevant validation.
</details>

<details><summary>Tests pass through Python, but the CLI cannot spawn pytest. What next?</summary>
Inspect the executable and environment rather than changing language behavior.
In this run, the launcher contained a stale interpreter path.
</details>

<details><summary>Why test invalid operands as well as the happy path?</summary>
To enforce boolean-only behavior and prevent accidental truthiness conversions.
</details>

## 中文摘要

快速回饋迴圈讓 agent 不必每一步都等待人類指導：修改、執行檢查、閱讀結果、再修正。
好的檢查要及早抓錯，並提供可採取行動的明確訊息。測試、格式器、lint 與型別檢查各有用途，
不能互相取代。本課實作布林 `!`，也示範了格式修正與虛擬環境啟動器修復。
確認實際提交指令成功，並確認 push 成功，才算完成。

**Mnemonic:** Change → Check → Correct → Confirm.
