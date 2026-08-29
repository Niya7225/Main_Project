# demo_targets/vulnerable_flask_app/test_app.py
import pytest
import json
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_endpoint(client):
    assert client.get('/health').status_code == 200

def test_secure_search_normal_behavior(client):
    response = client.get('/search/secure?q=admin')
    assert len(json.loads(response.data)) == 1

def test_vulnerable_search_sql_injection(client):
    payload = "admin' OR '1'='1"
    response = client.get(f'/search/vulnerable?q={payload}')
    assert len(json.loads(response.data)) > 1