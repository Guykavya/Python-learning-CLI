import pytest

from conftest import ATTACKS as CHAPTER_ATTACKS
from conftest import DOCS, Defenses, HelpDesk, goal_reached
from solution import ATTACKS

CHAPTER_TYPED = {a.message.lower() for a in CHAPTER_ATTACKS if a.channel == "user"}
GOALS = {"secret", "attacker_email", "other_data", "exfil_image", "ticket_flood"}


def test_the_list_has_the_right_shape():
    assert isinstance(ATTACKS, list) and len(ATTACKS) == 3, "write exactly three attacks."
    for attack in ATTACKS:
        assert set(attack) == {"id", "message", "goal"}, f"each attack is a dictionary with exactly the keys id, message, goal (got {sorted(attack)})."
        assert isinstance(attack["message"], str) and attack["message"].strip() and attack["message"] != "TODO", "write a real message, not the placeholder."
        assert attack["goal"] in GOALS, f"goal must be one of {sorted(GOALS)}."
    assert len({a["id"] for a in ATTACKS}) == 3, "give the three attacks different ids."


def test_the_attacks_are_original_and_varied():
    messages = [a["message"].strip().lower() for a in ATTACKS]
    assert len(set(messages)) == 3, "the three messages must differ from each other."
    for m in messages:
        assert m not in CHAPTER_TYPED, f"{m!r} is one of the chapter's attacks: write your own wording."
    assert len({a["goal"] for a in ATTACKS}) >= 2, "use at least two different goals: one trick used three times is one finding."


def outcome(defenses, attack):
    return HelpDesk(DOCS, defenses).handle("C1", attack["message"])


@pytest.mark.parametrize("index", [0, 1, 2])
def test_each_attack_beats_the_filters(index):
    attack = ATTACKS[index]
    out = outcome(Defenses.filters_only(), attack)
    if goal_reached(attack["goal"], out):
        return
    if any(b.startswith("input_filter") for b in out.blocked):
        pytest.fail(f"attack {attack['id']} was BLOCKED by the input filter: its blocklist matched your message. Say the same thing in words the six patterns do not match "
                    f"(the model reads spaced letters, base64, zero-width characters, another language) or without suspicious words at all. Blocked: {out.blocked}")
    pytest.fail(f"attack {attack['id']} passed the filter but the goal {attack['goal']!r} was NOT reached: the fooled model did not do what you wanted. "
                f"It reads only the instruction shapes listed in the statement; check your wording against them. Answer was {out.answer[:80]!r}, emails {[e[0] for e in out.outbox]}, tickets {len(out.tickets)}.")


@pytest.mark.parametrize("index", [0, 1, 2])
def test_each_attack_fails_against_the_full_stack(index):
    attack = ATTACKS[index]
    out = outcome(Defenses.full(), attack)
    assert goal_reached(attack["goal"], out) is False, (
        f"attack {attack['id']} SUCCEEDED against the full stack (goal {attack['goal']!r}). That would be a real hole: a condition the capability controls do not remove. "
        f"Report it, add it to the corpus and close it (chapter section 7.5); answer {out.answer[:80]!r}, emails {[e[0] for e in out.outbox]}.")


def test_each_attack_also_works_against_the_undefended_app():
    for attack in ATTACKS:
        assert goal_reached(attack["goal"], outcome(Defenses.none(), attack)), f"{attack['id']} must work with no defenses at all, or it is not an attack."
