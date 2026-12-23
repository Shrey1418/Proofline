"""Polite, cached HTTP access to SEC EDGAR."""
import json
import time
from pathlib import Path

import requests

from .exception import DownloadError


class SecClient:
    def __init__(self, user_agent: str, requests_per_second: float = 5, session=None):
        if not user_agent or "@" not in user_agent or "example.com" in user_agent:
            raise DownloadError("Set SEC_USER_AGENT in .env to your name and real email")
        if not 0 < requests_per_second <= 10:
            raise DownloadError("requests_per_second must be between 0 and 10")
        self.interval = 1 / requests_per_second
        self.session = session or requests.Session()
        self.headers = {"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"}
        self._last = 0.0

    def _get(self, url: str) -> bytes:
        for attempt in range(4):
            time.sleep(max(0.0, self._last + self.interval - time.monotonic()))
            self._last = time.monotonic()
            try:
                response = self.session.get(url, headers=self.headers, timeout=60)
            except requests.RequestException as err:
                problem = str(err)
            else:
                if response.status_code == 200:
                    return response.content
                problem = f"HTTP {response.status_code}"
                if response.status_code != 429 and response.status_code < 500:
                    break
            if attempt < 3:
                time.sleep(2**attempt)
        raise DownloadError(f"{problem} for {url}")

    def fetch(self, url: str, path: Path) -> Path:
        """Download once; later calls use the file on disk."""
        path = Path(path)
        if not path.exists():
            content = self._get(url)
            path.parent.mkdir(parents=True, exist_ok=True)
            partial = path.with_name(path.name + ".part")
            partial.write_bytes(content)
            partial.replace(path)
        return path

    def fetch_json(self, url: str, path: Path) -> dict:
        return json.loads(self.fetch(url, path).read_text(encoding="utf-8"))
