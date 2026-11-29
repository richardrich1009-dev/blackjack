"""Blackjack 2.0 game code, copied unchanged from "Blackjack Project.ipynb".

The Flask app (app.py) runs this file and connects print()/input() to the browser.
"""


# ============================================================
# Blackjack 2.0 – Fox Project
# ============================================================


# ============================================================
# 1. Imports & Display Helpers
# ============================================================

import random as R
import time as t
import json
import os

RED = "\033[91m"
BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
MAGENTA = "\033[95m"
CYAN = "\033[36m"
PURPLE = "\033[35m"
BOLD = "\033[1m"
RESET = "\033[0m"

def tw(text, delay=0.02):
    for char in text:
        print(char, end="", flush=True)
        t.sleep(delay)
    print()
def fast_tw(text, delay=0.01):
    for char in text:
        print(char, end="", flush=True)
        t.sleep(delay)
    print()
def slow_tw(text, delay=0.12):
    for char in text:
        print(char, end="", flush=True)
        t.sleep(delay)
    print()

# decorative decorators
def asterisks(text):
    def wrapper(*args,**kwargs):
        print("\n ******************************* \n")
        text(*args,**kwargs)
        print("\n ******************************* \n")
    return wrapper

#launch messages.
tilda="\n ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ \n"


# ============================================================
# 2. Intro Text
# ============================================================

def intro():
    print(tilda)
    tw("The Dealer: Welcome to the Blackjack 2.0 table.")
    tw("The goal is to get your hand's total value as close to 21 without going over.")
    input("\nPress Enter to continue.\n")
    tw("This is a single-deck game. Each round, we will each start with two cards. My second card remains hidden until you stay your hand.\nDuring your turn you can 'hit' (draw cards) or use items, until you are ready to stay (end turn).")
    input("\nPress Enter to continue.\n")
    tw("Aces are worth 11, or 1 if that would put one of us over 21.\nPer casino rules, I will always hit on a 'soft' 17 (if I have an Ace), but stay on a hard 17 (no Ace) or higher.")
    input("\nPress Enter to continue.\n")
    tw("This casino is not like others you may have visited. You may use any and all tools at your disposal, including card-counting. \nSuch play is encouraged, actually. I find it to be more... 'satiating.'\n")

#INITIALIZATION

# cards and deck


# ============================================================
# 3. Card Classes, Full Deck & Helpers
# ============================================================

class CARD:
    def __init__(self, name, value, rank, suit):
        self.name=name
        self.value=value
        self.suit=suit
        self.rank=rank

    def __int__(self):
        return self.value

    def __str__(self):
        if self.suit in ("Hearts","Diamonds"):
            cardname = f"{RED}{self.name}{RESET}"
        elif self.suit in ("Spades","Clubs"):
            cardname = f"{BLUE}{self.name}{RESET}"

        elif self.suit=="Joker":
            cardname=f"{GREEN}J{PURPLE}o{GREEN}k{PURPLE}e{GREEN}r{RESET}"
        elif self.suit=="Holo":
            cardname=f"{YELLOW}H{MAGENTA}o{YELLOW}l{BLUE}o {MAGENTA}C{YELLOW}a{BLUE}r{YELLOW}d{RESET}"
        else:
            cardname = self.name
        return cardname

    def discard(self, location):
        global Gy, deck
        if self in location:
            Gy.append(self)
            location.remove(self)
            return

class GHOSTCARD(CARD):                               # temporary cards
    # def __init__(self,name,value,rank,suit):

    def discard(self, location):    # ghost cards should disappear when discarded, not return to discard pile or deck
        if self in location:
            location.remove(self)
            return

ace_hearts   = CARD(f"Ace of Hearts",   11,"Ace",  "Hearts")
two_hearts   = CARD(f"2 of Hearts",     2,"2",  "Hearts")
three_hearts = CARD("3 of Hearts",     3,"3",  "Hearts")
four_hearts  = CARD("4 of Hearts",     4,"4",  "Hearts")
five_hearts  = CARD("5 of Hearts",     5,"5",  "Hearts")
six_hearts   = CARD("6 of Hearts",     6,"6",  "Hearts")
seven_hearts = CARD("7 of Hearts",     7,"7",  "Hearts")
eight_hearts = CARD("8 of Hearts",     8,"8",  "Hearts")
nine_hearts  = CARD("9 of Hearts",     9,"9",  "Hearts")
ten_hearts   = CARD("10 of Hearts",   10,"10",  "Hearts")
jack_hearts  = CARD("Jack of Hearts", 10,"Jack",  "Hearts")
queen_hearts = CARD("Queen of Hearts",10,"Queen",  "Hearts")
king_hearts  = CARD("King of Hearts", 10,"King",  "Hearts")
ace_diamonds   = CARD("Ace of Diamonds",   11, "Ace", "Diamonds")
two_diamonds   = CARD("2 of Diamonds",     2,"2",  "Diamonds")
three_diamonds = CARD("3 of Diamonds",     3,"3",  "Diamonds")
four_diamonds  = CARD("4 of Diamonds",     4,"4",  "Diamonds")
five_diamonds  = CARD("5 of Diamonds",     5,"5",  "Diamonds")
six_diamonds   = CARD("6 of Diamonds",     6,"6",  "Diamonds")
seven_diamonds = CARD("7 of Diamonds",     7,"7",  "Diamonds")
eight_diamonds = CARD("8 of Diamonds",     8,"8",  "Diamonds")
nine_diamonds  = CARD("9 of Diamonds",     9,"9",  "Diamonds")
ten_diamonds   = CARD("10 of Diamonds",   10,"10",  "Diamonds")
jack_diamonds  = CARD("Jack of Diamonds", 10,"Jack",  "Diamonds")
queen_diamonds = CARD("Queen of Diamonds",10,"Queen",  "Diamonds")
king_diamonds  = CARD("King of Diamonds", 10,"King",  "Diamonds")
ace_clubs   = CARD("Ace of Clubs",   11,"Ace",  "Clubs")
two_clubs   = CARD("2 of Clubs",     2,"2",  "Clubs")
three_clubs = CARD("3 of Clubs",     3,"3",  "Clubs")
four_clubs  = CARD("4 of Clubs",     4,"4",  "Clubs")
five_clubs  = CARD("5 of Clubs",     5,"5",  "Clubs")
six_clubs   = CARD("6 of Clubs",     6,"6",  "Clubs")
seven_clubs = CARD("7 of Clubs",     7,"7",  "Clubs")
eight_clubs = CARD("8 of Clubs",     8,"8",  "Clubs")
nine_clubs  = CARD("9 of Clubs",     9,"9",  "Clubs")
ten_clubs   = CARD("10 of Clubs",   10,"10",  "Clubs")
jack_clubs  = CARD("Jack of Clubs", 10,"Jack",  "Clubs")
queen_clubs = CARD("Queen of Clubs",10,"Queen",  "Clubs")
king_clubs  = CARD("King of Clubs", 10,"King",  "Clubs")
ace_spades   = CARD("Ace of Spades",   11,"Ace",  "Spades")
two_spades   = CARD("2 of Spades",     2,"2",  "Spades")
three_spades = CARD("3 of Spades",     3,"3",  "Spades")
four_spades  = CARD("4 of Spades",     4,"4",  "Spades")
five_spades  = CARD("5 of Spades",     5,"5",  "Spades")
six_spades   = CARD("6 of Spades",     6,"6",  "Spades")
seven_spades = CARD("7 of Spades",     7,"7",  "Spades")
eight_spades = CARD("8 of Spades",     8,"8",  "Spades")
nine_spades  = CARD("9 of Spades",     9,"9",  "Spades")
ten_spades   = CARD("10 of Spades",   10,"10",  "Spades")
jack_spades  = CARD("Jack of Spades", 10,"Jack",  "Spades")
queen_spades = CARD("Queen of Spades",10,"Queen",  "Spades")
king_spades  = CARD("King of Spades", 10,"King",  "Spades")

Joker=GHOSTCARD("Joker",0,"Joker","Joker")
Holo=GHOSTCARD("Holo Card",0,"Holo","Holo")
RockCard=GHOSTCARD("the Rock",0,"Rock","Rock")
EnergyCard=GHOSTCARD("Energy Card",1,"Energy","Energy")

deck = [
    ace_hearts, two_hearts, three_hearts, four_hearts, five_hearts,
    six_hearts, seven_hearts, eight_hearts, nine_hearts, ten_hearts,
    jack_hearts, queen_hearts, king_hearts,

    ace_diamonds, two_diamonds, three_diamonds, four_diamonds, five_diamonds,
    six_diamonds, seven_diamonds, eight_diamonds, nine_diamonds, ten_diamonds,
    jack_diamonds, queen_diamonds, king_diamonds,

    ace_clubs, two_clubs, three_clubs, four_clubs, five_clubs,
    six_clubs, seven_clubs, eight_clubs, nine_clubs, ten_clubs,
    jack_clubs, queen_clubs, king_clubs,

    ace_spades, two_spades, three_spades, four_spades, five_spades,
    six_spades, seven_spades, eight_spades, nine_spades, ten_spades,
    jack_spades, queen_spades, king_spades
]
def redeck():
    global deck, Gy
    tw("Deck's empty. Refilling and shuffling...")
    deck = [
    ace_hearts, two_hearts, three_hearts, four_hearts, five_hearts,
    six_hearts, seven_hearts, eight_hearts, nine_hearts, ten_hearts,
    jack_hearts, queen_hearts, king_hearts,

    ace_diamonds, two_diamonds, three_diamonds, four_diamonds, five_diamonds,
    six_diamonds, seven_diamonds, eight_diamonds, nine_diamonds, ten_diamonds,
    jack_diamonds, queen_diamonds, king_diamonds,

    ace_clubs, two_clubs, three_clubs, four_clubs, five_clubs,
    six_clubs, seven_clubs, eight_clubs, nine_clubs, ten_clubs,
    jack_clubs, queen_clubs, king_clubs,

    ace_spades, two_spades, three_spades, four_spades, five_spades,
    six_spades, seven_spades, eight_spades, nine_spades, ten_spades,
    jack_spades, queen_spades, king_spades
    ]
    R.shuffle(deck)
    Gy.clear()

def search(crit):
    global deck
    for card in deck:
        if card.suit.lower() == crit.lower():                                   # suit
            return card
        if hasattr(card, "rank") and str(card.rank).lower() == crit.lower():    # rank
            return card
    return None


# ============================================================
# 4. Hand Class + Player / Dealer
# ============================================================

class CARDHAND:
    def __init__(self, drewstr):
        self.drew=drewstr
        self.hand=[]

    def __str__(self):
        if not self.hand:
            return "nothing"
        cards = [str(card) for card in self.hand]
        if len(cards) == 1:
            return cards[0]
        elif len(cards) == 2:
            return f"{cards[0]} and {cards[1]}"
        else:
            return ", ".join(cards[:-1]) + f", and {cards[-1]}"

    def __int__(self):
        return self.score

    def __iter__(self):
        return iter(self.hand)

    @property
    def handsize(self):
        return len(self.hand)

    @property
    def score(self):
        total = 0
        aces = 0
        for card in self.hand:       # ace logic
            total += card.value
            if card.value == 11:
                aces += 1
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        return total

    @property
    def is_soft(self):
        min_score = sum(1 if card.value == 11 else card.value for card in self.hand)   # Calculate what the hand would be if every Ace was forced to be worth 1

        # If the actual score is higher than the minimum score, it means at least one Ace is actively being counted as an 11 -> is soft
        return self.score > min_score     # true (is soft) or false (not soft)

    def draw(self):
        global deck
        if RockCard in self.hand:
            print(f"{RED}{self.drew} nothing, due to the effect of the rock.{RESET}")
            return
        else:
            if len(deck)==0:
                redeck()
            self.hand.append(deck[0])
            tw(f"{self.drew} the {deck[0]}.")
            del deck[0]
            return

    def clearhand(self):
        global Gy
        Gy.append(self.hand)
        while self.hand:
            self.hand[0].discard(self.hand)


player=CARDHAND("You draw")
dealer=CARDHAND("The Dealer draws")

# global variables


# ============================================================
# 5. Global State Variables
# ============================================================

Gy=[]             #discard pile
shop=[]           #current shop inventory, 3 randomized items from itemlist
inventory=[]      #current player inventory, up to 3 items player buys from shop
bal=100
bet=0
mod_bet=0         #modified bet
max_bet=100        #current maximum bet allowed, based on round count
shopOpen=False
roundcnt=0
wincnt=0
losscnt=0

# item variables/flags
BONflag=False
BONmult=1
eoeflag=False
roeflag=False
roestand=17
ringflag=False
wolfflag=False
shieldflag=False
sharkflag=False
sharkmoney=0
sharkcnt=0
keyflag=False
jimboflag=False
holoflag=False


# item functions


# ============================================================
# 6. Item System
# ============================================================

class ITEM:
    sold=False
    def __init__(self,name,itemdesc,effect,value):
        self.name=name
        self.itemdesc=itemdesc
        self.effect=effect
        self.value=value

    def __str__(self):
        return self.name

    def desc(self):
        return self.itemdesc

    def use(self):
        global inventory
        if self.effect is not None:
            success = self.effect()
            if success:
                inventory.remove(self)
        else:
            print("This item has no usable effect.")

    def sell(self,pricemult):
        global inventory, bal
        while True:
            if keyflag==False:
                tw(f"Are you sure you want to sell this item? You will receive ${self.value*pricemult}.  (Y/N)")
                sel=input("> ").strip().lower()
                if sel not in ("y", "yes", "n", "no"):
                    print("Invalid input. Please enter Y or N.")
                    continue
                elif sel in ("y", "yes", ""):
                    bal+=self.value*pricemult
                    if self in inventory:
                        inventory.remove(self)
                        tw(f"\nYou have sold your {self.name} for ${self.value}. Your balance is now {bal}")
                    return
                elif sel in ("n", "no"):
                    return
            else:
                bal+=self.value*pricemult
                if self in inventory:
                    inventory.remove(self)
                    print(f"\nYou have sold your {self.name} for ${self.value}.")
                    return


def BON(mult):
    global bet, BONmult, BONflag
    BONmult=mult
    BONflag=True

# items
def HoC():
    global deck

    hearts = [card for card in deck if card.suit == "Hearts"]

    if not hearts:
        print("Activation failed. There are no Heart cards in the deck right now.")
        return False

    rank_order = {
        "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7,
        "8": 8, "9": 9, "10": 10,
        "Jack": 11, "Queen": 12, "King": 13, "Ace": 14
    }

    target = max(hearts, key=lambda c: rank_order[c.rank])

    asterisks(tw)('"Heart of the Cards, guide me!" you shout.')
    deck.remove(target)
    deck.insert(0, target)
    tw(f"The {target} has been placed on top of the deck.")
    return True
HeartOfCards = ITEM("Heart of the Cards", f"The highest {RED}Heart{RESET} card currently in the deck will be moved to the top of the deck.", HoC, 20)

def DiR():
    global deck

    diamonds = [card for card in deck if card.suit == "Diamonds"]

    if not diamonds:
        print("Activation failed. There are no Diamond cards in the deck right now.")
        return False

    rank_order = {
        "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7,
        "8": 8, "9": 9, "10": 10,
        "Jack": 11, "Queen": 12, "King": 13, "Ace": 14
    }

    target = max(diamonds, key=lambda c: rank_order[c.rank])

    asterisks(tw)("You find a Diamond in the Rough.")
    deck.remove(target)
    deck.insert(0, target)
    tw(f"The {target} has been placed on top of the deck.")
    return True
DiamondInRough = ITEM("Diamond in the Rough", f"The highest {RED}Diamond{RESET} card currently in the deck will be moved to the top of the deck.", DiR, 20)

def GC():
    global deck
    target = None
    for card in reversed(player.hand):
        if card.suit == "Clubs":
            target = card
            break
    if target is None:
        print("Activation failed. You aren't holding any Club cards.")
        return False
    asterisks(tw)("You activate your Golf Club. Now watch this drive.")
    target.discard(player.hand)                                                             ######## FIX
    print(f"You have sent the {target} back to the discard pile.")
    tw("Nice shot.")
    tw(f"You now have the {player} in your hand.")
    return True
GolfClub = ITEM("Golf Club", f"Send your last-drawn {BLUE}Club{RESET} card to the discard pile.", GC, 5)

def PoN():
    global deck

    if len(deck)>2:
        asterisks(tw)("You activate... Pot of Need! It allows you to choose one card from the deck! From near the top of the deck, that is! Specifically, one of the first three cards! Of the deck!")
        target1=deck[0]
        target2=deck[1]
        target3=deck[2]
        while True:
            tw(f"Your options are: \n1. {target1}, \n2. {target2}, \n3. {target3}.")
            tw("Make your choice, duelist-- I mean, player.")
            cchoice= input("> ").strip()

            if cchoice not in ("1", "2", "3"):
                print("Invalid input. Please enter 1, 2, or 3.")
            if cchoice=="1":
                target=target1
                player.hand.append(target1)
                deck.remove(target1)
            elif cchoice=="2":
                target=target2
                player.hand.append(target2)
                deck.remove(target2)
            elif cchoice=="3":
                target=target3
                player.hand.append(target3)
                deck.remove(target3)
            tw(f"You have added {target} to your hand.")
            R.shuffle(deck)
            return True
    else:
        print("Activation failed. There are not enough cards in the deck.")
        return False
PotOfNeed = ITEM("Pot of Need", "Look at the top three cards of the deck. Draw one of them, then shuffle the other two back into the deck.",PoN, 10 )

def PoG():
    global deck
    asterisks(tw)("You activate... Pot of Grievance!")
    tw("Look, just don't file a complaint. We can work something out.")
    deck.append(dealer.hand[0])
    dealer.hand.pop(0)
    R.shuffle(deck)
    dealer.hand.insert(0,deck[0])
    tw(f"The Dealer's new visible card is the {deck[0]}. His hidden card remains the same.")
    deck.pop(0)
    tw("Happy?")
    return True
PotOfGrievance = ITEM("Pot of Grievance", "Shuffle the Dealer's first card back into the deck, then have him draw a new one.", PoG, 20)

def PoP():
    global bet
    asterisks(tw)("You activate... Pot of Piety!")
    tw("Scared, player?")
    player.draw()
    bet=0
    tw("\nYour current bet is now zero dollars.")
    return True
PotOfPiety = ITEM("Pot of Piety", "Draw one card, then set your bet to 0 for this hand.", PoP, 5)

def EoE():
    global eoeflag
    if eoeflag==False:
        asterisks(tw)("You activate the Eye of Eons.")
        tw(f"The Dealer's hidden card is revealed. It is the {dealer.hand[1]}.")
        tw("\nI know I heavily implied cheating was allowed, but...")
        eoeflag=True
        return True
    else:
        tw("Activation failed. You have already activated the Eye of Eons this round.")
        return False
EyeOfEons = ITEM("Eye of Eons", "Reveal the Dealer's hidden card.", EoE, 5)

def PoE():
    global deck
    choiceflag=False
    asterisks(tw)("You insert the last piece of the Puzzle of Eons. You sense a presence within.")
    while True:
        tw("Enter any card value from 1-11. You will draw a card of that value. Remember that Aces are worth 1 and/or 11.")
        cchoice=input("> ").strip()
        if cchoice not in ("1", "2", "3","4","5","6","7","8","9","10","11"):
            print("Invalid input. Please enter a number between 1 and 11.")
            continue
        elif cchoice in ("1", "11"):
            for card in deck:
                if card.rank == "Ace":
                    target=card
                    player.hand.append(target)
                    deck.remove(target)
                    choiceflag=True
                    break
            if choiceflag==False:
                R.shuffle(Gy)
                for card in Gy:
                    if card.rank == "Ace":
                        target=card
                        player.hand.append(target)
                        Gy.remove(target)
                        choiceflag=True
                        break
        elif cchoice in ("2", "3","4","5","6","7","8","9","10"):
            for card in deck:
                if card.value==int(cchoice):
                    target=card
                    player.hand.append(target)
                    deck.remove(target)
                    choiceflag=True
                    break
            if choiceflag==False:
                R.shuffle(Gy)
                for card in Gy:
                    if card.value==int(cchoice):
                        target=card
                        player.hand.append(target)
                        Gy.remove(target)
                        choiceflag=True
                        break
        if choiceflag:
            print(f"You draw the {target.name}")
            return True
        else:
            print("No card of that value could be found.")
            return False
PuzzleOfEons=ITEM("Puzzle of Eons","Draw a random card of any value you choose.",PoE,25)

def NoE():
    global deck
    if len(deck)==0:
        redeck()
    if len(deck)>4:
        asterisks(tw)("You activate the Necklace of Eons. You can see up to five cards into the future.")
        tw(f"The next five cards in the deck are the {deck[0]}, the {deck[1]}, the {deck[2]}, the {deck[3]}, and the {deck[4]}.")
    elif len(deck)==4:
        asterisks(tw)("You activate the Necklace of Eons. You can see four cards in the future.")
        tw(f"The remaining four cards in the deck are the {deck[0]}, the {deck[1]}, the {deck[2]}, and the {deck[3]}.")
    elif len(deck)==3:
        asterisks(tw)("You activate the Necklace of Eons. You can see three cards in the future.")
        tw(f"The remaining three cards in the deck are the {deck[0]}, the {deck[1]}, and the {deck[2]}")
    elif len(deck)==2:
        asterisks(tw)("You activate the Necklace of Eons. You can see two cards in the future.")
        tw(f"The remaining two cards in the deck are the {deck[0]} and the {deck[1]}.")
    elif len(deck)==1:
        asterisks(tw)("You activate the Necklace of Eons. You can see one card in the future.")
        tw(f"The last remaining card in the deck is the {deck[0]}.")
    return True
NecklaceOfEons=ITEM("Necklace of Eons","View the next five cards in the deck, once.",NoE,20)

def RingE():
    global ringflag
    if ringflag == True:
        tw("You are already wearing the Ring of Eons.")
        return False
    else:
        asterisks(tw)("You put the Ring of Eons on your finger.")
        ringflag=True
        tw("Nice ring. Does it come in mens' sizes?")
        return True
def ringcheck():
    global ringflag
    if ringflag==True:
        if player.score+deck[0].value==21:
            asterisks(fast_tw)("Your Ring of Eons glows with ancient energy-- fortune awaits.\nDepleted of magic, the ring fades into nothing.")
            ringflag=False
            return True
        else:
            print("\nYou are wearing the Ring of Eons. The next time drawing a card would give you 21, you will be notified.")
    else: return False
RingOfEons=ITEM("Ring of Eons","After activating: the next time drawing would bring your hand value to 21, you are alerted, once.", RingE,10)

def SoE():
    number = sum(player.hand)
    suit = max(player.hand, key=lambda c: c.value).suit
    rank = str(number) if number<12 else "Ghost"
    fusion = GHOSTCARD(f"{number} of {suit}",number,rank,suit)     # create a GHOSTCARD with value of total hand score             # REVERT TO ORIGINAL EFFECT
    player.clearhand()
    player.hand.append(fusion)
    asterisks(tw)(f"You activate the Scale of Eons. Your cards have fused into the {fusion}.")
    return True
ScaleOfEons=ITEM("Scale of Eons","Fuse your cards together into one, with a value that equals the sum of its materials.",SoE,5)

def KoE():
    global shopOpen, bal, keyflag
    if shopOpen==False:
        asterisks(tw)(f"You turn the Key of Eons. Your items have been sold, and the Item Shop has been {GREEN}re-opened.{RESET}")
        keyflag=True
        for item in inventory:
            if not item == KeyOfEons:
                item.sell(1)
        keyflag=False
        balprint()
        shopOpen=True
        return True
    else:
        while True:
            print("\nThe Item Shop is already open. Are you sure you want to use the Key of Eons? (Y/N): ")
            sel = input("> ").strip().lower()
            if sel not in ("y", "yes", "n", "no"):
                print("Invalid input. Please enter Y or N.")
                continue
            elif sel in ("y", "yes",""):
                asterisks(tw)("You turn the Key of Eons. Your items disappear, and the Item Shop is still open.")
                keyflag=True
                for item in inventory:
                    item.sell(1)              # sell item at 1 times value
                keyflag=False
                shopOpen = True
                return True
            elif sel in ("n", "no"):
                print("\nYou decide not to use the Key of Eons. The Item Shop remains open.")
                return False
KeyOfEons=ITEM("Key of Eons","Sell all your items at their full value, then re-open the shop.",KoE,0)

def Shield():
    global shieldflag
    if shieldflag==True:
        asterisks(tw)("You hold up the Shield of Eons, bracing yourself...")
        shieldflag=False
        return True
    else:
        print("Activation failed. You already have a Shield of Eons active.")
        return False
def shieldcheck():   # in round()
    if shieldflag==True:
        print("You are wielding the Shield of Eons. The next time you lose a round, you will lose no money.")
def shieldact():     # in lose()
    global shieldflag, bet
    if shieldflag==True:
        print("Your Shield of Eons shields your chips from the Dealer's greedy hands-- and shatters.")
        bet=0
        shieldflag=False
        return
ShieldOfEons=ITEM("Shield of Eons","The next time you lose a hand, you lose no money.",Shield,10)

def LS():
    global bet,bal, sharkflag, sharkmoney
    if sharkflag==False:
        asterisks(tw)("You call up your local loan shark.")
        slow_tw('The Loan Shark: "Yeah, I can front you some action..."')
        sharkmoney = 2*max_bet
        sharkflag=True
        bal += sharkmoney
        asterisks(tw)(f"The Loan Shark lends you ${sharkmoney}. You have 5 rounds until he collects.")
        return True
    else:
        print("Activation failed. You've already borrowed from the Loan Shark-- don't get in over your head.")
        return False
def loansharkcheck():
    global sharkflag, bal, sharkcnt, sharkmoney
    if sharkflag==True:
        sharkcnt+=1
        if sharkcnt==4:
            tw('\nThe Loan Shark calls you. "You got one more round til I come get my money.')
        elif sharkcnt==5:
            asterisks(tw)('\nThe Loan Shark appears with his guys. "Uhhhh, you forgetting something?')
            bal -= sharkmoney
            sharkflag=False
            tw(f"\nThe Loan Shark's guys shake you down for ${sharkmoney}. You now have ${bal}.")
LoanShark=ITEM("Loan Shark","Receive money equal to double the current maximum bet. You have to pay it back in 5 rounds.",LS,0)

investment=ITEM("401k","Buy for half the current maximum bet value, sell later for half the maximum bet value.",None,int(max_bet/2) )

def SR():
    global deck, Gy
    if len(deck)>0:
        asterisks(tw)(f"You shave the {deck[0]} off the top of the deck.")
        deck[0].discard(deck)
    else:
        redeck()
        asterisks(tw)(f"You shave the {deck[0]} off the top of the deck.")
        deck[0].discard(deck)
    return True
ShavingRazor=ITEM("Shaving Razor","Discard one card from the top of the deck.",SR,5)

def GB():
    global inventory
    if len(inventory)==3:
        inventory.append(R.choice(itemlist))
    elif len(inventory)==2:
        for _ in range(2):
            inventory.append(R.choice(itemlist))
    elif len(inventory)==1:
        for _ in range(3):
            inventory.append(R.choice(itemlist))
    asterisks(tw)(f"You open the Gift Bag. Your inventory now consists of: {inventory[0]}, {inventory[1]}, and {inventory[2]}")
    return True
GiftBag=ITEM("Gift Bag","Fill your inventory with random items.",GB,15)

def MM():
    if len(player.hand)==2:
        asterisks(tw)("WHAM! You activate the Mulligan Mallet.")
        player.clearhand()
        for _ in range(2):
            player.draw()
        tw("\nYou have discarded your old hand and received two new cards.")
        return True
    else:
        print("Activation failed. You can only use this item while holding two cards.")
        return False
MulliganMallet=ITEM("Mulligan Mallet","Discard your hand and redraw. Only usable when you have two cards.",MM,5)

def SE():
    global deck
    target=search("2")
    if target!=None:
        asterisks(tw)("You activate your Snake Eye.")
        player.hand.append(target)
        target.discard(deck)
        print(f"You have added the {target} to your deck.")
        return True
    else:
        print("Activation failed. There are no 2's currently in the deck.")
        return False
SnakeEye = ITEM("Snake Eye", "Draw a 2 from the deck.", SE, 5)

def WM():
    global wolfflag
    if wolfflag == True:
        print("You are already wearing a Wolf Medallion.")
        return False
    else:
        asterisks(tw)("You put the Wolf Medallion around your neck.")
        wolfflag=True
        return True
def wolfcheck():
    global wolfflag
    if wolfflag==True:
        if player.score+deck[0].value>21:
            asterisks(print)("\nYour Wolf Medallion hums-- danger is near.\nThe medallion loses its magical potency, and you toss it.")
            wolfflag=False
            return True
        else:
            print("\nYou are wearing the Wolf Medallion. The next time drawing a card would cause you to bust, you will be notified.")
    else: return False
WolfMedallion=ITEM("Wolf Medallion","After activating: the next time that drawing would cause you to bust out, you are alerted, once.",WM,10)

def CoB():
    global deck
    card1 = search("Hearts") or search("Diamonds")
    if not card1:
        print("Activation failed. There are not enough red cards in the deck.")
        return False
    card1.discard(deck)
    card2 = search("Hearts") or search("Diamonds")
    if not card2:
        deck.append(card1)  # put the first card back, it was removed to keep it from coming up again in search()
        print("Activation failed. There are not enough red cards in the deck.")
        return False

    player.hand.append(card1)
    player.hand.append(card2)
    card2.discard(deck)

    asterisks(tw)("You hesitantly take a sip from the Cup of Blood. Turns out it's not actually blood, but a dry red wine.")
    tw(f"\nYou draw the {card1} and the {card2}.")
    tw(f"Your hand now consists of the {player.hand}.")

    drawn_cards = [card1, card2]
    tw("\nChoose a card to discard:")
    for i, card in enumerate(drawn_cards, 1):
        print(f"{i}. {card}")

    while True:
        tw("Enter choice or card name:")
        sel = input("> ").strip()
        if sel.isdigit():
            index = int(sel) - 1
            if 0 <= index < len(drawn_cards):
                drawn_cards[index].discard(drawn_cards)
                break
            else:
                print("Invalid number. Try again.")
        else:
            found = False
            for card in drawn_cards:
                if str(card).lower() == sel.lower() or getattr(card, "name", "").lower() == sel.lower():
                    card.discard(drawn_cards)
                    found = True
                    break
            if found:
                break
            else:
                print("Card not found. You must choose one of the two cards you drew from Cup of Blood's effect.")
    return True
CupOfBlood = ITEM("Cup of Blood",f"Draw two {RED}red{RESET} cards from the deck, then discard one of them.",CoB,10)

def CoI():
    global deck
    card1 = search("Spades") or search("Clubs")
    if not card1:
        print("Activation failed. There are not enough black cards in the deck.")
        return False
    card1.discard(deck)
    card2 = search("Spades") or search("Clubs")
    if not card2:
        deck.append(card1)  # put the first card back, it was removed to keep it from coming up again in search()
        print("Activation failed. There are not enough black cards in the deck.")
        return False

    player.hand.append(card1)
    player.hand.append(card2)
    card2.discard(deck)

    asterisks(tw)("You hesitantly take a sip from the Cup of Ink, trying not to barf.")
    tw(f"\nYou draw the {card1} and the {card2}.")
    tw(f"Your hand now consists of the {player.hand}.")

    drawn_cards = [card1, card2]
    tw("\nChoose a card to discard:")
    for i, card in enumerate(drawn_cards, 1):
        print(f"{i}. {card}")

    while True:
        tw("Enter choice or card name:")
        sel = input("> ").strip()
        if sel.isdigit():
            index = int(sel) - 1
            if 0 <= index < len(drawn_cards):
                drawn_cards[index].discard(drawn_cards)
                break
            else:
                print("Invalid number. Try again.")
        else:
            found = False
            for card in drawn_cards:
                if str(card).lower() == sel.lower() or getattr(card, "name", "").lower() == sel.lower():
                    card.discard(drawn_cards)
                    found = True
                    break
            if found:
                break
            else:
                print("Card not found. You must choose one of the two cards you drew from Cup of Ink's effect.")
    return True
CupOfInk=ITEM("Cup of Ink", f"Draw two {BLUE}black{RESET} cards from the deck, then discard one.", CoI, 10)

def MH():
    asterisks(tw)("You activate Mystical Hats.")
    print(f"Your cards are: {player}")
    ptarget = R.choice(player.hand)
    dtarget = R.choice(dealer.hand)
    player.hand.append(dtarget)
    dealer.hand.remove(dtarget)
    dealer.hand.append(ptarget)
    player.hand.remove(ptarget)

    tw(f"You have swapped your {ptarget} with the Dealer's {dtarget}.")
    return True
MagicalHat=ITEM("Mystical Hats","Swap a random card of yours with a random one of the Dealer's.",MH,10)

def CM():
    if dealer.hand[0].rank=="King":
        asterisks(tw)("You activate Check-Mate. Your opponent's King is toast.")
        dealer.hand[0].discard(dealer.hand)
        dealer.hand.insert(0,deck[0])
        del deck[0]
        return True
    else:
        print("Activation failed. Your opponent's first card is not a King.")
        return False
Checkmate=ITEM("Checkmate","If the Dealer's first card is a King, destroy it, then replace it with a card from the deck.",CM,5)

def GF():
    asterisks(tw)("You activate Go-Fish.")
    tw('The Dealer: "No, this is the BLACKJACK table, not the-- oh, whatever."')
    print("\nGuess the value of the Dealer's second card:")

    if len(dealer.hand) < 2:
        print("Activation failed. The Dealer must have at least two cards to play Go Fish.")
        return False

    while True:
        inp = input("> ").strip().lower()
        if inp in ("ace", "a"):
            guess = 11          # or 1, depending on how your Card.value works
        elif inp.isdigit() and 2 <= int(inp) <= 11:
            guess = int(inp)
        else:
            print("Invalid guess. You must guess a number between 2 and 11 (or 'ace'/'a').")
            continue
        if guess == dealer.hand[1].value:
            tw(f"\n{YELLOW}Correct!{RESET}")
            tw(" ! Gift Bag added to inventory !")
            inventory.append(GiftBag)
            tw(" ! 401k added to inventory !")
            inventory.append(investment)
            return True
        else:
            tw("\nGo Fish.")
            player.draw()
            return True
GoFish=ITEM("Go-Fish","Guess the value of the Dealer's second card. If you are correct, you will receive a big reward. If not, draw a card.",GF,20)

def GBf():
    global bal,bet
    asterisks(tw)("You activate Ground Beef.")
    bal += bet
    betset()
    return True
GroundBeef=ITEM("Ground Beef","Place a new bet to raise or lower the 'steaks.'",GBf,5)

def Sh():
    spades = [card for card in deck if card.suit=="Spades"]
    if not spades:
        print(f"Activation failed. There are no more {BLUE}Spade{RESET} cards in the deck")
        return False
    else:
        dig = R.choice(spades)
        player.hand.append(dig)
        tw(f"You have drawn the {dig}.")
        return True
Shovel=ITEM("Shovel",f"Draw a random {BLUE}Spade{RESET} card.",Sh,10)

def GoldSh():
    spades = [card for card in deck if card.suit == "Spades"]
    if not spades:
        print(f"Activation failed. There are no {BLUE}Spade{RESET} cards in the deck.")
        return False
    choices = spades[:5]
    tw("Choose a card from the list:")
    for i, card in enumerate(choices, 1):
        print(f"{i}. {card}")
    while True:
        inp = input("> ").strip()
        if not inp.isdigit():
            print("Invalid selection. Enter a number.")
            continue
        sel = int(inp)
        if 1 <= sel <= len(choices):
            choice = choices[sel - 1]
            deck.remove(choice)
            player.hand.append(choice)
            tw(f"You have added {choice} to your hand.")
            return True
        else:
            print(f"Please choose a number between 1 and {len(choices)}.")
GoldenShovel=ITEM("Golden Shovel",f"View up to 5 {BLUE}Spade{RESET} cards from the deck, choose one of them to add to your hand.",GoldSh,15)

def GP():
    if len(dealer.hand)<2:
        print("Activation failed. The Dealer must have at least two cards to play Go-Pher.")
        return False
    else:
        asterisks(tw)("You activate Go-pher.")
        tw('The Dealer: "Just making stuff up now."')
        print("\nGuess the suit of the Dealer's second card:  (S/H/C/D)")
        guess = input("> ").strip().lower()
        while True:
            if guess in ["s","spades","spade","h","hearts","heart","c","clubs","club","d","diamonds","diamond"]:
                tw(f"\n{YELLOW}Correct!{RESET}")
                tw(" ! Ground Beef added to inventory !")
                inventory.append(GroundBeef)
                tw(" ! Shovel added to inventory !")
                inventory.append(Shovel)
                tw(" ! Rock added to inventory !")
                inventory.append(Rock)
                return True
            else:
                print("Invalid guess. Please enter a suit name or initial. (Spades/Hearts/Clubs/Diamonds)")
                continue
GoPher=ITEM("Go-pher","Guess the suit of the Dealer's second card. If you are correct, you will receive a reward. If not, draw a card.",GP,15)

def Joke():
    global jimboflag
    asterisks(tw)("You activate Jimbo.")
    tw("\nA meddlesome Joker has been shuffled into the deck. Whoever draws it wins that round.")
    deck.append(Joker)
    R.shuffle(deck)
    jimboflag=True
    return True
Jimbo=ITEM("Jimbo",f"Shuffle a {Joker} into the deck. Whoever draws it wins that round.\n*Joker cards have no score value and no suit.",Joke,10)

def BPack():
    global holoflag
    asterisks(tw)("You open your Booster Pack.")
    tw("\nA rare Holo Card has been shuffled into the deck. If you draw it, you'll gain a lot of money.")
    deck.append(Holo)
    R.shuffle(deck)
    holoflag=True
    return True
BoosterPack=ITEM("Booster Pack",f"Shuffle a {Holo} into the deck. If you draw it, you get money equal to the maximum bet.\n*Holo cards have no score value and no suit.",BPack,5)

def Rck():
    asterisks(tw)("You somehow shove a rock into the deck.")
    tw('The Dealer looks completely dumbfounded.')
    deck.append(RockCard)
    R.shuffle(deck)
    return True
Rock=ITEM("Rock","Shuffle a rock into the deck. Whoever draws it cannot draw again for the rest of the round.\n*Rocks have no score value and no suit.",Rck,5)

def NRG():
    asterisks(tw)("You play your Energy Card.")
    player.hand.append(EnergyCard)
    tw("You have added an Energy Card to your hand.")
    return True
Energy=ITEM("Energy Card","Add an Energy Card to your hand. It has a score value of 1.",NRG,5)



# master list to populate shop:
itemlist=[Rock,BoosterPack,Jimbo,GoldenShovel,GoPher,Shovel,GroundBeef,GoFish,Checkmate,SnakeEye,MulliganMallet,GiftBag,investment,LoanShark,ShieldOfEons,HeartOfCards,DiamondInRough,MagicalHat,EyeOfEons,ScaleOfEons,RingOfEons,KeyOfEons,PuzzleOfEons,NecklaceOfEons,WolfMedallion,GolfClub,PotOfNeed,PotOfGrievance,PotOfPiety]

# Registries for save/load
card_registry = {c.name: c for c in deck + [Joker, Holo, RockCard, EnergyCard]}
item_registry = {i.name: i for i in itemlist}


# ============================================================
# 7. Quotes, Betting, Shop & Inventory
# ============================================================

#general functions
def win_quote():
    quotes=["Whaddya want, a boutonniere?",
            "Oh, look at you. All excited.",
            "No round of applause-- Casino's empty.",
            "I'm so proud of you. Don't let this go to your head-- it'll rattle around like a pebble in a bucket.",
            "I'd say you earned this, but we both know luck did 90 percent of the heavy lifting.",
            "Even a broken clock is right twice a day.",
            "Winner, winner, chicken dinner.",
            "What you've just done is one of the most insanely idiotic things I have ever seen. \nAt no point in your rambling, incoherent play were you even close to anything that could be considered a rational thought. \nEveryone in this room is now dumber for having seen it.",
            "You're a can't-lose operator, aren't you, pal? You get it all, don't you?",
            "The House always... oh.",
            "Take the money and bet.",
            "The winner takes it all.",
            "*The Dealer is silent, but slowly, begrudgingly tips a thumb up.*",
            "Well done.",
            "Well played.",
            "Is it morning yet?",
            "Ever gonna let ME win?",
            "Winner, WINNER! We've got a winner here! ...See, nobody cares.",
            "Dumb luck.",
            "Beginners' luck.",
            "You're welcome.",
            "With great money comes great blackjack.",
            "We have a winner.",
            "Victory is yours, this time.",
            "How did you do that?",
            "Damn.",
            "I let you have that one.",
            "Oh my god, I'm THROWING!",
            "The Force is strong with this one..."
            ]
    tw(f'\n"{R.choice(quotes)}"\n')

def loss_quote():
    quotes=["You made a wager-- you lost. You made another one-- you lost again. End of story.",
            "It's better to have gambled and lost than to have never gambled at all.",
            "Losing is easy, young man, winning is harder.",
            "Shallow men believe in luck. Strong men believe in cause and effect.",
            "When it rains, it pours.", "At gambling, the deadly sin is to mistake bad play for bad luck.",
            "Destiny is a good thing to accept when it's going your way. When it isn't, don't call it destiny; call it injustice, treachery, or simple bad luck.",
            "bool win = false;",
            "Better luck next time. There will be a next time, won't there?",
            "If at first you don't succeed...",
            "Thank you for your time. And money.",
            "Error 404, victory not found.",
            "You're going to let that stop you?",
            "Why so serious?",
            "All these moments will be lost in time, like tears in rain.",
            "You never know what worse luck your bad luck has saved you from.",
            "No crying in the casino.",
            "I may take your money, but I'll never take your freedom.",
            "All you had to do was win the damned hand, CJ!",
            "I used to be a gambler like you.",
            "When life gives you lemons, don't make lemonade! Make life take the lemons back!",
            "The House always wins.",
            "A loser is you!",
            "All your money are belong to us.",
            'A horse walks out of the casino. The valet says, "Why the long face?"',
            "Winners never quit, and quitters never win, but people who never win and never quit are idiots.",
            "I don't think about you at all.",
            "The loser has to fall.",
            'The Cards will decide your fate." "...I am the Cards.',
            "Don't blame me.",
            "This was a triumph! I'm making a note here: huge success. It's hard to overstate my satisfaction.",
            "You're not a bad person... you just have bad luck.",
            "Checkmate.",
            "Thank you for gambling with us.",
            "None leave the slaughterhouse-- not alive!",
            "You either die a hero, or live long enough to lose all your money at Blackjack.",
            "Gonna cry?"
            ]
    tw(f'\n"{R.choice(quotes)}"\n')

def tie_quote():
    quotes=["I'm paid by the hour.",
            "Did you just say a draw is worse than a loss? Don't be... pushy.",
            "Stalemate.",
            "Push."
            "Tie.",
            "Draw. As in tie, not draw a card.",
            "Blah!",
            "Anticlimatic-- nice going.",
            "BOOORRRINGGGG.",
            "I just saved you from losing. How about a 'thank you'?"
    ]
    tw(f'\n"{R.choice(quotes)}"\n')

def again_quote():
    quotes=["Again.",
            "Another.",
            "Let's go again.",
            "Let's continue.",
            "Let's keep going.",
            "More.",
            "MORE!!!!",
            "THE CYCLE CONTINUES.",
            "Don't quit while you're behind. Or ahead. Never quit.",
            "Keep calm and gamble on.",
            "I'm paid by the hour.",
            "May the Force be with you.",
            "A deck is like a box of chocolates. You never know what you're gonna get."
            "Keep your friends close, and your cards closer.",
            "You've got to ask yourself one question: 'Do I feel lucky?' Well, do you, punk?",
            "Go ahead. Make my day.",
            "All we have to decide is what to do with the time that is given us. You should gamble some more.",
            "Greed, for lack of a better word, is good.",
            "THIS IS NOT AN EXIT.",
            "A million dollars isn't cool. You know what's cool? A billion dollars.",
            "Decks are like onions. Onions have layers, decks have layers.",
            "I have all the characteristics of a human being: flesh, blood, skin, hair; but not a single, clear, identifiable emotion, except for greed. \nDisgust? No, I don't judge people-- bad for business.",
            "What are you waiting for, Chinese New Year? Go, go, go!",
            "A true friend never tells you to stop doing what you enjoy."
            ]
    tw(R.choice(quotes)+"\n")


def balprint():
    tw(f"Your current balance: {GREEN}${bal}{RESET}")

def betset():
    global bal, bet, max_bet
    while True:
        balprint()
        print(f"\nHow much would you like to bet?  MAX: ${max_bet}")
        dollar = input("> ").strip()

        if not dollar.isdigit():                                                  # invalid inputs
            print("Invalid input. Type a valid dollar amount to bet.")
            continue

        bet = int(dollar)
        if bet > bal:                                                             # invalid bets
            print(f"You cannot bet ${bet}. You only have ${bal} available.")
            continue
        if bet <= 0:
            print("Your bet must be greater than $0.")
            continue
        if bet > max_bet:
            print(f"Your bet cannot exceed the current maximum bet of ${max_bet}.")
            continue

        print(f"Your bet for this hand will be ${bet}. Is that correct? (Y/N)")   # confirm valid bet
        conf = input("> ").strip().lower()

        if conf in ("yes", "y",""):
            bal-=bet
            print("Bet locked in. Let's play.\n")
            break
        else:
            print("Let's adjust your bet.")
            continue

def shopstatus():
    if shopOpen==True:
        tw(f"\nThe Item Shop is {GREEN}open{RESET}. Enter 'Shop' to see what's available.")
        return True
    else:
        tw(f"\nThe Item Shop is {RED}closed.{RESET}")
        return False
def shop():
    global shopOpen, inventory, bal

    shop_items = R.sample(itemlist,3)
    shop_items.append(ShavingRazor)
    shop_items[0].sold=False
    shop_items[1].sold=False
    shop_items[2].sold=False
    shop_items[3].sold=False

    while True:
        print(tilda)
        tw(f"\t{GREEN}~~~ The Item Shop ~~~{RESET}\n")

        for i, item in enumerate(shop_items, 1):       # list shop items
            sold_label = " ~ SOLD ~ " if item.sold else ""
            print(f"{i}. {sold_label}{item.name} - Price: ${item.value} - {item.desc()}")
        print("\n")
        balprint()
        tw("\nEnter the item number or name to buy.")
        tw("Enter 'Exit' to leave the shop.")
        sel = input("> ").lower().strip()

        if sel == "exit" or sel=="":
            while True:
                print("Are you sure you want to leave the shop? You won't be allowed to enter again until next round. (Y/N)")
                exitconf = input("> ").lower().strip()
                if exitconf in ("y","yes",""):
                    shopOpen = False
                    print(tilda)
                    return
                else:
                    break

        choice = None

        if len(inventory)>=3:
            print("Nope. Your inventory is full.")
            continue

        if sel.isdigit():
            index = int(sel) - 1
            if 0 <= index < len(shop_items):
                choice = shop_items[index]
        else:
            for item in shop_items:
                if item.name.lower() == sel:
                    choice = item
                    break

        if choice is None:
            tw("Item not found.")
            continue

        if choice.sold:
            tw("You already bought that.")
            continue

        if bal < choice.value:
            tw(f"You don't have enough money. You need ${choice.value} to buy that.")
            continue
        bal -= choice.value
        choice.sold = True
        tw(f"\nYou bought the {choice.name} for ${choice.value}.")
        print(f"Remaining balance: ${bal}")
        inventory.append(choice)

def inv():
    while True:
        if len(inventory) == 0:
            print("\nYou have no items.")
            return

        tw(f"\n~~~~ {MAGENTA}Your Items{RESET} ~~~~")
        for i, item in enumerate(inventory, 1):
            print(f"{i}. {item} - {item.itemdesc}")
        tw(f"\nYour balance: ${bal}")
        print("\nEnter the number of the item you want to select (or 'exit' to go back):")
        sel = input("> ").strip().lower()

        if sel in ("exit",""):
            return

        if not sel.isdigit() or not "exit" or "":
            print("Please enter a valid number or 'exit'.")
            continue

        index = int(sel) - 1

        if 0 <= index < len(inventory):
            item = inventory[index]

            # use or sell prompt
            while True:
                print(f"\nYou selected: {MAGENTA}{item}{RESET}")
                print("1. Use - Activate the item's effect, then lose the item.")
                print("2. Sell - Sell the item for half its value.")
                print("3. Back")

                action = input("> ").strip().lower()

                if action in ("1", "use",""):
                    item.use()
                    break  # back to inventory list
                elif action in ("2", "sell"):
                    if item==investment:
                        item.sell(1)
                        break
                    else:
                        item.sell(0.5)
                        break  # back to inventory list
                elif action in ("3", "back", "exit"):
                    break
                else:
                    print("Invalid action. Please choose Use, Sell, or Back.")
        else:
            print("Invalid selection.")

# round outcomes, will be returned to break round()'s while loop, go to next round
def win():
    global wincnt, bal, bet
    wincnt+=1
    tw(f"\n{YELLOW}{BOLD}You win!{RESET}")

    if BONflag==True:
        print(f"\n{GREEN}The '_______ or Nothing' effect of your item activates. Your winnings are multiplied.{RESET}")
        winnings = BONmult*bet
    else:
        winnings = 2*bet
    bal += winnings
    tw(f"\nYou bet {GREEN}${bet}.{RESET} You have won {GREEN}${winnings}{RESET}.")
    balprint()
    win_quote()
    bet=0

def lose():
    global losscnt, bal, bet, shieldflag, BONflag, BONmult
    losscnt+=1
    tw(f"\n{RED}{BOLD}You lose.{RESET}")

    shieldact()

    if BONflag==True:
        tw("The '_______ or Nothing' effect of your item activates. You'll lose no money from this hand.")
        bal += bet
        BONflag = False
        BONmult = 1

    balprint()
    loss_quote()
    bet=0

def push():
    global bal, bet
    tw(f"\n{GREEN}{BOLD}Push.{RESET}")
    bal+=bet
    tw(f"\nYou receive your bet back.")
    balprint()
    tie_quote()
    bet=0


# ============================================================
# 8. Save / Load System
# ============================================================

def save_game(filename="blackjack_save.json"):
    """Save current game state to a JSON file."""
    global bal, bet, max_bet, shopOpen, roundcnt, wincnt, losscnt
    global BONflag, BONmult, eoeflag, ringflag, wolfflag, shieldflag
    global sharkflag, sharkmoney, sharkcnt, keyflag, jimboflag, holoflag
    global inventory, deck, Gy, player, dealer

    # Flatten Gy in case it contains nested lists from clearhand
    gy_cards = []
    for item in Gy:
        if isinstance(item, list):
            gy_cards.extend(item)
        else:
            gy_cards.append(item)

    state = {
        "bal": bal,
        "bet": bet,
        "max_bet": max_bet,
        "shopOpen": shopOpen,
        "roundcnt": roundcnt,
        "wincnt": wincnt,
        "losscnt": losscnt,
        "BONflag": BONflag,
        "BONmult": BONmult,
        "eoeflag": eoeflag,
        "ringflag": ringflag,
        "wolfflag": wolfflag,
        "shieldflag": shieldflag,
        "sharkflag": sharkflag,
        "sharkmoney": sharkmoney,
        "sharkcnt": sharkcnt,
        "keyflag": keyflag,
        "jimboflag": jimboflag,
        "holoflag": holoflag,
        "deck": [c.name for c in deck],
        "Gy": [c.name for c in gy_cards],
        "player_hand": [c.name for c in player.hand],
        "dealer_hand": [c.name for c in dealer.hand],
        "inventory": [item.name for item in inventory],
    }

    try:
        with open(filename, "w") as f:
            json.dump(state, f, indent=2)
        tw(f"\n{GREEN}Game saved to {filename}.{RESET}")
        return True
    except Exception as e:
        tw(f"\n{RED}Failed to save game: {e}{RESET}")
        return False


def load_game(filename="blackjack_save.json"):
    """Load game state from a JSON file. Returns True on success."""
    global bal, bet, max_bet, shopOpen, roundcnt, wincnt, losscnt
    global BONflag, BONmult, eoeflag, ringflag, wolfflag, shieldflag
    global sharkflag, sharkmoney, sharkcnt, keyflag, jimboflag, holoflag
    global inventory, deck, Gy, player, dealer

    if not os.path.exists(filename):
        tw(f"\n{RED}No save file found at {filename}.{RESET}")
        return False

    try:
        with open(filename, "r") as f:
            state = json.load(f)

        bal = state.get("bal", 100)
        bet = state.get("bet", 0)
        max_bet = state.get("max_bet", 100)
        shopOpen = state.get("shopOpen", False)
        roundcnt = state.get("roundcnt", 0)
        wincnt = state.get("wincnt", 0)
        losscnt = state.get("losscnt", 0)

        BONflag = state.get("BONflag", False)
        BONmult = state.get("BONmult", 1)
        eoeflag = state.get("eoeflag", False)
        ringflag = state.get("ringflag", False)
        wolfflag = state.get("wolfflag", False)
        shieldflag = state.get("shieldflag", False)
        sharkflag = state.get("sharkflag", False)
        sharkmoney = state.get("sharkmoney", 0)
        sharkcnt = state.get("sharkcnt", 0)
        keyflag = state.get("keyflag", False)
        jimboflag = state.get("jimboflag", False)
        holoflag = state.get("holoflag", False)

        # Rebuild deck
        deck.clear()
        for name in state.get("deck", []):
            if name in card_registry:
                deck.append(card_registry[name])
            else:
                print(f"Warning: unknown card '{name}' skipped in deck.")

        # Rebuild Gy
        Gy.clear()
        for name in state.get("Gy", []):
            if name in card_registry:
                Gy.append(card_registry[name])

        # Rebuild hands
        player.hand.clear()
        for name in state.get("player_hand", []):
            if name in card_registry:
                player.hand.append(card_registry[name])

        dealer.hand.clear()
        for name in state.get("dealer_hand", []):
            if name in card_registry:
                dealer.hand.append(card_registry[name])

        # Rebuild inventory
        inventory.clear()
        for name in state.get("inventory", []):
            if name in item_registry:
                inventory.append(item_registry[name])
            else:
                print(f"Warning: unknown item '{name}' skipped.")

        tw(f"\n{GREEN}Game loaded from {filename}.{RESET}")
        balprint()
        tw(f"Round: {roundcnt} | Wins: {wincnt} | Losses: {losscnt}")
        if player.hand:
            tw(f"Your current hand: {player} (score: {player.score})")
        if dealer.hand:
            if eoeflag:
                tw(f"Dealer hand: {dealer}")
            else:
                tw(f"Dealer shows: {dealer.hand[0]}")
        return True
    except Exception as e:
        tw(f"\n{RED}Failed to load game: {e}{RESET}")
        return False


# ============================================================
# 9. Core Game Logic (`gameover` + `round`)
# ============================================================

def gameover():
    slow_tw(f'\n{RED}...The Dealer looks at you grimly."{RESET}')
    tw('"You`re broke," he says. "I thought you would be more fun. Get out of here, deadbeat."')
    tw("The trapdoor beneath you opens up, and you barely hear your own scream as you plummet into the void.")
    slow_tw(f"\n{YELLOW}{BOLD}Thanks for playing.{RESET}\n")


def round():
    global bet, max_bet, bal, roundcnt, shopOpen, sharkflag, sharkmoney, sharkcnt,holoflag,jimboflag

    #reset everything
    shopOpen=True
    player.clearhand()
    dealer.clearhand()
    eoeflag=False


    # adjust max bet every 5 wins
    if roundcnt > 1 and roundcnt % 5 == 0:
        max_bet = int(max_bet * 1.5)
        asterisks(fast_tw)(f"\n {GREEN}! The maximum bet is now ${max_bet}. !{RESET}")

    # entire round sequence
    while True:
        roundcnt+=1
        print(tilda)
        tw(f"\t{YELLOW}~~~  Round {roundcnt}  ~~~{RESET}")
        print(tilda)

        betset()

        # inital draws
        player.draw()

        dealer.draw()
        player.draw()
        if len(deck)==0:
            redeck()
        if Rock not in dealer.hand:
            dealer.hand.append(deck[0])            # draw() does not account for dealer's hidden card, draw() reveals what's drawn
            tw("The Dealer draws a hidden card.")
            del deck[0]

        #check for blackjacks
        if player.score == 21 and dealer.score == 21:
            slow_tw(f"\nThe Dealer flips his hidden card: the {dealer.hand[1]}.")
            tw(f"{BLUE}\nYou both have Blackjack!{RESET}")
            tw('\n"The Dealer: "Are you kidding me!?"')

            # pot of grievance quick play
            pog_item = next((item for item in inventory if item.name == "Pot of Grievance"), None)

            if pog_item is not None:
                while True:
                    tw("\nYou have a Pot of Grievance. Would you like to use it right now? (Y/N)")
                    tw('\nThe Dealer: "ARE YOU SERIOUS!?!?"')
                    sel = input("> ").strip().lower()

                    if sel in ("yes", "y"):
                        pog_item.use()
                        if dealer.score == 21:
                            slow_tw(f"\nThe Dealer's Blackjack stands. His cards are {dealer}.")
                            tw("He looks relieved.")
                            return push()
                        tw("\nThe Dealer's Blackjack is broken!")
                        if player.score == 21:
                            tw("Blackjack!")
                            return win()
                        break

                    elif sel in ("no", "n"):
                        return push()
                    else:
                        tw("Invalid input. Please enter Y or N.")

            return push()
        elif player.score == 21:
            tw("\nBlackjack!!!")
            tw("\nThe Dealer slams his palm on the table, shakes his head.")
            return win()
        elif dealer.score == 21:
            slow_tw(f"\nThe Dealer flips his hidden card: the {dealer.hand[1]}.")
            tw(f"\nThe Dealer has Blackjack.")
            tw("\nThe Dealer: 'Oof, bad luck! Ha, ha.'")

            # 1. Find the actual item instance in inventory
            pog_item = next((item for item in inventory if item.name == "Pot of Grievance"), None)

            if pog_item is not None:
                while True:
                    tw("You have a Pot of Grievance. Would you like to use it right now? (Y/N)")
                    tw('The Dealer: "Are you serious!?!?"')
                    sel = input("> ").strip().lower()

                    if sel in ("yes", "y"):
                        pog_item.use()
                        if dealer.score == 21:
                            slow_tw(f"The Dealer draws the {dealer.hand[0]}.")
                            tw("\nThe Dealer's Blackjack stands!")
                            return lose()
                        tw("\nThe Dealer's Blackjack is broken!")
                        tw('The Dealer: "I do NOT believe this!"')
                        break
                    elif sel in ("no", "n"):
                        return lose()
                    else:
                        tw("Invalid input. Please enter Y or N.")
                break     # continue to normal round menu

            else:    # player doesn't have PoG
                return lose()

        # other checks
        while True:
            if holoflag==True:
                if Holo in player.hand:
                    asterisks(print)(f"You have drawn the {Holo}!")
                    holoflag=False
                    bal += max_bet
                    print(f"\nYou have received ${max_bet}!")
                elif Holo in dealer.hand:
                    print(f"\nThe Dealer has drawn the {Holo}!")
                    tw('The Dealer: "Well, well, well!"')
                    tw("He tears it in half and draws a new card.")
                    dealer.hand.remove(Holo)
                    dealer.hand.append(deck[0])

            # alternate win/lose conditions

            if jimboflag==True:
                if Joker in player.hand:
                    asterisks(print)(f"You have drawn the {Joker}!")
                    return win()
                elif Joker in dealer.hand:
                    tw('The Dealer: "Wanna hear a joke?"')
                    asterisks(print)(f"The Dealer has drawn the {Joker}.")
                    tw('The Dealer: "Hah!"')
                    return lose()

            # player turn

            print(f"\nYour cards are the {player}.")
            print(f"Your hand's score is {YELLOW}{player.score}{RESET}.")
            # display dealer's hand
            if eoeflag==True:
                print(f"\nThe Dealer has the {dealer.hand[0]} and the {dealer.hand[1]}.")
                print(f"The Dealer's hand score is {dealer.score}.")
            else:
                print(f"\nThe Dealer has the {dealer.hand[0]} and a hidden card.")

            shopstatus()

            tw(f"\n\t{MAGENTA}~~~ Your Turn ~~~{RESET}")
            fast_tw("\n1. Hit - Draw a card from the deck")
            fast_tw("2. Stay - End your turn")
            fast_tw("3. Items - View, use, or sell items you've purchased")
            if shopOpen==True:
                fast_tw("4. Shop - Enter the Item Shop")
            fast_tw("5. Save - Save current game state")

            wolfcheck()
            ringcheck()
            shieldcheck()

            tw("\nChoose an option by number or name.")
            choice = input("> ").strip().lower()

            if choice in ("1", "hit", "h"):
                if player.score>21:
                    tw("You cannot hit on a busted hand. You may still visit the shop or use an item, if you wish.")
                else:
                    player.draw()
            elif choice in ("2", "stay"):
                tw("You have chosen to stay.")
                tw(f"Your hand's score is {YELLOW}{player.score}{RESET}.")
                if player.score > 21:
                    tw("Bust.")
                    return lose()
                break
            elif choice in ("3", "items","i"):
                inv()
            elif shopOpen == True and choice in ("4", "shop","s"):
                shop()
            elif choice in ("5", "save"):
                save_game()
            else:
                # Catches strings that don't match, or an input of "4" while the shop is closed
                tw("Invalid selection. Please choose a valid option.")
            # continues the while loop until stay is selected

        # after stay: dealer's turn
        tw('\nThe Dealer: "My turn."')
        if eoeflag==True:
            tw(f"\nThe Dealer has the {dealer.hand[0]} and the {dealer.hand[1]}.")
            tw(f"\nThe Dealer's hand score is {RED}{dealer.score}{RESET}.")
        else:
            if dealer.score >=18:
                tw(f"\nThe Dealer has the {dealer.hand[0]}.")
                slow_tw(f"He flips his hidden card: the {dealer.hand[1]}.")
                tw(f"\nThe Dealer's hand score is {RED}{dealer.score}{RESET}.")
            else:
                tw(f"\nThe Dealer has the {dealer.hand[0]}.")
                tw(f"He flips his hidden card: the {dealer.hand[1]}.")
                tw(f"\nThe Dealer's hand score is {RED}{dealer.score}{RESET}.")

        while True:
            if dealer.score > 21:
                tw(f"\n{GREEN}The Dealer busts!{RESET}")
                return win()
            elif dealer.score == 17 and dealer.is_soft:
                if RockCard not in dealer.hand:
                    tw("\nThe Dealer has a soft 17 and hits.")
                    dealer.draw()
                    continue
                else:
                    break
            elif dealer.score >= 17:
                tw(f"\nThe Dealer stays on {dealer.score}.")
                break
            else:
                if RockCard not in dealer.hand:
                    tw(f"\nThe Dealer has {dealer.score} and hits.")
                    dealer.draw()
                else:                                      # continue until dealer stays
                    break

        # calc scores
        pdif = 21-player.score
        ddif = 21-dealer.score
        if pdif > ddif:
            tw(f"Your score is {player.score}. The Dealer's score is {dealer.score}.")
            return lose()
        elif pdif == ddif:
            tw(f"Your score is {player.score}. The Dealer's score is {dealer.score}.")
            return push()
        elif pdif < ddif:
            tw(f"Your score is {player.score}. The Dealer's score is {dealer.score}.")
            return win()


# ============================================================
# 10. Start the Game
# ============================================================

R.shuffle(deck)

# Optional load at start
if os.path.exists("blackjack_save.json"):
    tw("\nA previous save was found.")
    while True:
        ans = input("Load saved game? (Y/N): ").strip().lower()
        if ans in ("y", "yes", ""):
            if load_game():
                break
            else:
                tw("Starting a new game instead.")
                break
        elif ans in ("n", "no"):
            tw("Starting a new game.")
            break
        else:
            print("Please enter Y or N.")

while True:
    round()
    loansharkcheck()
    if bal <= 0:
        gameover()
        break
