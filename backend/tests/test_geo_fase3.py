from types import SimpleNamespace

from app.services.geo import filtrar_casos_por_radio, haversine_km


def test_haversine_mismo_punto_es_cero():
    assert haversine_km(16.8531, -99.8237, 16.8531, -99.8237) == 0.0


def test_haversine_distancia_aproximada_acapulco_chilpancingo():
    # Acapulco -> Chilpancingo (~85-95 km en línea recta)
    distancia = haversine_km(16.8531, -99.8237, 17.5506, -99.5024)
    assert 75.0 <= distancia <= 115.0


def test_filtrar_casos_por_radio_ordena_y_excluye_nulos():
    casos = [
        SimpleNamespace(id=1, folio="LEJOS", latitud=18.5, longitud=-99.5),
        SimpleNamespace(id=2, folio="SIN_COORD", latitud=None, longitud=-99.8237),
        SimpleNamespace(id=3, folio="CERCA", latitud=16.86, longitud=-99.83),
        SimpleNamespace(id=4, folio="CENTRO", latitud=16.8531, longitud=-99.8237),
    ]

    filtrados = filtrar_casos_por_radio(
        casos=casos,
        latitud=16.8531,
        longitud=-99.8237,
        radio_km=25.0,
    )

    folios = [caso.folio for caso, _ in filtrados]
    assert folios == ["CENTRO", "CERCA"]
    assert filtrados[0][1] == 0.0
    assert filtrados[1][1] > 0.0
