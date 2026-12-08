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
    assert {"active", "threats"} <= set(data)


def test_toggle_enciende_y_apaga(tmp_path, monkeypatch):
    from core.engine import Engine
    monkeypatch.setattr(api_server, "engine", Engine(paths=[str(tmp_path)]))
    h = {"X-PG-Token": api_server.API_TOKEN}
    c = _client()
    assert c.post("/api/toggle", json={"action": "start"}, headers=h).get_json()["active"] is True
    assert c.get("/api/status").get_json()["active"] is True
    assert c.post("/api/toggle", json={"action": "stop"}, headers=h).get_json()["active"] is False


def test_contrato_igual_que_rust(tmp_path):
    """Mismos campos que engine/tests/integracion.rs::contrato_api (docs/API.md)."""
    c = _client()
    assert {"active", "threats", "engine", "version"} <= set(c.get("/api/status").get_json())
    assert isinstance(c.get("/api/quarantine").get_json(), list)
    assert len(c.get("/api/rules").get_json()) >= 5
    h = {"X-PG-Token": api_server.API_TOKEN}
    assert c.post("/api/quarantine/delete", json={"file": "../../etc/passwd"}, headers=h).status_code == 404
    assert c.post("/api/quarantine/restore", json={"file": "x"}).status_code == 401
