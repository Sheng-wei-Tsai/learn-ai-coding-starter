---
name: create-test-program
description: Add a runnable example program and an exact-output test for a SlopLang language feature
---

# Create Test Program

Given a language feature, add a small example program that demonstrates it and a
test that pins its exact output.

## Steps

1. Read `docs/spec.md` and find the section that defines the feature. Use the
   spec's wording and examples as the source of truth; do not invent behavior.
2. Write `examples/<feature>.slop`:
   - Start with a one-line `—` comment naming the feature.
   - Keep it short: a handful of statements that each show one aspect.
   - Use real SlopLang syntax: `✨` terminators, `“ ”` strings, `✅`/`❌` booleans.
   - Prefer `hallucinate(...)✨` so every line produces visible output.
3. Run it to capture the real output:
   `uv run sloperator.py examples/<feature>.slop`
4. Add a test to `tests/test_example_outputs.py` that asserts the exact stdout:

   ```python
   def test_<feature>_output():
       source = (EXAMPLES / "<feature>.slop").read_text(encoding="utf-8")
       result = run_source(source)

       assert result.exit_code == 0, result.stderr
       assert result.stderr == ""
       assert result.stdout == "<exact expected output>"
   ```

   `run_source()` takes source **text**, not a path. Read the file first.

5. Run `uv run pytest -q tests/test_example_outputs.py` and confirm it passes.

## Rules

- Assert the **exact** stdout, including trailing newlines. Do not use `in` or
  substring checks.
- Never guess the expected output. Run the program and copy what it prints.
- If the feature is not in `docs/spec.md`, stop and report that the spec needs
  updating first.
- `tests/test_examples.py` already checks that every example runs cleanly; this
  skill adds the exact-output assertion on top.
