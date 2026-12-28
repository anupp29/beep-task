import pytest
from flask import Flask
from app import health


def test_health_endpoint():
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['DEBUG'] = True
    client = app.test_client()

    # Mock _get_index to return a predefined index
    def mock_get_index():
        return ({"all": ["job1", "job2"]}, 10)

    # Replace the actual _get_index with the mock
    original_get_index = health._get_index
    health._get_index = mock_get_index

    # Test the health endpoint
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'
    assert data['total_raw'] == 10
    assert data['indexed_count'] == 2

    # Restore the original _get_index
    health._get_index = original_get_index