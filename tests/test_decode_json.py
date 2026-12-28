import json
import unittest

from utils.utils import decode_json


class JudgeResponseTests(unittest.TestCase):
    def test_json_strings_are_preserved(self):
        result = {"score": 2, "reason": 'False Bay and "True" are literal names.'}
        self.assertEqual(decode_json(json.dumps(result)), result)

    def test_fenced_response_with_surrounding_whitespace(self):
        for tag in ("json", "JSON", ""):
            with self.subTest(tag=tag):
                text = '  \n```' + tag + '\n{"score": 1}\n```\n'
                self.assertEqual(decode_json(text), {"score": 1})

    def test_legacy_booleans_outside_strings(self):
        text = '{"is_equal": False, "reason": "True or False", "other": [True]}'
        self.assertEqual(decode_json(text), {
            "is_equal": False, "reason": "True or False", "other": [True]})

    def test_incomplete_reply_is_still_rejected(self):
        self.assertIsNone(decode_json('{"score": 1'))
