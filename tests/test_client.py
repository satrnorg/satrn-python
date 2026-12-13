import io
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from satrn import Client, SATRNError


class ClientTests(unittest.TestCase):
    @patch("satrn.client.urlopen")
    def test_stats_returns_raw_object(self, open_url):
        open_url.return_value = io.BytesIO(b'{"mode":"demo","observations":42}')
        stats = Client(timeout=3).get_stats()
        request = open_url.call_args.args[0]
        self.assertEqual(stats, {"mode": "demo", "observations": 42})
        self.assertEqual(request.full_url, "https://satrn.org/api/stats")
        self.assertEqual(request.get_header("Accept"), "application/json")
        self.assertEqual(open_url.call_args.kwargs["timeout"], 3)

    @patch("satrn.client.urlopen")
    def test_feed_request_and_limit(self, open_url):
        open_url.return_value = io.BytesIO(b'{"entries":[]}')
        self.assertEqual(Client().get_feed(50), {"entries": []})
        request = open_url.call_args.args[0]
        self.assertEqual(request.full_url, "https://satrn.org/api/feed?limit=50")

    def test_invalid_inputs(self):
        for limit in (0, 51, True, 2.5, "12"):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                Client().get_feed(limit)
        for base_url in ("file:///tmp", "https://example.com/api", "https://u@host"):
            with self.subTest(base_url=base_url), self.assertRaises(ValueError):
                Client(base_url)

    @patch("satrn.client.urlopen")
    def test_http_and_connection_errors(self, open_url):
        open_url.side_effect = HTTPError(
            "https://satrn.org/api/stats", 503, "Unavailable", {}, io.BytesIO()
        )
        with self.assertRaises(SATRNError) as error:
            Client().get_stats()
        self.assertEqual(error.exception.status_code, 503)
        open_url.side_effect = URLError("timeout")
        with self.assertRaises(SATRNError):
            Client().get_stats()

    @patch("satrn.client.urlopen")
    def test_invalid_response(self, open_url):
        for response in (b"{}", b"[]", b"unavailable"):
            with self.subTest(response=response):
                open_url.return_value = io.BytesIO(response)
                if response == b"{}":
                    self.assertEqual(Client().get_stats(), {})
                else:
                    with self.assertRaises(SATRNError):
                        Client().get_stats()
