
import requests

from config import API_BASE_URL

class APIClient:
    def __init__(self, token: str | None = None):
        self.base_url = API_BASE_URL.rstrip("/")
        self.session = requests.Session()

        if token:
            self.session.headers.update({
                "Authorization": f"Bearer {token}"
            })

    def _request(self, method: str, endpoint: str, **kwargs):
        url = f"{self.base_url}{endpoint}"

        try:
            response = self.session.request(
                method=method,
                url=url,
                timeout=30,
                **kwargs
            )

            if response.status_code >= 400:
                try:
                    detail = response.json().get(
                        "detail",
                        response.text
                    )
                except ValueError:
                    detail = response.text

                raise RuntimeError(
                    f"API Error ({response.status_code}): {detail}"
                )

            if response.status_code == 204:
                return None

            return response.json()

        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Cannot connect to Sanad API. "
                "Make sure FastAPI is running."
            )

        except requests.exceptions.Timeout:
            raise RuntimeError("Sanad API request timed out.")

    def get(self, endpoint: str, **kwargs):
        return self._request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs):
        return self._request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs):
        return self._request("PUT", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs):
        return self._request("PATCH", endpoint, **kwargs)
