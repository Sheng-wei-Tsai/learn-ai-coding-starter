from sloperator.runner import run_source


def test_comparison_binds_more_tightly_than_equality():
    # `1 < 2 == ✅` parses as `1 < (2 == ✅)`, so the comparison sees a boolean.
    result = run_source("hallucinate(1 < 2 == ✅)✨")

    assert result.exit_code == 1
    assert result.stdout == ""
    assert result.stderr == (
        "SlopLang runtime error at line 1: "
        "operands of '<' must be numbers, got number and boolean\n"
    )


def test_equality_of_comparison_result():
    result = run_source("hallucinate((1 < 2) == ✅)✨")

    assert result.exit_code == 0, result.stderr
    assert result.stderr == ""
    assert result.stdout == "✅\n"
