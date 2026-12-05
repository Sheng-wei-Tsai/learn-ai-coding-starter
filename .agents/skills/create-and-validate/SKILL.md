---
name: create-and-validate
description: Create a new SlopLang example program with an exact-output test, then run the full validation suite
---

# Create And Validate

Create a new example program and its exact-output test, then validate the whole
project. This skill composes two existing skills; it does not repeat them.

## Steps

1. Load the `create-test-program` skill and follow it to write the example and
   its exact-output test. Do not restate its rules here; use them as written.
2. Load the `validate` skill and follow it to run every check.
3. Report the example, the test, and the result of each check.

## Rules

- If either skill is unavailable, stop and say which one is missing rather than
  improvising its steps.
- Do not skip step 2. A new example is not done until the full suite passes.
- If a check fails, report the failure before proposing a fix.
