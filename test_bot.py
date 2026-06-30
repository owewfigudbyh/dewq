import unittest

from app import BUTTONS, USER_STATE, build_responses


class BotFlowTest(unittest.TestCase):
    def setUp(self) -> None:
        USER_STATE.clear()

    def test_start_shows_language(self) -> None:
        responses = build_responses(
            {
                "message": {
                    "chat": {"id": 1},
                    "text": "/start",
                }
            }
        )
        self.assertTrue(responses)
        self.assertIn("inline_keyboard", responses[0]["reply_markup"])

    def test_full_order_flow(self) -> None:
        # Language choice
        responses = build_responses(
            {
                "callback_query": {
                    "id": "cb_1",
                    "data": "lang_ru",
                    "message": {"chat": {"id": 1}},
                }
            }
        )
        self.assertTrue(any(r.get("method") == "sendMessage" for r in responses))

        # Click order button
        responses = build_responses(
            {
                "message": {
                    "chat": {"id": 1},
                    "text": BUTTONS["ru"]["order"],
                }
            }
        )
        self.assertEqual(responses[0]["method"], "sendMessage")
        self.assertIn("inline_keyboard", responses[0]["reply_markup"])

        # Choose city
        responses = build_responses(
            {
                "callback_query": {
                    "id": "cb_2",
                    "data": "city:Тбилиси",
                    "message": {"chat": {"id": 1}},
                }
            }
        )
        self.assertGreaterEqual(len(responses), 2)

    def test_not_found_keyword(self) -> None:
        responses = build_responses(
            {
                "message": {
                    "chat": {"id": 2},
                    "text": "не нашел",
                }
            }
        )
        self.assertEqual(responses[0]["method"], "sendMessage")
        self.assertIn("поддерж", responses[0]["text"].lower())

    def test_paid_callback_is_silent(self) -> None:
        responses = build_responses(
            {
                "callback_query": {
                    "id": "cb_3",
                    "data": "paid",
                    "message": {"chat": {"id": 3}},
                }
            }
        )
        self.assertEqual(len(responses), 1)
        self.assertEqual(responses[0]["method"], "answerCallbackQuery")


if __name__ == "__main__":
    unittest.main()

