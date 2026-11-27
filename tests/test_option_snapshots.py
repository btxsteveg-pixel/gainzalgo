import unittest
from unittest.mock import patch
from monster.options_data import fetch_option_snapshots, _extract_contract_liquidity


class OptionSnapshotTests(unittest.TestCase):
    def test_fetches_candidates_after_first_hundred(self):
        symbols = [f'OPTION{i}' for i in range(250)]
        def response(config, path, *, params, api):
            return {'snapshots': {s: {'greeks': None} for s in params['symbols'].split(',')}}
        with patch('monster.options_data._alpaca_get_json', side_effect=response) as fetch:
            result = fetch_option_snapshots({'alpaca': {'options_feed': 'opra'}}, symbols)
        self.assertEqual(set(result), set(symbols))
        self.assertEqual(fetch.call_count, 3)

    def test_follows_snapshot_pagination(self):
        pages = [{'snapshots': {'A': {}}, 'next_page_token': 'next'},
                 {'snapshots': {'B': {}}, 'next_page_token': None}]
        with patch('monster.options_data._alpaca_get_json', side_effect=pages):
            self.assertEqual(set(fetch_option_snapshots({'alpaca': {'options_feed': 'opra'}}, ['A', 'B'])), {'A', 'B'})

    def test_repeated_token_does_not_loop(self):
        with patch('monster.options_data._alpaca_get_json', return_value={'snapshots': {}, 'next_page_token': 'same'}) as fetch:
            self.assertEqual(fetch_option_snapshots({'alpaca': {'options_feed': 'opra'}}, ['A']), {})
        self.assertEqual(fetch.call_count, 2)

    def test_absent_snapshot_is_unpriced_not_crash(self):
        result = _extract_contract_liquidity(None, {'open_interest': 100}, 'alpaca')
        self.assertIsNone(result['contract_price'])
        self.assertIsNone(result['delta'])

    def test_network_failure_returns_no_prices(self):
        with patch('monster.options_data._alpaca_get_json', return_value=None):
            self.assertEqual(fetch_option_snapshots({'alpaca': {'options_feed': 'opra'}}, ['A']), {})
