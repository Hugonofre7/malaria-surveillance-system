from datetime import date
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.database import get_db
from app.main import app


def _caso_fake(caso_id: int, folio: str, lat: float, lon: float):
    return SimpleNamespace(
        id=caso_id,
        folio=folio,
        paciente_nombre="Paciente Prueba",
        edad=30,
        sexo="Femenino",
        fecha_sintomas=date(2026, 11, 1),
        fecha_diagnostico=date(2026, 11, 2),
        especie_plasmodium="Plasmodium vivax",
        tipo_caso="Autóctono",
        estado_salud="Estable",
        localidad="Guerrero",
        municipio="Acapulco de Juárez",
        latitud=lat,
        longitud=lon,
        observaciones=None,
    )


def _override_db_factory(casos):
    class FakeQuery:
        def __init__(self, items):
            self._items = items
            self._offset = 0
            self._limit = None

        def offset(self, n):
            self._offset = n
            return self

        def limit(self, n):
            self._limit = n
            return self

        def all(self):
            sliced = self._items[self._offset :]
            if self._limit is not None:
                sliced = sliced[: self._limit]
            return sliced

    class FakeSession:
        def query(self, model):
            return FakeQuery(casos)

    def _get_db():
        yield FakeSession()

    return _get_db


def test_cercanos_sin_coincidencias_devuelve_lista_vacia():
    casos = [_caso_fake(1, "GRO-001", 16.8531, -99.8237)]
    app.dependency_overrides[get_db] = _override_db_factory(casos)
    try:
        client = TestClient(app)
        resp = client.get(
            "/casos/cercanos",
            params={"latitud": 19.4326, "longitud": -99.1332, "radio_km": 10},
        )
        assert resp.status_code == 200
        assert resp.json() == []
    finally:
        app.dependency_overrides.clear()


def test_cercanos_ordena_por_distancia_y_respeta_limit():
    casos = [
        _caso_fake(1, "LEJOS_EN_RADIO", 16.95, -99.8237),
        _caso_fake(2, "CENTRO", 16.8531, -99.8237),
        _caso_fake(3, "MEDIO", 16.90, -99.8237),
    ]
    app.dependency_overrides[get_db] = _override_db_factory(casos)
    try:
        client = TestClient(app)

        resp_limit = client.get(
            "/casos/cercanos",
            params={"latitud": 16.8531, "longitud": -99.8237, "radio_km": 50, "limit": 2},
        )
        assert resp_limit.status_code == 200
        data_limit = resp_limit.json()
        assert len(data_limit) == 2
        assert data_limit[0]["distancia_km"] <= data_limit[1]["distancia_km"]

        resp_all = client.get(
            "/casos/cercanos",
            params={"latitud": 16.8531, "longitud": -99.8237, "radio_km": 50, "limit": 10},
        )
        assert resp_all.status_code == 200
        data_all = resp_all.json()
        assert [item["folio"] for item in data_all] == ["CENTRO", "MEDIO", "LEJOS_EN_RADIO"]
    finally:
        app.dependency_overrides.clear()


def test_cercanos_parametros_invalidos_devuelve_422():
    client = TestClient(app)
    resp = client.get(
        "/casos/cercanos",
        params={"latitud": 120.0, "longitud": -99.8237, "radio_km": 25},
    )
    assert resp.status_code == 422
