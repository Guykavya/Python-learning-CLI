from solution import EvalCase, drop_duplicates_of, near_duplicates


def c(i, q, a=True, d="doc", p="x", **kw):
    return EvalCase(i, q, a, d if a else None, p if a else None, **kw)


def test_jaccard_scores_are_hand_checked():
    cases = [c("a", "How much does the Aurora 3 tent weigh?"), c("b", "How much does the Aurora 3 weigh?"), c("c", "What is the waterproof rating of the Summit 4?")]
    assert near_duplicates(cases) == [("a", "b", 0.88)], "7 shared words out of 8 distinct: 0.875 rounds to 0.88; the third question shares almost nothing."
    assert near_duplicates(cases, threshold=0.95) == [], "A high threshold must report no pair: only pairs with similarity at or above the threshold are returned."
    assert near_duplicates(cases, threshold=0.0)[0] == ("a", "b", 0.88) and len(near_duplicates(cases, threshold=0.0)) == 3, "With threshold 0.0 every pair is reported, best match first in list order, with the score rounded to 2 decimals."


def test_case_and_punctuation_do_not_matter():
    pairs = near_duplicates([c("a", "Do gift cards expire?"), c("b", "do GIFT cards expire")])
    assert pairs == [("a", "b", 1.0)], "Case and punctuation must not matter: compare the sets of lower-case words."


def test_pairs_are_reported_once_in_list_order():
    cases = [c(str(i), "same words here?") for i in range(3)]
    assert near_duplicates(cases) == [("0", "1", 1.0), ("0", "2", 1.0), ("1", "2", 1.0)], "Report each pair once (i before j), in list order."


def test_empty_questions_do_not_crash():
    assert near_duplicates([c("a", "?"), c("b", "!!")], threshold=0.5) == [], "no words on either side: similarity 0, below the threshold."


def test_drop_duplicates_of_hand_cases():
    hand = [c("h1", "How long is the warranty on tents?", d="warranty", p="5-year"), c("h2", "Do you sell ropes?", a=False)]
    syn = [c("s1", "What is the warranty period of tents?", d="warranty", p="5-year"),
           c("s2", "How much does the Aurora 3 weigh?", d="aurora", p="2.9 kg"),
           c("s3", "What colour is the Aurora 3?", a=False)]
    kept, removed = drop_duplicates_of(hand, syn)
    assert [x.id for x in kept] == ["s2", "s3"] and [x.id for x in removed] == ["s1"], "s1 asks for the same fact as h1 (same gold doc and phrase): drop it. Unanswerable synthetic cases stay."
    assert drop_duplicates_of([], syn) == (syn, []), "With no hand cases nothing can be a duplicate: return all synthetic cases kept and none removed."
