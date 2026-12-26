from datetime import date
from typing import Dict, Optional
from pydantic import BaseModel, Field


class CasoBase(BaseModel):
    folio: str = Field(..., example="GRO-MAL-2026-001")
    paciente_nombre: str = Field(..., example="Juan Pérez Gómez")
    edad: int = Field(..., ge=0, le=120, example=35)
    sexo: str = Field(..., example="Masculino")
    fecha_sintomas: date
    fecha_diagnostico: date
    especie_plasmodium: str = Field(..., example="Plasmodium vivax")
    tipo_caso: str = Field(..., example="Autóctono")
    estado_salud: str = Field(..., example="Estable")
    localidad: str = Field(..., example="Acapulco de Juárez")
    municipio: str = Field(..., example="Guerrero")
    latitud: Optional[float] = Field(None, ge=-90.0, le=90.0, example=16.8531)
    longitud: Optional[float] = Field(None, ge=-180.0, le=180.0, example=-99.8237)
    observaciones: Optional[str] = Field(None, example="Paciente bajo tratamiento supervisado.")


class CasoCreate(CasoBase):
    """Esquema utilizado para la creación de un nuevo caso epidemiológico."""
    pass


class CasoUpdate(BaseModel):
    """Esquema para actualización parcial de un caso epidemiológico."""
    folio: Optional[str] = Field(None, example="GRO-MAL-2026-001")
    paciente_nombre: Optional[str] = Field(None, example="Juan Pérez Gómez")
    edad: Optional[int] = Field(None, ge=0, le=120, example=35)
    sexo: Optional[str] = Field(None, example="Masculino")
    fecha_sintomas: Optional[date] = None
    fecha_diagnostico: Optional[date] = None
    especie_plasmodium: Optional[str] = Field(None, example="Plasmodium vivax")
    tipo_caso: Optional[str] = Field(None, example="Autóctono")
    estado_salud: Optional[str] = Field(None, example="En seguimiento")
    localidad: Optional[str] = Field(None, example="Acapulco de Juárez")
    municipio: Optional[str] = Field(None, example="Guerrero")
    latitud: Optional[float] = Field(None, ge=-90.0, le=90.0, example=16.8531)
    longitud: Optional[float] = Field(None, ge=-180.0, le=180.0, example=-99.8237)
    observaciones: Optional[str] = Field(None, example="Paciente bajo tratamiento supervisado.")


class CasoResponse(CasoBase):
    """Esquema de respuesta que incluye el ID generado por la base de datos."""
    id: int

    class Config:
        from_attributes = True


class CasoResumenResponse(BaseModel):
    """Resumen epidemiológico agregado por dimensiones clave."""
    total_casos: int
    por_municipio: Dict[str, int]
    por_especie_plasmodium: Dict[str, int]
    por_estado_salud: Dict[str, int]


class CasoCercanoResponse(CasoResponse):
    """Caso epidemiológico acompañado de su distancia respecto a un punto de referencia."""
    distancia_km: float
