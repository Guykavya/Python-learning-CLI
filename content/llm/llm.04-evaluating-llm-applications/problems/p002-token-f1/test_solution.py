import pytest

from solution import token_f1


def test_hand_checked():
    assert token_f1("it weighs 2.9 kg", "weighs 2.9 kg") == pytest.approx(2 * 0.75 * 1.0 / 1.75), "Count the overlapping words, then precision = common / words in the answer and recall = common / words in the gold, then F1 = 2PR/(P+R)."
    assert token_f1("a b c d", "a b x y") == pytest.approx(0.5), "precision 2/4 and recall 2/4 give F1 0.5."
    assert token_f1("30 days", "30 days") == 1.0, "Identical answers must score exactly 1.0."
    assert token_f1("30 days", "sixty hours") == 0.0, "Answers with no word in common must score 0.0, not an error."


def test_repeated_words_count_once_per_occurrence():
    assert token_f1("a a a", "a") == pytest.approx(0.5), "common = 1; precision 1/3, recall 1/1: F1 = 2 * (1/3) / (4/3) = 0.5."
    assert token_f1("a a", "a a b") == pytest.approx(2 * 1.0 * (2 / 3) / (1.0 + 2 / 3)), "multiset overlap: both a's match."


def test_the_wrong_number_still_scores_high():
    gold = "You may return unused items in their original packaging within 30 days of delivery."
    wrong = "You may return unused items in their original packaging within 60 days of delivery."
    right_short = "Items can be sent back within 30 days."
    assert token_f1(wrong, gold) > 0.9 > 0.4 > token_f1(right_short, gold), "overlap does not know that one digit changes the answer (the metric's blind spot)."


def test_empty_answers():
    assert token_f1("", "") == 1.0 and token_f1("", "a b") == 0.0 and token_f1("a b", "") == 0.0 and token_f1("!!", "...") == 1.0, "no words on either side: nothing differs."


def test_order_does_not_matter():
    assert token_f1("days 30 within", "within 30 days") == 1.0, "Word order must not matter: compare bags of words, not positions."
