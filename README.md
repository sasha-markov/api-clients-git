`bcra_rates` contains a client for making requests to the public API
of Banco Central de la República Argentina.

Using:

``` python

with ExchangeRateClient() as client:
    response_envelope = client.get_currencies()
    http_status = response_envelope.http_status
    results = response_envelope.results

```

`ExchangeRateClient` wraps `requests.Session`. Its methods return
`BcraEnvelope`, which is a frozen dataclass containing the HTTP status
of a request and JSON data from an API endpoint.

The module needs proper tests. Currently, there are only a few basic
tests. This is very much work in progress. I’m using it for some
exploratory projects.
