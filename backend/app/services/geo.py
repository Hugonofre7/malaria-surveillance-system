import math
from typing import Iterable, List, Optional, Tuple

EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calcula la distancia en kilómetros entre dos puntos geográficos (WGS84)."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return EARTH_RADIUS_KM * c


def filtrar_casos_por_radio(
    casos: Iterable,
    latitud: float,
    longitud: float,
    radio_km: float,
) -> List[Tuple[object, float]]:
    """Devuelve pares (caso, distancia_km) dentro del radio, ordenados por cercanía."""
    resultados: List[Tuple[object, float]] = []
    for caso in casos:
        caso_lat: Optional[float] = getattr(caso, "latitud", None)
        caso_lon: Optional[float] = getattr(caso, "longitud", None)
        if caso_lat is None or caso_lon is None:
            continue
        distancia = haversine_km(latitud, longitud, caso_lat, caso_lon)
        if distancia <= radio_km:
            resultados.append((caso, round(distancia, 3)))

    resultados.sort(key=lambda item: item[1])
    return resultados
