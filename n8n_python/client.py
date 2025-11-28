from typing import Any, Dict, Iterable, Optional, Union
import requests

from n8n_python.exceptions import ApiError

class Client:
    """
    n8n API client.
    """

    _base_url: str
    _api_path: str
    _base_api: str
    _timeout: float
    _session: requests.Session

    def __init__(
        self,
        base_url: str,
        api_key: str,
        *,
        api_path: str = "/api/v1",
        timeout: float = 30.0,
        session: Optional[requests.Session] = None,
        default_headers: Optional[Dict[str, str]] = None,
    ) -> None:
        if not base_url:
            raise ValueError("base_url is required")
        if not api_key:
            raise ValueError("api_key is required")

        self._base_url = base_url.rstrip("/")
        self._api_path = api_path if api_path.startswith("/") else f"/{api_path}"
        self._base_api = f"{self._base_url}{self._api_path}"
        self._timeout = timeout

        s = session or requests.Session()
        headers = {
            "X-N8N-API-KEY": api_key,
            "Accept": "application/json",
        }
        if default_headers:
            headers.update(default_headers)
        s.headers.update(headers)
        self._session = s


    def _build_url(self, path: str) -> str:
        if not path.startswith("/"):
            path = "/" + path
        return f"{self._base_api}{path}"

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        data: Optional[Union[bytes, str]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[float] = None,
        expected_status: Optional[Union[int, Iterable[int]]] = None,
    ) -> requests.Response:
        url = self._build_url(path)
        t = self._timeout if timeout is None else timeout
        h = dict(self._session.headers)
        if headers:
            h.update(headers)

        try:
            resp = self._session.request(
                method=method.upper(), url=url, params=params, json=json, data=data, headers=h, timeout=t
            )
        except requests.RequestException as exc:
            raise ApiError(message=str(exc), status_code=None) from exc

        # Validate status
        if expected_status is not None:
            statuses = {expected_status} if isinstance(expected_status, int) else set(expected_status)
            if resp.status_code not in statuses:
                self._raise_for_error(resp)
            return resp

        # Default: raise for non-2xx
        if not (200 <= resp.status_code < 300):
            self._raise_for_error(resp)
        return resp

    def _raise_for_error(self, resp: requests.Response) -> None:
        try:
            payload = resp.json()
        except ValueError:
            payload = None
        raise ApiError(
            message=f"HTTP {resp.status_code}",
            status_code=resp.status_code,
            details=payload,
            response_text=resp.text,
        )
    