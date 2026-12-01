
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

# Create the Flask application.
app = Flask(__name__)

# Used by Flask to keep track of each user's game session.
app.secret_key = "dev-secret-change-me"

# Find the original blackjack game file in the same folder as this file.
GAME_FILE = Path(__file__).with_name("blackjack_game.py")

# Used to identify and remove the terminal color codes printed by the game.
ANSI = re.compile(r"\x1b\[(\d+)m")

# Convert full card names into shorter labels for the webpage.
RANKS = {"Ace": "A", "King": "K", "Queen": "Q", "Jack": "J"}
SUITS = {"Hearts": "♥", "Diamonds": "♦", "Clubs": "♣", "Spades": "♠"}

# Stores the active game sessions using their unique IDs.
games = {}


class GameSession:
    """
    Runs the original blackjack game in a background thread.

    It also connects the game's print() and input() functions
    to the browser so the player can interact with the game.
    """

    def __init__(self):
        # Stores all text printed by the original game.
        self.output = []

        # Queue used to send answers from the browser to the game.
        self.answers = queue.Queue()

        # Tracks whether the game is waiting for player input.
        self.waiting = False

        # Tracks whether the game has finished running.
        self.finished = False

        # Stores the player's most recent answer for the webpage.
        self.last_answer = None

        # Stores the original game's variables and objects while it runs.
        self.namespace = {}

        # The original game uses time.sleep() for typing effects.
        # This replaces those delays so the browser does not have to wait.
        self.time_module = types.SimpleNamespace(sleep=lambda seconds: None)

        # Run the original game in a separate thread so Flask can
        # continue responding to browser requests while the game waits.
        self.thread = threading.Thread(target=self.run_game, daemon=True)
        self.thread.start()

    # Capture text printed by the original game instead of displaying it
    # in the server's terminal.
    def print_to_page(self, *args, sep=" ", end="\n", **kwargs):
        self.output.append(sep.join(str(arg) for arg in args) + end)

    # Replace the original game's input() function.
    # This waits for the player to submit an answer through the webpage.
    def get_browser_input(self, prompt=""):
        if prompt:
            self.print_to_page(prompt, end="")

        # Pause the game until an answer is submitted from the browser.
        self.waiting = True
        answer = self.answers.get()
        self.waiting = False

        # Stop the game if the session is being closed.
        if answer is None:
            raise SystemExit

        # Save the answer and display it in the game log.
        self.last_answer = answer
        self.print_to_page(answer)

        return answer

    # Intercept imports of the time module inside the original game.
    # This allows us to replace time.sleep() with our faster version.
    def import_module(self, name, *args, **kwargs):
        if name == "time":
            return self.time_module

        # All other modules are imported normally.
        return builtins.__import__(name, *args, **kwargs)

    # Starts and runs the original blackjack_game.py file.
    def run_game(self):
        # Create a custom version of Python's built-in functions.
        # Only print(), input(), and importing time are redirected.
        game_builtins = dict(vars(builtins))
        game_builtins.update({
            "print": self.print_to_page,
            "input": self.get_browser_input,
            "__import__": self.import_module,
        })

        # Give the original game its own namespace to store variables.
        self.namespace.update({
            "__builtins__": game_builtins,
            "__name__": "blackjack_game",
        })

        try:
            # Read, compile, and execute the original blackjack game.
            source = GAME_FILE.read_text()
            exec(compile(source, str(GAME_FILE), "exec"), self.namespace)

        except SystemExit:
            # End the session if the game is stopped.
            pass

        except Exception as error:
            # Display an error in the game log if something goes wrong.
            self.print_to_page(f"\nThe game encountered an error: {error}")

        finally:
            # Mark the session as finished when the game stops running.
            self.finished = True
            self.waiting = False

    # Wait until the game reaches its next input() call or finishes.
    # This gives Flask time to receive the game's latest output.
    def wait_for_input(self):
        for _ in range(1500):
            if self.finished or self.waiting:
                break

            time.sleep(0.02)

    # Send the player's browser answer into the game's input queue.
    def send_answer(self, answer):
        self.answers.put(answer)

        # Wait for the original game to process the answer.
        self.wait_for_input()


# Convert the original game's printed text into HTML.
# Also removes terminal color codes and replaces them with CSS classes.
def format_log(text):
    parts = ANSI.split(text)
    result = []
    color = ""

    for index, part in enumerate(parts):
        # ANSI color codes change the current text color.
        if index % 2:
            color = "" if part == "0" else f"c{part}"

        else:
            # Escape text before displaying it in HTML.
            escaped = html.escape(part)

            if color:
                result.append(f'<span class="{color}">{escaped}</span>')
            else:
                result.append(escaped)

    return "".join(result)


# Convert an original Python card object into information
# that the HTML template can use to display the card.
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


# Get the cards and score for either the player or dealer.
# Reads the hand directly from the original game's CARDHAND objects.
def make_hand(game, name, hide_dealer_card=False):
    hand = game.namespace[name]

    # Convert each card into a format that can be displayed in HTML.
    cards = [
        make_card(card, hide_dealer_card and index == 1)
        for index, card in enumerate(hand.hand)
    ]

    # Only count the dealer's first card when the second card is hidden.
    visible_cards = hand.hand[:1] if hide_dealer_card else hand.hand

    # Calculate the visible hand's score.
    score = sum(card.value for card in visible_cards)
    aces = sum(card.value == 11 for card in visible_cards)

    # Adjust Aces from 11 to 1 if the hand would otherwise go over 21.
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


# Prepare the complete blackjack table for the webpage.
# Gets the player hand, dealer hand, and latest game message.
def make_table(game):
    ns = game.namespace

    # Do not display the table until both hands exist.
    if ns.get("player") is None or ns.get("dealer") is None:
        return None

    # Get all text printed by the original game.
    output = "".join(game.output)

    # Check whether the dealer's hidden card has been revealed.
    hidden_card_drawn = output.rfind("draws a hidden card")
    hidden_card_revealed = output.rfind("flips his hidden card")

    hide_dealer_card = (
        len(ns["dealer"].hand) > 1
        and hidden_card_drawn > hidden_card_revealed
        and not ns.get("eoeflag")
    )

    # Find the most recent non-empty game message.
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


# Retrieve the current player's game session using Flask's session ID.
def current_game():
    return games.get(session.get("game_id"))


# Create a new game session and give it a unique ID.
def start_game():
    game_id = uuid.uuid4().hex
    game = GameSession()

    # Save the new game so Flask can retrieve it later.
    games[game_id] = game
    session["game_id"] = game_id

    return game


# Main page route.
# Loads the current game and sends its information to index.html.
@app.route("/")
def index():
    game = current_game() or start_game()

    # Wait until the game is ready for input or has finished.
    game.wait_for_input()

    return render_template(
        "index.html",
        log=format_log("".join(game.output)),
        total=0,
        last_answer=game.last_answer,
        table=make_table(game),
        finished=game.finished,
    )


# Route that receives the player's answer from the HTML form.
@app.route("/answer", methods=["POST"])
def answer():
    game = current_game()

    if game and not game.finished:
        # Send the submitted answer to the original game's input() call.
        game.send_answer(request.form.get("line", "")[:200])

    # Return the player to the main game page.
    return redirect("/")


# Route that starts a fresh game when the player clicks Deal Again.
@app.route("/new", methods=["POST"])
def restart():
    start_game()
    return redirect("/")


# Only start the Flask development server when this file is run directly.
if __name__ == "__main__":
    app.run(debug=True)
