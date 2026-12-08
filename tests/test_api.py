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


def test_toggle_enciende_y_apaga(tmp_path, monkeypatch):
    from core.engine import Engine
    monkeypatch.setattr(api_server, "engine", Engine(paths=[str(tmp_path)]))
    h = {"X-PG-Token": api_server.API_TOKEN}
    c = _client()
    assert c.post("/api/toggle", json={"action": "start"}, headers=h).get_json()["active"] is True
    assert c.get("/api/status").get_json()["active"] is True
    assert c.post("/api/toggle", json={"action": "stop"}, headers=h).get_json()["active"] is False
