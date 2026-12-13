"""Small, typed-enough HTTP client for the existing Sanad REST API."""
from __future__ import annotations

from typing import Any
import requests

from config import API_BASE_URL, REQUEST_TIMEOUT


class APIError(RuntimeError):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class APIClient:
    def __init__(self, token: str | None = None):
        self.base_url = API_BASE_URL
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})
        if token:
            self.session.headers.update({"Authorization": f"Bearer {token}"})

    def _request(self, method: str, endpoint: str, **kwargs: Any):
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("timeout", REQUEST_TIMEOUT)
        try:
            response = self.session.request(method, url, **kwargs)
        except requests.exceptions.ConnectionError as exc:
            raise APIError("Cannot connect to Sanad API. Start the backend and try again.") from exc
        except requests.exceptions.Timeout as exc:
            raise APIError("Sanad API request timed out. Please try again.") from exc
        except requests.exceptions.RequestException as exc:
            raise APIError(f"Network request failed: {exc}") from exc

        if response.status_code >= 400:
            try:
                payload = response.json()
                detail = payload.get("detail", payload.get("message", response.text))
                if isinstance(detail, list):
                    detail = " | ".join(str(item.get("msg", item)) for item in detail)
            except (ValueError, AttributeError):
                detail = response.text or response.reason
            raise APIError(str(detail), response.status_code)

        if response.status_code == 204 or not response.content:
            return None
        try:
            return response.json()
        except ValueError:
            return response.text

    def get(self, endpoint: str, **kwargs: Any):
        return self._request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs: Any):
        return self._request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs: Any):
        return self._request("PUT", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs: Any):
        return self._request("PATCH", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs: Any):
        return self._request("DELETE", endpoint, **kwargs)
