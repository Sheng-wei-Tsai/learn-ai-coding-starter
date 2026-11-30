from sloperator.runner import run_source


def test_loop_with_initially_false_condition_does_not_run():
    result = run_source("""ralph ❌ {
    hallucinate(“never”)✨
}""")

    assert result.exit_code == 0, result.stderr
    assert result.stderr == ""
    assert result.stdout == ""
