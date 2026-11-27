import unittest
from datetime import date

from monster.options_data import _extract_contract_liquidity, _pick_contract
from monster.contract_picker import _rank_lotto_candidates


class NullGreeksTests(unittest.TestCase):
    def setUp(self):
        self.contract = {'symbol': 'TEST', 'strike_price': '101',
                         'expiration_date': '2026-11-27', 'open_interest': 200}
        self.snapshot = {'greeks': None, 'latestQuote': {'bp': 1.0, 'ap': 1.1},
                         'dailyBar': {'v': 100}}

    def test_null_greeks_preserve_quote_and_liquidity(self):
        metrics = _extract_contract_liquidity(self.snapshot, self.contract, 'alpaca')
        self.assertIsNone(metrics['delta'])
        self.assertAlmostEqual(metrics['contract_price'], 1.05)
        self.assertEqual(metrics['open_interest'], 200)
        self.assertEqual(metrics['option_volume'], 100)

    def test_lotto_selection_survives_null_greeks(self):
        selected = _pick_contract({}, [self.contract], {'TEST': self.snapshot},
                                  100, date(2026, 11, 27), 'call', 101, 'LOTTO', {}, 90)
        self.assertEqual(selected, self.contract)

    def test_swing_still_requires_delta(self):
        selected = _pick_contract({}, [self.contract], {'TEST': self.snapshot},
                                  100, date(2026, 11, 27), 'call', 101, 'SWING', {}, 90)
        self.assertIsNone(selected)

    def test_picker_survives_null_greeks(self):
        ranked = _rank_lotto_candidates({}, [self.contract], {'TEST': self.snapshot},
                                       100, date(2026, 11, 27), 'call', 101, {})
        self.assertEqual(len(ranked), 1)

    def test_known_delta_preserved(self):
        self.snapshot['greeks'] = {'delta': 0.35}
        metrics = _extract_contract_liquidity(self.snapshot, self.contract, 'alpaca')
        self.assertEqual(metrics['delta'], 0.35)


if __name__ == '__main__':
    unittest.main()
