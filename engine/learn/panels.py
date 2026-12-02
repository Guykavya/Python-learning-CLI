"""Full-screen reviews list and flashcard study (optional Textual extra `[tui]`).

Like the other screens they only choose and show. `cli.cmd_review` and `cli.cmd_cards` read the data
(`cli._review_rows`, `cli._card_rows`) and hand it in as plain values; the review screen returns the
problem id to start, the card screen calls back to export. Scoring and review dates stay in `cli.py`.
"""

from __future__ import annotations

import random
from collections.abc import Callable

from rich.console import Group
from rich.markdown import Markdown
from rich.rule import Rule
from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Footer, Header, OptionList, Static
from textual.widgets.option_list import Option


class ReviewApp(App["str | None"]):
    """Reviews due now (Enter starts one from a blank file) and the ones coming up this week."""

    TITLE = "learn"
    CSS = """
    #summary { padding: 1 2; }
    #list { margin: 0 2; }
    """
    BINDINGS = [Binding("q,escape", "quit_app", "Back")]

    def __init__(self, due: list[dict], upcoming: list[dict]) -> None:
        super().__init__()
        self.due = due
        self.upcoming = upcoming

    def compose(self) -> ComposeResult:
        yield Header()
        if self.due:
            note = f"{len(self.due)} review(s) due now. Enter starts the highlighted one from a blank file."
        else:
            note = "Nothing is due right now."
        if self.upcoming:
            note += f"  {len(self.upcoming)} more coming up this week (greyed out)."
        yield Static(note, id="summary")
        options = [Option(f"{r['id']:<16} {r['title']:<42} due {r['due']}", id=r["id"]) for r in self.due]
        options += [Option(Text(f"{r['id']:<16} {r['title']:<42} due {r['due']}", style="dim"), id="soon:" + r["id"])
                    for r in self.upcoming]
        yield OptionList(*options, id="list")
        yield Footer()

    def on_mount(self) -> None:
        self.sub_title = "reviews"
        menu = self.query_one("#list", OptionList)
        menu.focus()
        if menu.option_count:
            menu.highlighted = 0

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        key = event.option.id or ""
        if key.startswith("soon:"):
            self.notify("Not due yet. It comes back on its due date.", timeout=4)
        else:
            self.exit(key)

    def action_quit_app(self) -> None:
        self.exit(None)


class CardsApp(App[None]):
    """Study the chapters' question-and-answer boxes: read the question, press space, check yourself."""

    TITLE = "learn"
    CSS = """
    #scroll { padding: 1 3; }
    """
    BINDINGS = [
        Binding("space,enter", "reveal", "Show answer"),
        Binding("n,right", "step(1)", "Next"),
        Binding("p,left", "step(-1)", "Previous"),
        Binding("m", "module", "This module only"),
        Binding("s", "shuffle", "Shuffle"),
        Binding("e", "export(False)", "Export CSV"),
        Binding("k", "export(True)", "Export Anki"),
        Binding("q,escape", "quit_app", "Back"),
    ]

    def __init__(self, cards: list[dict], export: Callable[[bool], str] | None = None, seed: int | None = None) -> None:
        super().__init__()
        self.cards = list(cards)
        self.export = export
        self.rng = random.Random(seed)
        self.rng.shuffle(self.cards)
        self.only: str | None = None  # module id the deck is limited to
        self.deck = self.cards
        self.index = 0
        self.shown = False

    def compose(self) -> ComposeResult:
        yield Header()
        with VerticalScroll(id="scroll"):
            yield Static(id="card")
        yield Footer()

    def on_mount(self) -> None:
        self.sub_title = "flashcards"
        self.refresh_card()

    def current(self) -> dict | None:
        return self.deck[self.index] if self.deck else None

    def card_view(self) -> Group:
        card = self.current()
        if card is None:
            return Group(Text("No cards here."))
        scope = f" · only {self.only}" if self.only else ""
        head = Text(f"Card {self.index + 1} of {len(self.deck)}{scope}  ·  {card['module']}  ·  {card['section']}", style="dim")
        parts: list = [head, Text(""), Markdown(card["front"]), Text("")]
        if self.shown:
            parts += [Rule(), Markdown(card["back"])]
        else:
            parts.append(Text("Think of your answer first, then press space.", style="dim italic"))
        return Group(*parts)

    def refresh_card(self) -> None:
        self.query_one("#card", Static).update(self.card_view())
        self.query_one("#scroll", VerticalScroll).scroll_home(animate=False)

    def action_reveal(self) -> None:
        self.shown = not self.shown
        self.refresh_card()

    def action_step(self, direction: int) -> None:
        if self.deck:
            self.index = (self.index + direction) % len(self.deck)
        self.shown = False
        self.refresh_card()

    def action_module(self) -> None:
        """Limit the deck to the module of the card on screen; press again for every module."""
        card = self.current()
        if self.only:
            self.only, self.deck, self.index = None, self.cards, 0
        elif card:
            self.only = card["module"]
            self.deck = [c for c in self.cards if c["module"] == self.only]
            self.index = 0
        self.shown = False
        self.refresh_card()

    def action_shuffle(self) -> None:
        self.rng.shuffle(self.deck)
        self.index, self.shown = 0, False
        self.refresh_card()

    def action_export(self, anki: bool) -> None:
        if self.export is None:
            self.notify("Export is not available here.", severity="warning")
            return
        self.notify(self.export(anki), timeout=8)

    def action_quit_app(self) -> None:
        self.exit(None)


def run_review(due: list[dict], upcoming: list[dict]) -> str | None:
    return ReviewApp(due, upcoming).run()


def run_cards(cards: list[dict], export: Callable[[bool], str] | None = None) -> None:
    CardsApp(cards, export).run()
