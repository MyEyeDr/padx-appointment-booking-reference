from fastapi import FastAPI
from fastapi.testclient import TestClient
from services.api.journey_observability import install_journey_observability


def test_correlation_is_returned_and_preserved():
    app = FastAPI()
    install_journey_observability(app)
    @app.get('/health')
    def health():
        return {'status': 'ok'}
    client = TestClient(app)
    supplied = 'padx-test-correlation-001'
    response = client.get('/health', headers={'X-Correlation-ID': supplied})
    assert response.status_code == 200
    assert response.headers['X-Correlation-ID'] == supplied
    generated = client.get('/health', headers={'X-Correlation-ID': 'bad value'})
    assert generated.status_code == 200
    assert generated.headers['X-Correlation-ID'] != 'bad value'
    assert len(generated.headers['X-Correlation-ID']) >= 8
