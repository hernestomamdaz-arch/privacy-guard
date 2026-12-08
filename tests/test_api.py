import api_server


def _client():
    api_server.app.testing = True
    return api_server.app.test_client()


def test_toggle_sin_token_rechazado():
    r = _client().post("/api/toggle", json={"action": "stop"})
    assert r.status_code == 401


def test_toggle_sin_json_no_da_500():
    r = _client().post("/api/toggle", data="hola", headers={"X-PG-Token": api_server.API_TOKEN})
    assert r.status_code == 400


def test_status_incluye_amenazas():
    data = _client().get("/api/status").get_json()
    assert set(data) == {"active", "threats"}
