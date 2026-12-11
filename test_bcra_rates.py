from datetime import date
from http import HTTPStatus
import json
from pathlib import Path

from jsonschema import validate
import pytest

from bcra_rates import BcraAPIError, ExchangeRateClient, Moneda


@pytest.fixture(scope='module')
def results_schema(request):
    path = Path(__file__).parent / 'schemas' / f'{request.param}.json'
    try:
        with path.open() as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        pytest.fail(f'Schema file error: {e}')


@pytest.fixture(scope='module')
def divisas_results_schema():
    schema_path = (
        Path(__file__).parent / 'schemas' / 'DivisasResults.json'
    )
    try:
        with open(schema_path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        pytest.fail(f'Schema file error: {e}')


@pytest.fixture(scope='module')
def cotizaciones_results_schema():
    schema_path = (
        Path(__file__).parents[0]
        / 'schemas'
        / 'CotizacionesResults.json'
    )
    try:
        with open(schema_path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        pytest.fail(f'Schema file error: {e}')


@pytest.fixture(scope='module')
def evolucion_results_schema():
    schema_path = (
        Path(__file__).parents[0]
        / 'schemas'
        / 'EvolucionResults.json'
    )
    try:
        with open(schema_path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        pytest.fail(f'Schema file error: {e}')


@pytest.mark.parametrize(
    'results_schema', ['DivisasResults'], indirect=True
)
def test_get_currencies(results_schema):
    with ExchangeRateClient() as client:
        response_envelope = client.get_currencies()
        assert response_envelope.http_status == HTTPStatus.OK
        assert response_envelope.body_status == HTTPStatus.OK
        validate(
            instance=response_envelope.results,
            schema=results_schema,
        )

@pytest.mark.parametrize(
    'results_schema', ['CotizacionesResults'], indirect=True
)
def test_get_exchange_rates(results_schema):
    with ExchangeRateClient() as client:
        response_envelope = client.get_exchange_rates()
        assert response_envelope.http_status == HTTPStatus.OK
        assert response_envelope.body_status == HTTPStatus.OK
        validate(
            instance=response_envelope.results,
            schema=results_schema,
        )

@pytest.mark.parametrize(
    'results_schema', ['CotizacionesResults'], indirect=True
)
def test_get_exchange_rates_valid_date(results_schema):
    with ExchangeRateClient() as client:
        response_envelope = client.get_exchange_rates(
            date(2025, 12, 12)
        )
        assert response_envelope.http_status == HTTPStatus.OK
        assert response_envelope.body_status == HTTPStatus.OK
        validate(
            instance=response_envelope.results,
            schema=results_schema,
        )


def test_get_exchange_rates_invalid_date(cotizaciones_results_schema):
    with ExchangeRateClient() as client:
        with pytest.raises(BcraAPIError):
            client.get_exchange_rates(date(1025, 12, 12))


@pytest.mark.parametrize(
    'results_schema', ['EvolucionResults'], indirect=True
)
def test_get_exchange_rates_history(evolucion_results_schema):
    with ExchangeRateClient() as client:
        response_envelope = client.get_exchange_rates_history(
            Moneda.USD
        )
        assert response_envelope.http_status == HTTPStatus.OK
        assert response_envelope.body_status == HTTPStatus.OK
        validate(
            instance=response_envelope.results,
            schema=results_schema,
        )


def test_get_exchange_rates_history_no_params():
    with ExchangeRateClient() as client:
        with pytest.raises(TypeError):
            client.get_exchange_rates_history()


@pytest.mark.parametrize(
    'results_schema', ['EvolucionResults'], indirect=True
)
def test_get_exchange_rates_history_valid_dates(results_schema):
    with ExchangeRateClient() as client:
        response_envelope = client.get_exchange_rates_history(
            Moneda.USD, date(2025, 12, 12), date(2025, 12, 19)
        )
        assert response_envelope.http_status == HTTPStatus.OK
        assert response_envelope.body_status == HTTPStatus.OK
        validate(
            instance=response_envelope.results,
            schema=results_schema,
        )


def test_get_exchange_rates_history_one_date():
    with ExchangeRateClient() as client:
        with pytest.raises(BcraAPIError):
            client.get_exchange_rates_history(
                Moneda.USD, date(2025, 12, 12)
            )
