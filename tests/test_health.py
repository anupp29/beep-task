import app


def test_health_endpoint(monkeypatch):
    def mock_get_index():
        return ({"all": ["job1", "job2"]}, 10)

    monkeypatch.setattr(app, "_get_index", mock_get_index)

    response = app.app.test_client().get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'
    assert data['total_raw'] == 10
    assert data['indexed_count'] == 2