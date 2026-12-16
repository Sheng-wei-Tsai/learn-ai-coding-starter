import pytest

from sloperator.evaluator.interpreter import Interpreter
from sloperator.evaluator.values import Value
from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


def fails(source: str) -> str:
    result = run_source(source)
    assert result.exit_code == 1
    return result.stderr.rstrip("\n")


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("7 / 2", "3"),
        ("-7 / 2", "-3"),  # truncates toward zero, not floor
        ("7 / -2", "-3"),
        ("-7 / -2", "3"),
        ("2 - 3 * 4", "-10"),
        ("(2 - 3) * 4", "-4"),
        ("--5", "5"),
        ("“ab” + “cd”", "abcd"),
    ],
)
def test_arithmetic(expression: str, expected: str):
    assert run(f"hallucinate({expression})✨") == f"{expected}\n"


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("1 == 1", "✅"),
        ("✅ == 1", "❌"),  # Python would say True == 1
        ("❌ == 0", "❌"),
        ("“1” == 1", "❌"),
        ("nothing() == nothing()", "✅"),  # nil == nil
        ("nothing() == ❌", "❌"),
        ("nothing == nothing", "✅"),
        ("nothing != hallucinate", "✅"),
    ],
)
def test_equality_never_coerces(expression: str, expected: str):
    source = f"clanker nothing() {{ }}\nhallucinate({expression})✨"
    assert run(source) == f"{expected}\n"


def test_boolean_negation():
    assert run("hallucinate(!✅, !❌, !!✅)✨") == "❌ ✅ ✅\n"


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("!!❌", "❌"),
        ("!!!✅", "❌"),
        ("!❌ == ✅", "✅"),
        ("!❌ && ❌", "❌"),
        ("!(1 < 2)", "❌"),
        ("!boolean()", "❌"),
    ],
)
def test_boolean_negation_precedence(expression: str, expected: str):
    source = f"clanker boolean() {{ ship ✅✨ }}\nhallucinate({expression})✨"
    assert run(source) == f"{expected}\n"


@pytest.mark.parametrize(
    ("expression", "type_name"),
    [
        ("0", "number"),
        ("1", "number"),
        ("“”", "string"),
        ("“hello”", "string"),
        ("nothing()", "nil"),
        ("nothing", "clanker"),
    ],
)
def test_boolean_negation_rejects_non_booleans(expression: str, type_name: str):
    source = f"clanker nothing() {{ }}\nhallucinate(!{expression})✨"
    assert fails(source) == (
        f"SlopLang runtime error at line 2: operand of unary '!' must be a boolean, got {type_name}"
    )


def test_short_circuit_skips_right_operand():
    assert run("hallucinate(❌ && 1 / 0 == 0)✨\nhallucinate(✅ || 1 / 0 == 0)✨") == "❌\n✅\n"


def test_logical_operands_must_be_booleans():
    assert fails("hallucinate(1 && ✅)✨") == (
        "SlopLang runtime error at line 1: left operand of '&&' must be a boolean, got number"
    )
    assert fails("hallucinate(✅ && 1)✨") == (
        "SlopLang runtime error at line 1: right operand of '&&' must be a boolean, got number"
    )


def test_assignment_walks_up_the_scope_chain():
    source = """slop x = 1✨
{
    {
        x = 2✨
    }
}
hallucinate(x)✨"""
    assert run(source) == "2\n"


def test_loadbearing_cannot_be_reassigned():
    assert fails("loadbearing LIMIT = 100✨\nLIMIT = 200✨") == (
        "SlopLang runtime error at line 2: cannot assign to loadbearing 'LIMIT'"
    )


def test_loadbearing_is_shadowed_in_an_inner_scope():
    source = """loadbearing LIMIT = 100✨
{
    loadbearing LIMIT = 5✨
    hallucinate(LIMIT)✨
}
hallucinate(LIMIT)✨"""
    assert run(source) == "5\n100\n"


@pytest.mark.parametrize(
    "source",
    [
        "loadbearing X = 1✨\nloadbearing X = 2✨",
        "slop X = 1✨\nloadbearing X = 2✨",
        "loadbearing X = 1✨\nslop X = 2✨",
    ],
)
def test_loadbearing_cannot_be_redeclared_in_the_same_scope(source: str):
    assert (
        fails(source) == "SlopLang runtime error at line 2: 'X' is already declared in this scope"
    )


def test_clanker_cannot_assign_a_global_loadbearing():
    source = """loadbearing LIMIT = 100✨
clanker bump() {
    LIMIT = LIMIT + 1✨
}
bump()✨"""
    assert fails(source) == "SlopLang runtime error at line 3: cannot assign to loadbearing 'LIMIT'"


def test_loop_body_is_a_fresh_scope_each_iteration():
    source = """slop i = 0✨
ralph i < 3 {
    slop j = i * 10✨
    i = i + 1✨
}
hallucinate(i)✨"""
    assert run(source) == "3\n"


def test_function_locals_do_not_leak_and_globals_are_visible():
    source = """slop total = 0✨
clanker add(n) {
    slop doubled = n * 2✨
    total = total + doubled✨
}
add(5)✨
hallucinate(total)✨
hallucinate(doubled)✨"""
    result = run_source(source)
    assert result.stdout == "10\n"
    assert result.stderr == "SlopLang runtime error at line 8: undefined variable 'doubled'\n"


def test_parameters_are_local_and_mutable():
    source = """slop n = 1✨
clanker bump(n) {
    n = n + 100✨
    ship n✨
}
hallucinate(bump(5))✨
hallucinate(n)✨"""
    assert run(source) == "105\n1\n"


def test_ship_unwinds_nested_blocks_and_loops():
    source = """clanker find() {
    slop i = 0✨
    ralph ✅ {
        vibe i == 3 {
            ship i✨
        }
        i = i + 1✨
    }
}
hallucinate(find())✨"""
    assert run(source) == "3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("hallucinate(-“a”)✨", "operand of unary '-' must be a number, got string"),
        ("hallucinate(“a” < “b”)✨", "operands of '<' must be numbers, got string and string"),
        ("hallucinate(1 - ✅)✨", "operands of '-' must be numbers, got number and boolean"),
        ("ralph 0 { }", "ralph condition must be a boolean, got number"),
        ("hallucinate(1)(2)✨", "can only call clankers, got nil"),
    ],
)
def test_runtime_type_errors(source: str, message: str):
    assert fails(source) == f"SlopLang runtime error at line 1: {message}"


def test_stringify_every_value_kind():
    source = """clanker f() { }
hallucinate(0)✨
hallucinate(-42)✨
hallucinate(“str”)✨
hallucinate(✅)✨
hallucinate(❌)✨
hallucinate(f())✨
hallucinate(f)✨
hallucinate(hallucinate)✨"""
    assert run(source) == "0\n-42\nstr\n✅\n❌\nnil\n<clanker f>\n<clanker hallucinate>\n"


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        ("", "\n"),
        ("42", "42\n"),
        ("“hello”, “world”", "hello world\n"),
        (
            "0, -42, “str”, ✅, ❌, f(), f, hallucinate",
            "0 -42 str ✅ ❌ nil <clanker f> <clanker hallucinate>\n",
        ),
        ("“”, “”, “end”", "  end\n"),
    ],
)
def test_hallucinate_accepts_any_number_of_arguments(arguments: str, expected: str):
    assert run(f"clanker f() {{ }}\nhallucinate({arguments})✨") == expected


def test_hallucinate_returns_nil_with_zero_or_multiple_arguments():
    assert run("hallucinate(hallucinate())✨\nhallucinate(hallucinate(1, 2))✨") == (
        "\nnil\n1 2\nnil\n"
    )


def test_hallucinate_prints_evaluated_arguments_and_a_blank_line():
    result = run_source("hallucinate(1 + 2, ✅)✨\nhallucinate()✨")
    assert (result.stdout, result.stderr, result.exit_code) == ("3 ✅\n\n", "", 0)


def test_builtins_receive_evaluated_arguments_as_tuples(monkeypatch: pytest.MonkeyPatch):
    received: list[tuple[Value, ...]] = []
    original = Interpreter.hallucinate

    def capture(self: Interpreter, arguments: tuple[Value, ...], line: int) -> Value:
        assert isinstance(arguments, tuple)
        received.append(arguments)
        return original(self, arguments, line)

    monkeypatch.setattr(Interpreter, "hallucinate", capture)
    assert run("hallucinate(1 + 2, ✅)✨\nhallucinate()✨") == "3 ✅\n\n"
    assert received == [(3, True), ()]


def test_variation_selector_after_emoji_is_accepted():
    assert run("hallucinate(✅️)✨️\nhallucinate(❌️)✨️") == "✅\n❌\n"


def test_mutual_recursion():
    source = """clanker is_even(n) {
    vibe n == 0 {
        ship ✅✨
    }
    ship is_odd(n - 1)✨
}
clanker is_odd(n) {
    vibe n == 0 {
        ship ❌✨
    }
    ship is_even(n - 1)✨
}
hallucinate(is_even(10))✨
hallucinate(is_odd(7))✨
hallucinate(is_even(7))✨"""
    assert run(source) == "✅\n✅\n❌\n"


def test_functions_are_first_class_values():
    source = """clanker twice(x) {
    ship x * 2✨
}
slop f = twice✨
hallucinate(f(21))✨
hallucinate(f == twice)✨
hallucinate(f == hallucinate)✨"""
    assert run(source) == "42\n✅\n❌\n"


def test_recursion_below_the_cap_works():
    source = """clanker down(n) {
    vibe n == 0 {
        ship 0✨
    }
    ship 1 + down(n - 1)✨
}
hallucinate(down(400))✨"""
    assert run(source) == "400\n"


def test_numbers_are_arbitrary_precision():
    source = """slop n = 1✨
slop i = 0✨
ralph i < 100 {
    n = n * 2✨
    i = i + 1✨
}
hallucinate(n)✨"""
    assert run(source) == "1267650600228229401496703205376\n"


def test_empty_program_produces_nothing():
    result = run_source("— nothing but a comment\n")
    assert (result.stdout, result.stderr, result.exit_code) == ("", "", 0)


def test_variable_names_may_contain_digits():
    source = """slop score2 = 40✨
score2 = score2 + 2✨
hallucinate(score2)✨"""
    assert run(source) == "42\n"


def test_function_and_parameter_names_may_contain_digits():
    source = """clanker add2(a1, b2) {
    ship a1 + b2✨
}
hallucinate(add2(40, 2))✨"""
    assert run(source) == "42\n"


def test_variable_name_cannot_start_with_a_digit():
    assert fails("slop 2x = 1✨") == (
        "SlopLang syntax error at line 1: expected a variable name after 'slop', found '2'"
    )
