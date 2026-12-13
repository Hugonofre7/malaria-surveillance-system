from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_resumen_endpoint():
    response = client.get("/casos/resumen")
    assert response.status_code == 200
    data = response.json()
    assert "total_casos" in data
    assert "por_municipio" in data
    assert "por_especie_plasmodium" in data
    assert "por_estado_salud" in data


def test_filtro_rango_fechas():
    response = client.get(
        "/casos/",
        params={"fecha_inicio": "2026-11-01", "fecha_fin": "2026-12-31"},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_coordenadas_fuera_de_rango_rechazadas():
    payload = {
        "folio": "GRO-MAL-2026-TEST-INVALID",
        "paciente_nombre": "Prueba Coordenada",
        "edad": 30,
        "sexo": "Femenino",
        "fecha_sintomas": "2026-11-15",
        "fecha_diagnostico": "2026-11-16",
        "especie_plasmodium": "Plasmodium vivax",
        "tipo_caso": "Autóctono",
        "estado_salud": "Estable",
        "localidad": "Acapulco de Juárez",
        "municipio": "Guerrero",
        "latitud": 120.0,
        "longitud": -99.8237,
    }
    response = client.post("/casos/", json=payload)
    assert response.status_code == 422
