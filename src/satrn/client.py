"""HTTP client for public statistics and observations."""

import json
import math
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen


class SATRNError(RuntimeError):
    """The API request failed or the response could not be read."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class Client:
    """Read public SATRN data without an API key."""

    def __init__(
        self, base_url: str = "https://satrn.org", *, timeout: float = 10.0
    ) -> None:
        url = urlsplit(base_url)
        if (
            url.scheme not in {"http", "https"}
            or not url.hostname
            or url.username is not None
            or url.path not in {"", "/"}
            or url.query
            or url.fragment
        ):
            raise ValueError("base_url must be an HTTP(S) origin.")
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be a positive, finite number.")
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def get_stats(self) -> dict[str, Any]:
        """Return the API's 30-day totals, breakdowns, and activity series."""
        return self._get("/api/stats")

    def get_feed(self, limit: int = 12) -> dict[str, Any]:
        """Return the latest records, with a limit between 1 and 50."""
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 50:
            raise ValueError("limit must be an integer from 1 to 50.")
        return self._get("/api/feed?" + urlencode({"limit": limit}))

    def _get(self, path: str) -> dict[str, Any]:
        request = Request(
            self._base_url + path,
            headers={"Accept": "application/json", "User-Agent": "satrn-python"},
        )
        try:
            with urlopen(request, timeout=self._timeout) as response:
                payload = json.load(response)
        except HTTPError as exc:
            with exc:
                raise SATRNError(
                    f"SATRN API returned HTTP {exc.code}.", status_code=exc.code
                ) from exc
        except (URLError, OSError) as exc:
            raise SATRNError(f"Unable to read the SATRN API: {exc}") from exc
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise SATRNError("SATRN API returned invalid JSON.") from exc

        if not isinstance(payload, dict):
            raise SATRNError("SATRN API returned an unexpected JSON response.")
        return payload
