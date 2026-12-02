from solution import Row, choose, dominates, pareto_front

A = Row("fp32", 4400, 0.98, 0.60, 0.90)
B = Row("int8", 1100, 0.98, 0.70, 0.80)
C = Row("pruned", 4400, 0.97, 0.60, 0.90)
D = Row("small", 16, 0.96, 0.20, 0.25)
ROWS = [A, B, C, D]


def names(rows):
    return [r.name for r in rows]


def test_dominates_needs_no_worse_everywhere_and_better_somewhere():
    assert dominates(A, C), "fp32 has the same size and speed as pruned but a higher accuracy: it dominates."
    assert not dominates(C, A), "pruned is worse in accuracy and better nowhere: it does not dominate fp32."
    assert not dominates(A, B), "fp32 is bigger than int8, so it cannot dominate it."
    assert not dominates(B, A), "int8 is smaller but slower (0.70 > 0.60): it does not dominate fp32 either."


def test_equal_rows_do_not_dominate_each_other():
    twin = Row("twin", 4400, 0.98, 0.60, 0.90)
    assert not dominates(A, twin) and not dominates(twin, A), "Strictly better on at least one metric is required: identical rows are not dominated."
    assert names(pareto_front([A, twin])) == ["fp32", "twin"], "Both equal rows stay on the front."


def test_a_row_does_not_dominate_itself():
    assert not dominates(A, A), "A row is never strictly better than itself."


def test_front_without_tolerance():
    assert names(pareto_front(ROWS)) == ["fp32", "int8", "small"], "pruned is dominated by fp32; the others each win on something (accuracy, size, speed)."


def test_front_with_an_accuracy_tolerance():
    assert names(pareto_front(ROWS, acc_tol=0.03)) == ["small"], "With a tolerance of 0.03 'small' (0.96) counts as accurate enough as 0.98 and 0.97, and it is smaller and faster: it dominates all."
    assert names(pareto_front(ROWS, acc_tol=0.005)) == ["fp32", "int8", "small"], "A tiny tolerance (0.005) changes nothing here: 0.98 is still clearly better than 0.97, so pruned stays dominated."


def test_front_keeps_the_original_order_and_does_not_modify_the_input():
    rows = [D, C, B, A]
    front = pareto_front(rows)
    assert names(front) == ["small", "int8", "fp32"], "Keep the order of the input list."
    assert names(rows) == ["small", "pruned", "int8", "fp32"], "Do not sort or modify the input list."


def test_choose_the_smallest_file_that_meets_the_constraints():
    assert choose(ROWS, min_acc=0.97).name == "int8", "Rows with acc >= 0.97 are fp32, int8, pruned; the smallest file among them is int8 (1100 KB)."
    assert choose(ROWS, min_acc=0.90).name == "small", "Everything qualifies: the smallest file wins."
    assert choose(ROWS, min_acc=0.98, max_p95_ms=0.85).name == "int8", "fp32's p95 (0.90) is over the limit 0.85; int8's is 0.80."


def test_choose_returns_none_when_nothing_fits():
    assert choose(ROWS, min_acc=0.97, max_size_kb=1000) is None, "No row is both accurate enough and below 1000 KB: return None, not an exception."
    assert choose([], min_acc=0.5) is None, "An empty list has no choice."
    assert choose(ROWS, min_acc=0.99) is None, "Nobody reaches 0.99."


def test_choose_breaks_size_ties_by_p95():
    slow = Row("slow", 500, 0.9, 1.0, 3.0)
    fast = Row("fast", 500, 0.9, 1.0, 1.5)
    assert choose([slow, fast], min_acc=0.9).name == "fast", "Same size: the lower p95 wins."
    assert choose([fast, slow], min_acc=0.9).name == "fast", "The order of the list must not matter."
