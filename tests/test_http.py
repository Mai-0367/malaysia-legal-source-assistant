import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen

from app import Handler


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_health(self):
        with urlopen(self.base + "/api/health") as response:
            data = json.load(response)
        self.assertEqual(data["status"], "ok")

    def test_grounded_answer(self):
        payload = json.dumps({"question": "How many days of annual leave?", "domain": "employment"}).encode()
        request = Request(self.base + "/api/ask", payload, {"Content-Type": "application/json"})
        with urlopen(request) as response:
            data = json.load(response)
        self.assertEqual(data["topic_id"], "employment_annual_leave")
        self.assertTrue(data["sources"])


if __name__ == "__main__":
    unittest.main()
