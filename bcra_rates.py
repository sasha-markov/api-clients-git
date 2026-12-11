"""Client for making requests to public API of Banco Central de la
República Argentina.

Using:

```
with ExchangeRateClient() as client:
    response_envelope = client.get_currencies()
    http_status = response_envelope.http_status
    results = response_envelope.results

```

"""

from dataclasses import dataclass
from datetime import datetime, date
from enum import Enum
from typing import Any, Self
import requests


BASE_URL = 'https://api.bcra.gob.ar/estadisticascambiarias/v1.0'


class BcraAPIError(RuntimeError):
    """Raised when the BCRA API returns an HTTP or payload error."""


@dataclass(frozen=True)
class BcraEnvelope:
    http_status: int
    body_status: int
    results: Any


class Moneda(Enum):
    ARS = 'ARS'
    BRL = 'BRL'
    CNY = 'CNY'
    EUR = 'EUR'
    USD = 'USD'


def _format_date(value: date | None) -> str | None:
    """Takes None or datetime.date as an argument"""
    if value is None:
        return None

    # Also raise TypeError if value is of datetime.datetime type
    if not isinstance(value, date) or isinstance(value, datetime):
        raise TypeError(
            f'Expected datetime.date or None, '
            f'got {type(value).__name__}.'
        )

    return value.isoformat()


class ExchangeRateClient:
    """Client for BCRA web API.

    Wraps a ``requests.Session``, supports use as a context manager.

    """

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: float = 15.0,
        verify_ssl: bool = True,
    ) -> None:
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.verify = verify_ssl
        self.session.headers.update({'Accept': 'application/json'})

    def _get(
        self, path: str, params: dict[str, Any] | None = None
    ) -> BcraEnvelope:

        url = f'{self.base_url}/{path}'
        try:
            response = self.session.get(
                url, params=params, timeout=self.timeout
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise BcraAPIError(
                f'Request failed for {url}: {exc}'
            ) from exc

        http_status = response.status_code
        try:
            payload = response.json()
        except requests.exceptions.JSONDecodeError as exc:
            raise BcraAPIError(
                f'Invalid JSON data from {url}: {exc}'
            ) from exc

        if isinstance(payload, dict) and payload.get('errorMessages'):
            raise BcraAPIError(
                '; '.join(str(m) for m in payload['errorMessages'])
            )
        body_status = payload.get('status')
        try:
            body_status = int(body_status)
        except TypeError as exc:
            raise BcraAPIError(
                f'Unexpected status {body_status} from {url}'
            ) from exc

        return BcraEnvelope(
            http_status=http_status,
            body_status=body_status,
            results=payload.get('results'),
        )

    def get_currencies(self) -> BcraEnvelope:
        """List active ISO currencies published by the BCRA."""
        return self._get('Maestros/Divisas')

    def get_exchange_rates(
        self, fecha: date | None = None
    ) -> BcraEnvelope:
        """Get exchange rates for a date, or latest if omitted"""
        return self._get(
            'Cotizaciones', params={'fecha': _format_date(fecha)}
        )

    def get_exchange_rates_history(
        self,
        moneda: Moneda,
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> BcraEnvelope:
        """Get exchange rate history for a Moneda enum, e.g.,
        Moneda.USD"""
        code = moneda.value
        params = {
            'fechadesde': _format_date(fecha_desde),
            'fechahasta': _format_date(fecha_hasta),
            'limit': limit,
            'offset': offset,
        }
        return self._get(f'Cotizaciones/{code}', params=params)

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
