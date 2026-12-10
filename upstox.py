import requests


class UpstoxClient:
    """
    Lightweight Upstox API v2 wrapper template.
    Set UPSTOX_ACCESS_TOKEN in your environment or Streamlit secrets before live use.
    """

    BASE_URL = "https://api.upstox.com/v2"

    def __init__(self, access_token: str = ""):
        self.access_token = access_token.strip()

    @property
    def headers(self):
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Accept": "application/json",
        }

    def is_configured(self) -> bool:
        return bool(self.access_token)

    def get_ltp(self, instrument_key: str, timeout: int = 8):
        if not self.is_configured():
            return None
        url = f"{self.BASE_URL}/market-quote/ltp"
        params = {"instrument_key": instrument_key}
        try:
            resp = requests.get(url, headers=self.headers, params=params, timeout=timeout)
            if resp.status_code == 200:
                return resp.json()
        except Exception:
            pass
        return None
