import unittest
from unittest.mock import patch

import pulse_reader


class TestPulseReader(unittest.TestCase):

    def test_invalid_realm_rejected(self):
        self.assertIsNone(
            pulse_reader.get_vouch_count("invalid/path")
        )

    @patch("pulse_reader.query_pulse")
    def test_vouch_count(self, mock_query):
        mock_query.return_value = "height: 1\ndata: (5 int)"
        self.assertEqual(
            pulse_reader.get_vouch_count("gno.land/r/test/demo"), 5
        )

    @patch("pulse_reader.query_pulse")
    def test_alive_true(self, mock_query):
        mock_query.return_value = "height: 1\ndata: (true bool)"
        self.assertTrue(
            pulse_reader.get_alive_status("gno.land/r/test/demo")
        )

    @patch("pulse_reader.query_pulse")
    def test_empty_vouch_list(self, mock_query):
        mock_query.return_value = 'height: 1\ndata: ("" string)'
        self.assertEqual(
            pulse_reader.get_vouch_list("gno.land/r/test/demo"), ""
        )

    @patch("pulse_reader.query_pulse")
    def test_last_checkin_empty(self, mock_query):
        mock_query.return_value = 'height: 1\ndata: ("" string)'
        self.assertEqual(
            pulse_reader.get_last_checkin("gno.land/r/test/demo"), ""
        )

    def test_vouch_list_limit(self):
        self.assertIsNone(
            pulse_reader.get_vouch_list(
                "gno.land/r/test/demo", 0, 51
            )
        )

    @patch("pulse_reader.query_pulse")
    def test_vouch_list_with_quotes(self, mock_query):
        mock_query.return_value = (
            'height: 1\n'
            'data: ("voter\\tnote with \\"quotes\\"\\t123" string)'
        )
        self.assertEqual(
            pulse_reader.get_vouch_list("gno.land/r/test/demo"),
            'voter\tnote with "quotes"\t123'
        )

    @patch("pulse_reader.query_pulse")
    def test_last_checkin_timestamp(self, mock_query):
        mock_query.return_value = (
            'height: 1\n'
            'data: ("1730000000\\t4" string)'
        )
        self.assertEqual(
            pulse_reader.get_last_checkin("gno.land/r/test/demo"),
            "1730000000\t4"
        )

if __name__ == "__main__":
    unittest.main()
