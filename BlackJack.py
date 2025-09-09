from dataclasses import dataclass
from typing import List, Optional, Tuple
import random

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
TEN_VALUES = {"10", "J", "Q", "K"}


@dataclass(frozen=True)
class Card:
    rank: str
    suit: str

    def __str__(self) -> str:
        return f"{self.rank}{self.suit}"


class Deck:
    """
    Shufflable deck; can also be initialized with a preset sequence for tests.
    Top of deck is the END of the list so .pop() draws the next card.
    """
    def __init__(self, cards: Optional[List[Card]] = None, *, rng: Optional[random.Random] = None):
        self.rng = rng or random.Random()
        if cards is None:
            self.cards = [Card(rank, suit) for suit in SUITS for rank in RANKS]
            self.shuffle()
        else:
            self.cards = list(cards)

    def shuffle(self):
        self.rng.shuffle(self.cards)

    def draw(self) -> Card:
        if not self.cards:
            self.cards = [Card(rank, suit) for suit in SUITS for rank in RANKS]
            self.shuffle()
        return self.cards.pop()


class Hand:
    def __init__(self):
        self.cards: List[Card] = []

    def add(self, card: Card):
        self.cards.append(card)

    def values(self) -> Tuple[int, bool]:
        """
        Return (best_total, is_soft). Soft=True if at least one Ace is still
        counted as 11 in the best total (i.e., after demotions).
        """
        total = 0
        aces = 0
        for c in self.cards:
            if c.rank == "A":
                total += 11
                aces += 1
            elif c.rank in TEN_VALUES:
                total += 10
            else:
                total += int(c.rank)

        elevens = aces
        while total > 21 and elevens > 0:
            total -= 10
            elevens -= 1

        is_soft = elevens > 0 and total <= 21
        return total, is_soft

    def total(self) -> int:
        return self.values()[0]

    def is_blackjack(self) -> bool:
        return len(self.cards) == 2 and self.total() == 21

    def is_bust(self) -> bool:
        return self.total() > 21

    def __str__(self) -> str:
        return " ".join(str(c) for c in self.cards) + f"  (total {self.total()})"


class BlackjackGame:
    """
    One-player Blackjack against a dealer.
    Dealer stands on ALL 17s (including soft 17).
    """
    def __init__(self, deck: Optional[Deck] = None):
        self.deck = deck or Deck()
        self.player = Hand()
        self.dealer = Hand()
        self.round_over = False

    def start_round(self):
        self.player = Hand()
        self.dealer = Hand()
        self.round_over = False
        # Deal order: player, dealer, player, dealer
        self.player.add(self.deck.draw())
        self.dealer.add(self.deck.draw())
        self.player.add(self.deck.draw())
        self.dealer.add(self.deck.draw())

    def player_hit(self):
        if self.round_over:
            return
        self.player.add(self.deck.draw())
        if self.player.is_bust():
            self.round_over = True

    def player_stand(self):
        if self.round_over:
            return
        self.dealer_play()
        self.round_over = True

    def dealer_play(self):
        # Dealer stands on all 17 (including soft 17)
        while True:
            total, is_soft = self.dealer.values()
            if total < 17:
                self.dealer.add(self.deck.draw())
                continue
            # total >= 17 -> stand (soft 17 also stands)
            break

    def outcome(self) -> Tuple[str, str]:
        """
        Returns (result, reason): result in {'player','dealer','push'}.
        Evaluate blackjacks first, then busts, then totals.
        """
        if self.player.is_blackjack() and self.dealer.is_blackjack():
            return "push", "Both have Blackjack"
        if self.player.is_blackjack():
            return "player", "Player Blackjack"
        if self.dealer.is_blackjack():
            return "dealer", "Dealer Blackjack"

        if self.player.is_bust():
            return "dealer", "Player busts"
        if self.dealer.is_bust():
            return "player", "Dealer busts"

        pt = self.player.total()
        dt = self.dealer.total()
        if pt > dt:
            return "player", f"{pt} vs {dt}"
        if dt > pt:
            return "dealer", f"{dt} vs {pt}"
        return "push", f"Tie at {pt}"


# --- Minimal CLI (optional) ---
def main():
    print("=== Blackjack (Dealer stands on all 17s) ===")
    rng = random.Random()
    deck = Deck(rng=rng)
    game = BlackjackGame(deck)

    while True:
        game.start_round()
        print(f"\nDealer shows: {game.dealer.cards[0]}")
        print(f"Your hand: {game.player}")

        res, why = game.outcome()
        if "Blackjack" in why:
            print(f"Dealer hand: {game.dealer}")
            print(f"Result: {res.upper()} — {why}")
        else:
            while not game.round_over:
                move = input("Hit or Stand? [h/s] ").strip().lower()
                if move.startswith("h"):
                    game.player_hit()
                    print(f"Your hand: {game.player}")
                else:
                    game.player_stand()
                if game.round_over:
                    break

            print(f"Dealer hand: {game.dealer}")
            res, why = game.outcome()
            print(f"Result: {res.upper()} — {why}")

        again = input("Play again? [y/n] ").strip().lower()
        if not again.startswith("y"):
            break


if __name__ == "__main__":
    main()
