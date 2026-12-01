
import builtins
import html
import queue
import re
import threading
import time
import types
import uuid
from pathlib import Path

from flask import Flask, redirect, render_template, request, session

app = Flask(__name__)
app.secret_key = "dev-secret-change-me"

GAME_FILE = Path(__file__).with_name("blackjack_game.py")

ANSI = re.compile(r"\x1b\[(\d+)m")

RANKS = {"Ace": "A", "King": "K", "Queen": "Q", "Jack": "J"}
SUITS = {"Hearts": "♥", "Diamonds": "♦", "Clubs": "♣", "Spades": "♠"}

games = {}


class GameSession:
    """Runs the original game and connects its input/output to the browser."""

    def __init__(self):
        self.output = []
        self.answers = queue.Queue()
        self.waiting = False
        self.finished = False
        self.last_answer = None
        self.namespace = {}

        # Skip the original game's console typing delays.
        self.time_module = types.SimpleNamespace(sleep=lambda seconds: None)

        self.thread = threading.Thread(target=self.run_game, daemon=True)
        self.thread.start()

    def print_to_page(self, *args, sep=" ", end="\n", **kwargs):
        self.output.append(sep.join(str(arg) for arg in args) + end)

    def get_browser_input(self, prompt=""):
        if prompt:
            self.print_to_page(prompt, end="")

        self.waiting = True
        answer = self.answers.get()
        self.waiting = False

        if answer is None:
            raise SystemExit

        self.last_answer = answer
        self.print_to_page(answer)
        return answer

    def import_module(self, name, *args, **kwargs):
        if name == "time":
            return self.time_module

        return builtins.__import__(name, *args, **kwargs)

    def run_game(self):
        game_builtins = dict(vars(builtins))
        game_builtins.update({
            "print": self.print_to_page,
            "input": self.get_browser_input,
            "__import__": self.import_module,
        })

        self.namespace.update({
            "__builtins__": game_builtins,
            "__name__": "blackjack_game",
        })

        try:
            source = GAME_FILE.read_text()
            exec(compile(source, str(GAME_FILE), "exec"), self.namespace)
        except SystemExit:
            pass
        except Exception as error:
            self.print_to_page(f"\nThe game encountered an error: {error}")
        finally:
            self.finished = True
            self.waiting = False

    def wait_for_input(self):
        # Give the game time to reach its next input() call.
        for _ in range(1500):
            if self.finished or self.waiting:
                break
            time.sleep(0.02)

    def send_answer(self, answer):
        self.answers.put(answer)
        self.wait_for_input()


def format_log(text):
    """Remove terminal color codes and display their colors in HTML."""
    parts = ANSI.split(text)
    result = []
    color = ""

    for index, part in enumerate(parts):
        if index % 2:
            color = "" if part == "0" else f"c{part}"
        else:
            escaped = html.escape(part)
            if color:
                result.append(f'<span class="{color}">{escaped}</span>')
            else:
                result.append(escaped)

    return "".join(result)


def make_card(card, hidden=False):
    return {
        "hidden": hidden,
        "label": "Hidden card" if hidden else card.name,
        "rank": RANKS.get(card.rank, card.rank),
        "suit": SUITS.get(card.suit, ""),
        "red": card.suit in ("Hearts", "Diamonds"),
        "flip": None,
        "style": "appear 0s 0s forwards",
    }


def make_hand(game, name, hide_dealer_card=False):
    hand = game.namespace[name]

    cards = [
        make_card(card, hide_dealer_card and index == 1)
        for index, card in enumerate(hand.hand)
    ]

    visible_cards = hand.hand[:1] if hide_dealer_card else hand.hand

    score = sum(card.value for card in visible_cards)
    aces = sum(card.value == 11 for card in visible_cards)

    while score > 21 and aces:
        score -= 10
        aces -= 1

    return {
        "layers": [{
            "cards": cards,
            "style": "appear 0s 0s forwards",
        }],
        "scores": [{
            "value": score,
            "style": "show 0s 0s forwards",
        }],
    }


def make_table(game):
    ns = game.namespace

    if ns.get("player") is None or ns.get("dealer") is None:
        return None

    output = "".join(game.output)

    hidden_card_drawn = output.rfind("draws a hidden card")
    hidden_card_revealed = output.rfind("flips his hidden card")

    hide_dealer_card = (
        len(ns["dealer"].hand) > 1
        and hidden_card_drawn > hidden_card_revealed
        and not ns.get("eoeflag")
    )

    status_lines = [
        line.strip()
        for line in ANSI.sub("", output).splitlines()
        if line.strip() and line.strip() != ">"
    ]

    return {
        "player": make_hand(game, "player"),
        "dealer": make_hand(game, "dealer", hide_dealer_card),
        "status": status_lines[-1] if status_lines else "",
    }


def current_game():
    return games.get(session.get("game_id"))


def start_game():
    game_id = uuid.uuid4().hex
    game = GameSession()

    games[game_id] = game
    session["game_id"] = game_id

    return game


@app.route("/")
def index():
    game = current_game() or start_game()
    game.wait_for_input()

    return render_template(
        "index.html",
        log=format_log("".join(game.output)),
        total=0,
        last_answer=game.last_answer,
        table=make_table(game),
        finished=game.finished,
    )


@app.route("/answer", methods=["POST"])
def answer():
    game = current_game()

    if game and not game.finished:
        game.send_answer(request.form.get("line", "")[:200])

    return redirect("/")


@app.route("/new", methods=["POST"])
def restart():
    start_game()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
