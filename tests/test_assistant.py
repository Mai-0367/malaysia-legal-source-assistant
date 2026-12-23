import unittest
from urllib.parse import urlsplit

from assistant import CARDS, ask


class RetrievalTests(unittest.TestCase):
    def test_source_on_every_answer(self):
        for card in CARDS:
            result = ask(max(card["keywords"], key=len), card["domain"])
            self.assertEqual(result["topic_id"], card["id"])
            self.assertEqual(result["status"], "answered", card["id"])
            self.assertTrue(result["sources"], card["id"])
            for source in result["sources"]:
                parsed = urlsplit(source["url"])
                self.assertEqual(parsed.scheme, "https")
                self.assertTrue(parsed.hostname.endswith(("gov.my", "rmp.gov.my")))

    def test_unknown_question_abstains(self):
        result = ask("Can you advise on a divorce in Canada?")
        self.assertEqual(result["status"], "abstained")
        self.assertEqual(result["sources"], [])

    def test_shared_everyday_words_do_not_trigger_an_answer(self):
        for question in ("How do I apply for a work visa?", "How can I pay my rent online?", "Can I get a discount on a flight ticket?"):
            for domain in ("auto", "employment", "traffic"):
                self.assertEqual(ask(question, domain)["status"], "abstained", (question, domain))

    def test_sabah_employment_abstains(self):
        result = ask("沙巴的雇佣法规定每周工作几小时？", "employment")
        self.assertEqual(result["reason"], "jurisdiction")

    def test_personal_legal_judgment_abstains(self):
        result = ask("我的合同合法吗？", "employment")
        self.assertEqual(result["reason"], "personal")

    def test_invalid_input(self):
        for question, domain in [("", "auto"), ("x", "medical"), ("a" * 2001, "auto")]:
            with self.assertRaises(ValueError):
                ask(question, domain)


if __name__ == "__main__":
    unittest.main()
