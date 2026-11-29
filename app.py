import builtins
import html
import queue
import re
import threading
import time
import traceback
import types
import uuid
from pathlib import Path

from flask import Flask, redirect, render_template, request, session

app = Flask(__name__)
app.secret_key = "dev-secret-change-me"

GAME_FILE = Path(__file__).with_name("blackjack_game.py")
ANSI = re.compile(r"\x1b\[(\d+)m")
BLANK_LINES = re.compile(r"\n[ \t]*\n(?:[ \t]*\n)*")
FLIP = "flips his hidden card: the "
RANKS = {"Ace": "A", "King": "K", "Queen": "Q", "Jack": "J"}
SUITS = {"Hearts": "♥", "Diamonds": "♦", "Clubs": "♣", "Spades": "♠"}

games = {}


class GameStopped(BaseException):
    pass


class GameSession:
    """Runs blackjack_game.py in a background thread. print() goes to the page, input() comes from the form.

    The game's time.sleep() calls (its typewriter pauses) are recorded instead of slept, so the page
    can replay the same typing speed with CSS.
    """

    def __init__(self):
        self.output = []
        self.times = []
        self.inputs = queue.Queue()
        self.lock = threading.Lock()
        self.prompts = 0
        self.waiting = False
        self.finished = False
        self.mark = 0
        self.clock = 0.0
        self.last_answer = None
        self.cards = {"player": [], "dealer": []}
        self.gens = {"player": 0, "dealer": 0}
        self.namespace = {}
        self.time_module = types.SimpleNamespace(
            **{k: getattr(time, k) for k in dir(time) if not k.startswith("_")}
        )
        self.time_module.sleep = self._sleep
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def text(self, since=0):
        with self.lock:
            return "".join(self.output[since:])

    def step(self):
        """Characters printed since the last answer, each with the moment it should appear."""
        with self.lock:
            return [(ch, t) for text, t in zip(self.output[self.mark:], self.times[self.mark:]) for ch in text]

    def send(self, line):
        prompts = self.prompts
        self.inputs.put(line)
        self.wait_for_prompt(after=prompts)

    def wait_for_prompt(self, after=-1, timeout=30):
        end = time.time() + timeout
        while not self.finished and not (self.waiting and self.prompts > after) and time.time() < end:
            time.sleep(0.02)

    def stop(self):
        self.inputs.put(None)

    def _sleep(self, seconds):
        self.clock += seconds

    def _track_cards(self):
        """Remembers when each card entered and left a hand, so the page can show cards as they're drawn."""
        for name, entries in self.cards.items():
            hand = getattr(self.namespace.get(name), "hand", [])
            live = [e for e in entries if e["end"] is None]
            for e in live:
                if not any(c is e["card"] for c in hand):
                    e["end"] = self.clock
            live = [e for e in live if e["end"] is None]
            if not live and hand:
                self.gens[name] += 1
            for card in hand:
                if not any(e["card"] is card for e in live):
                    entries.append({"card": card, "start": self.clock, "end": None, "gen": self.gens[name]})

    def _print(self, *args, sep=" ", end="\n", file=None, flush=False):
        self._track_cards()
        with self.lock:
            self.output.append(sep.join(str(a) for a in args) + end)
            self.times.append(self.clock)

    def _input(self, prompt=""):
        if prompt:
            self._print(prompt, end="")
        self._track_cards()
        self.prompts += 1
        self.waiting = True
        line = self.inputs.get()
        self.waiting = False
        if line is None:
            raise GameStopped
        self._print(line)
        self.last_answer = line
        self.mark = len(self.output)
        self.clock = 0.0
        for name, entries in self.cards.items():
            entries[:] = [dict(e, start=0.0) for e in entries if e["end"] is None]
        return line

    def _import(self, name, *args, **kwargs):
        if name == "time":
            return self.time_module
        return builtins.__import__(name, *args, **kwargs)

    def _run(self):
        game_builtins = dict(vars(builtins), print=self._print, input=self._input, __import__=self._import)
        self.namespace.update({"__builtins__": game_builtins, "__name__": "blackjack_game"})
        try:
            exec(compile(GAME_FILE.read_text(), str(GAME_FILE), "exec"), self.namespace)
        except GameStopped:
            return
        except Exception:
            self._print(f"\n\033[91mThe game crashed:\n{traceback.format_exc()}\033[0m")
        finally:
            self.finished = True


def typed_log(chars):
    """Turns the step's characters into spans that appear at the game's own typing pace."""
    raw = "".join(ch for ch, _ in chars)
    visible, colors, pos = [], [], 0
    for m in list(ANSI.finditer(raw)) + [None]:
        stop = m.start() if m else len(raw)
        visible += [(chars[i][0], chars[i][1], " ".join(colors)) for i in range(pos, stop)]
        if m:
            colors = [] if m.group(1) == "0" else colors + [f"c{m.group(1)}"]
            pos = m.end()
    text = "".join(ch for ch, _, _ in visible)
    keep = [True] * len(visible)
    for m in BLANK_LINES.finditer(text):
        for i in range(m.start() + 1, m.end() - 1):
            keep[i] = False
    visible = [v for v, k in zip(visible, keep) if k]
    while visible and visible[0][0] == "\n":
        visible.pop(0)
    while visible and visible[-1][0] in "\n ":
        visible.pop()
    spans = []
    for ch, t, cls in visible:
        if spans and spans[-1][1] == t and spans[-1][2] == cls:
            spans[-1][0] += ch
        else:
            spans.append([ch, t, cls])
    body = "".join(
        f'<span class="ty {cls}" style="--d:{t:.2f}s">{html.escape(text)}</span>' for text, t, cls in spans
    )
    return body, (visible[-1][1] if visible else 0.0)


def anim(*parts):
    """Inline CSS animation list, e.g. anim(("appear", 1.2), ("vanish", 3.0))."""
    return ", ".join(f"{name} 0s {delay:.2f}s forwards" for name, delay in parts if delay is not None)


def card_view(card, start, end, hidden=False, flip=None):
    view = {"hidden": hidden, "label": "Hidden card" if hidden else card.name, "flip": flip}
    view["style"] = anim(("appear", start), ("disappear", end), ("reveal", flip))
    if not hidden:
        view.update(
            rank=RANKS.get(card.rank, card.rank),
            suit=SUITS.get(card.suit, ""),
            red=card.suit in ("Hearts", "Diamonds"),
        )
    return view


def hand_view(game, name, hidden_now, revealed_before, flip):
    entries = game.cards[name]
    cardhand = game.namespace["CARDHAND"]
    gens = []
    for gen in sorted({e["gen"] for e in entries}):
        cards = [e for e in entries if e["gen"] == gen]
        ended = all(e["end"] is not None for e in cards)
        gen_end = max(e["end"] for e in cards) if ended else None
        gen_start = min(e["start"] for e in cards)
        hidden, gen_flip = False, None
        if name == "dealer" and len(cards) > 1:
            if flip is not None and gen_start <= flip and (gen_end is None or flip <= gen_end):
                gen_flip = flip
            elif not ended:
                hidden = hidden_now
            else:
                hidden = not revealed_before
        gens.append({"cards": cards, "end": gen_end, "hidden": hidden, "flip": gen_flip})

    def score_at(t):
        hand = cardhand("")
        for g in gens:
            for i, e in enumerate(g["cards"]):
                if e["start"] <= t and (e["end"] is None or t < e["end"]):
                    covered = i == 1 and (g["hidden"] or (g["flip"] is not None and t < g["flip"]))
                    if not covered:
                        hand.hand.append(e["card"])
        return hand.score

    moments = sorted({0.0, flip or 0.0} | {e["start"] for e in entries} | {e["end"] for e in entries if e["end"] is not None})
    scores = []
    for t in moments:
        value = score_at(t)
        if not scores or scores[-1]["value"] != value:
            scores.append({"value": value, "start": t})
    for current, following in zip(scores, scores[1:] + [None]):
        current["style"] = anim(("show", current["start"]), ("vanish", following and following["start"]))

    layers = []
    for g in gens:
        cards = []
        for i, e in enumerate(g["cards"]):
            if i == 1 and g["hidden"]:
                cards.append(card_view(e["card"], e["start"], e["end"], hidden=True))
            else:
                cards.append(card_view(e["card"], e["start"], e["end"], flip=g["flip"] if i == 1 else None))
        layers.append({"cards": cards, "style": anim(("vanish", g["end"]))})
    return {"layers": layers, "scores": scores}


def table_view(game, chars):
    ns = game.namespace
    if ns.get("player") is None or ns.get("dealer") is None:
        return None
    text = game.text()
    before = game.text()[: len(text) - len(chars)]
    eye = bool(ns.get("eoeflag"))
    hidden_now = text.rfind("draws a hidden card") > text.rfind(FLIP) and not eye
    revealed_before = before.rfind(FLIP) > before.rfind("draws a hidden card") or eye
    step_raw = "".join(ch for ch, _ in chars)
    flip_at = step_raw.rfind(FLIP)
    flip = chars[flip_at + len(FLIP)][1] if 0 <= flip_at < len(chars) - len(FLIP) else None
    lines = [ANSI.sub("", line).strip() for line in text.splitlines()]
    lines = [line for line in lines if line and line != ">"]
    return {
        "player": hand_view(game, "player", False, True, None),
        "dealer": hand_view(game, "dealer", hidden_now, revealed_before, flip),
        "status": lines[-1] if lines else "",
    }


def current_game():
    return games.get(session.get("game_id"))


def new_game():
    old = current_game()
    if old:
        old.stop()
        games.pop(session["game_id"], None)
    game_id = uuid.uuid4().hex
    games[game_id] = GameSession()
    session["game_id"] = game_id
    return games[game_id]


@app.route("/")
def index():
    game = current_game() or new_game()
    game.wait_for_prompt()
    chars = game.step()
    log, total = typed_log(chars)
    return render_template(
        "index.html",
        log=log,
        total=total,
        last_answer=game.last_answer,
        table=table_view(game, chars),
        finished=game.finished,
    )


@app.route("/answer", methods=["POST"])
def answer():
    game = current_game()
    if game and not game.finished:
        game.send(request.form.get("line", "")[:200])
    return redirect("/")


@app.route("/new", methods=["POST"])
def restart():
    new_game()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
