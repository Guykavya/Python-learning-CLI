from solution import split_sentences


def test_the_example():
    assert split_sentences("Dr. Smith checked it. The Aurora 3 weighs 2.9 kg. It costs $189.00 today!") == \
        ["Dr. Smith checked it.", "The Aurora 3 weighs 2.9 kg.", "It costs $189.00 today!"], "Cut only after . ! or ? followed by a space and a new sentence: not after the abbreviation 'Dr.' and not inside 2.9 or $189.00."


def test_decimals_and_money_are_not_cut():
    assert split_sentences("It weighs 2.9 kg and costs $6.95. Next.") == ["It weighs 2.9 kg and costs $6.95.", "Next."], "A dot between digits (2.9, $6.95) is not a sentence end."


def test_abbreviations_are_rejoined():
    assert split_sentences("Pack light gear, e.g. Tents and stoves. Then go.") == ["Pack light gear, e.g. Tents and stoves.", "Then go."], "no cut after 'e.g.'."
    assert split_sentences("Ask Mr. Brown. No. 5 is gone.") == ["Ask Mr. Brown.", "No. 5 is gone."], "rejoin only when the previous piece ends with an abbreviation."


def test_question_and_exclamation_marks_and_starts():
    assert split_sentences("Wait! Really? Yes. 30 days. -5 C is cold.") == ["Wait!", "Really?", "Yes.", "30 days.", "-5 C is cold."], "Cut after ! and ? too; a sentence may start with a digit or a minus sign."


def test_lower_case_after_a_dot_is_not_a_new_sentence():
    assert split_sentences("See p. here for more.") == ["See p. here for more."], "A dot followed by a lower-case word is not a sentence end."


def test_empty_and_whitespace():
    assert split_sentences("") == [] and split_sentences("   \n ") == [], "Empty or whitespace-only text must give an empty list."
    assert split_sentences("  One sentence.  ") == ["One sentence."], "Strip the spaces around each sentence."
