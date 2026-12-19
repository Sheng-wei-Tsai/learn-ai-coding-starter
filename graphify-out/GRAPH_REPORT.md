# Graph Report - learn-ai-coding-starter  (2026-11-28)

## Corpus Check
- 26 files · ~18,806 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 215 nodes · 547 edges · 10 communities detected
- Extraction: 72% EXTRACTED · 28% INFERRED · 0% AMBIGUOUS · INFERRED: 155 edges (avg confidence: 0.67)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]

## God Nodes (most connected - your core abstractions)
1. `Parser` - 52 edges
2. `Interpreter` - 36 edges
3. `ShipSignal` - 25 edges
4. `run()` - 21 edges
5. `run_source()` - 16 edges
6. `SlopRuntimeError` - 16 edges
7. `Scanner` - 14 edges
8. `Environment` - 12 edges
9. `Stmt` - 12 edges
10. `Expr` - 11 edges

## Surprising Connections (you probably didn't know these)
- `run_source()` --calls--> `test_unterminated_string_at_trailing_backslash_surfaces_through_runner()`  [INFERRED]
  sloperator/runner.py → tests/test_lexer_regression.py
- `run_program()` --calls--> `run()`  [INFERRED]
  sloperator/runner.py → tests/test_evaluator.py
- `run_source()` --calls--> `test_error_message()`  [INFERRED]
  sloperator/runner.py → tests/test_errors.py
- `run_source()` --calls--> `test_output_before_error_is_kept()`  [INFERRED]
  sloperator/runner.py → tests/test_errors.py
- `run_source()` --calls--> `test_python_recursion_limit_is_reported_as_stack_overflow()`  [INFERRED]
  sloperator/runner.py → tests/test_errors.py

## Communities

### Community 0 - "Community 0"
Cohesion: 0.2
Nodes (4): Binary, parse(), Parser, SlopSyntaxError

### Community 1 - "Community 1"
Cohesion: 0.19
Nodes (22): Interpreter, ShipSignal, Builtin, SlopFunction, stringify(), values_equal(), Assign, Block (+14 more)

### Community 2 - "Community 2"
Cohesion: 0.1
Nodes (19): main(), check_program(), raise_recursion_limit(), Tokenize and parse without executing; returns the first error, if any., run_program(), run_source(), RunResult, test_comparison_binds_more_tightly_than_equality() (+11 more)

### Community 3 - "Community 3"
Cohesion: 0.17
Nodes (6): Binding, Environment, is_number(), truncating_divide(), type_name(), SlopRuntimeError

### Community 4 - "Community 4"
Cohesion: 0.16
Nodes (23): fails(), run(), test_arithmetic(), test_assignment_walks_up_the_scope_chain(), test_clanker_cannot_assign_a_global_loadbearing(), test_equality_never_coerces(), test_functions_are_first_class_values(), test_hallucinate_accepts_any_number_of_arguments() (+15 more)

### Community 5 - "Community 5"
Cohesion: 0.22
Nodes (8): Exception, is_digit(), is_identifier_char(), is_identifier_start(), Scanner, tokenize(), LexicalError, SlopError

### Community 6 - "Community 6"
Cohesion: 0.22
Nodes (12): test_unterminated_string_at_trailing_backslash_reports_lexical_error(), test_unterminated_string_at_trailing_backslash_surfaces_through_runner(), test_hallucinate_is_an_identifier_not_a_keyword(), test_keywords_operators_and_emoji(), test_lexical_errors(), test_loadbearing_is_a_keyword(), test_number_literal_is_an_int(), test_string_escapes_become_their_characters() (+4 more)

### Community 7 - "Community 7"
Cohesion: 0.29
Nodes (12): only_expression(), parse_source(), test_assignment_is_a_statement(), test_assignment_is_not_an_expression(), test_calls_chain(), test_control_flow_shapes(), test_function_declaration(), test_grouping_overrides_precedence() (+4 more)

### Community 8 - "Community 8"
Cohesion: 0.42
Nodes (8): run_cli(), test_check_flag_accepts_a_valid_file(), test_check_flag_ignores_runtime_errors(), test_check_flag_reports_syntax_errors_without_running(), test_check_flag_requires_a_file(), test_error_goes_to_stderr_after_earlier_output(), test_missing_file_and_usage(), test_runs_a_file()

### Community 9 - "Community 9"
Cohesion: 0.29
Nodes (4): BaseHTTPRequestHandler, Handler, A tiny web playground: POST source to /run, get stdout, stderr, and an exit code, run_slop()

## Knowledge Gaps
- **2 isolated node(s):** `A tiny web playground: POST source to /run, get stdout, stderr, and an exit code`, `Every program in examples/ must run without errors.`
  These have ≤1 connection - possible missing edges or undocumented components.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `run_program()` connect `Community 2` to `Community 1`, `Community 4`, `Community 6`?**
  _High betweenness centrality (0.426) - this node is a cross-community bridge._
- **Why does `Interpreter` connect `Community 1` to `Community 0`, `Community 2`, `Community 3`?**
  _High betweenness centrality (0.305) - this node is a cross-community bridge._
- **Why does `run()` connect `Community 4` to `Community 8`, `Community 9`, `Community 2`?**
  _High betweenness centrality (0.261) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `Parser` (e.g. with `SlopSyntaxError` and `Assign`) actually correct?**
  _`Parser` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Are the 22 inferred relationships involving `Interpreter` (e.g. with `SlopRuntimeError` and `Environment`) actually correct?**
  _`Interpreter` has 22 INFERRED edges - model-reasoned connections that need verification._
- **Are the 21 inferred relationships involving `ShipSignal` (e.g. with `SlopRuntimeError` and `Environment`) actually correct?**
  _`ShipSignal` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `run()` (e.g. with `run_program()` and `run_slop()`) actually correct?**
  _`run()` has 4 INFERRED edges - model-reasoned connections that need verification._