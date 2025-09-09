import unittest
from BlackJack import Card, Deck, Hand, BlackjackGame  # match your filename exactly


def scripted_deck(*cards):
    """
    Create a deck that yields cards from left to right as draws happen.
    Deck.draw() pops from the END, so we store the sequence reversed.
    """
    return Deck(cards=list(cards)[::-1])


class TestHandValues(unittest.TestCase):
    def test_ace_adjustment_single(self):
        h = Hand()
        h.add(Card("A", "♠"))
        h.add(Card("9", "♣"))
        self.assertEqual(h.total(), 20)
        self.assertFalse(h.is_bust())

    def test_ace_adjustment_multiple(self):
        h = Hand()
        h.add(Card("A", "♠"))
        h.add(Card("A", "♥"))
        h.add(Card("9", "♣"))
        self.assertEqual(h.total(), 21)

    def test_bust_with_aces_demoted(self):
        h = Hand()
        h.add(Card("A", "♠"))
        h.add(Card("9", "♣"))
        h.add(Card("K", "♦"))
        self.assertEqual(h.total(), 20)
        self.assertFalse(h.is_bust())

    def test_blackjack_detection(self):
        h = Hand()
        h.add(Card("A", "♠"))
        h.add(Card("K", "♦"))
        self.assertTrue(h.is_blackjack())


class TestGameFlow(unittest.TestCase):
    def test_player_blackjack_beats_21(self):
        # Deal order: P, D, P, D
        # Player gets A♠, K♦ -> BJ; Dealer gets 10♣, 9♦ -> 19
        d = scripted_deck(
            Card("A", "♠"), Card("10", "♣"),
            Card("K", "♦"), Card("9", "♦")
        )
        g = BlackjackGame(d)
        g.start_round()
        result, reason = g.outcome()
        self.assertEqual(result, "player")
        self.assertIn("Blackjack", reason)

    def test_push_on_both_blackjack(self):
        d = scripted_deck(
            Card("A", "♠"), Card("K", "♣"),
            Card("K", "♦"), Card("A", "♥")
        )
        g = BlackjackGame(d)
        g.start_round()
        result, _ = g.outcome()
        self.assertEqual(result, "push")

    def test_player_busts(self):
        # Player hits to bust: player 9♠,7♦ then draws 10♠ -> 26
        d = scripted_deck(
            Card("9", "♠"), Card("7", "♣"),
            Card("7", "♦"), Card("8", "♥"),
            Card("10", "♠"),
        )
        g = BlackjackGame(d)
        g.start_round()
        g.player_hit()
        self.assertTrue(g.player.is_bust())
        result, reason = g.outcome()
        self.assertEqual(result, "dealer")
        self.assertIn("Player busts", reason)

    def test_dealer_busts_after_player_stand(self):
        # Player stands; dealer starts 6♦ + 9♥ = 15, draws K♠ -> 25 (bust)
        d = scripted_deck(
            Card("5", "♠"), Card("6", "♦"),
            Card("7", "♣"), Card("9", "♥"),
            Card("K", "♠"),  # dealer draw to bust
        )
        g = BlackjackGame(d)
        g.start_round()
        g.player_stand()
        self.assertTrue(g.dealer.is_bust())
        result, reason = g.outcome()
        self.assertEqual(result, "player")
        self.assertIn("Dealer busts", reason)

    def test_dealer_stands_on_soft_17(self):
        # Dealer gets A♣ + 6♦ = soft 17 and must stand.
        # Player has 9♠ + 7♣ = 16 and stands (via player_stand()).
        d = scripted_deck(
            Card("9", "♠"), Card("A", "♣"),
            Card("7", "♣"), Card("6", "♦"),
            Card("10", "♠"),  # would be next draw if dealer incorrectly hits
        )
        g = BlackjackGame(d)
        g.start_round()
        g.player_stand()
        self.assertEqual(len(g.dealer.cards), 2)  # no draw on soft 17
        result, _ = g.outcome()
        self.assertEqual(result, "dealer")  # dealer 17 beats player 16

    def test_standard_compare(self):
        # Player 20 vs Dealer 18 -> player wins
        d = scripted_deck(
            Card("K", "♠"), Card("9", "♦"),
            Card("Q", "♣"), Card("9", "♥"),
        )
        g = BlackjackGame(d)
        g.start_round()
        g.player_stand()
        result, _ = g.outcome()
        self.assertEqual(result, "player")


if __name__ == "__main__":
    unittest.main()
