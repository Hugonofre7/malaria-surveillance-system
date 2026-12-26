from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

router = APIRouter(
    prefix="/casos",
    tags=["Casos Epidemiológicos"]
)

@router.post("/", response_model=schemas.CasoResponse, status_code=status.HTTP_201_CREATED)
def crear_caso(caso: schemas.CasoCreate, db: Session = Depends(get_db)):
    """Registrar un nuevo caso epidemiológico de paludismo."""
    db_caso = crud.get_caso_by_folio(db, folio=caso.folio)
    if db_caso:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe un caso registrado con el folio: {caso.folio}"
        )
    return crud.create_caso(db=db, caso=caso)

@router.get("/", response_model=List[schemas.CasoResponse])
def listar_casos(
    skip: int = 0,
    limit: int = 100,
    municipio: Optional[str] = Query(default=None, description="Filtrar por municipio"),
    localidad: Optional[str] = Query(default=None, description="Filtrar por localidad"),
    especie_plasmodium: Optional[str] = Query(default=None, description="Filtrar por especie de Plasmodium"),
    tipo_caso: Optional[str] = Query(default=None, description="Filtrar por tipo de caso"),
    estado_salud: Optional[str] = Query(default=None, description="Filtrar por estado de salud"),
    fecha_inicio: Optional[date] = Query(default=None, description="Fecha de diagnóstico inicial (YYYY-MM-DD)"),
    fecha_fin: Optional[date] = Query(default=None, description="Fecha de diagnóstico final (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    """Obtener la lista de casos epidemiológicos registrados con filtros opcionales."""
    casos = crud.get_casos(
        db,
        skip=skip,
        limit=limit,
        municipio=municipio,
        localidad=localidad,
        especie_plasmodium=especie_plasmodium,
        tipo_caso=tipo_caso,
        estado_salud=estado_salud,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
    )
    return casos

@router.get("/cercanos", response_model=List[schemas.CasoCercanoResponse])
def listar_casos_cercanos(
    latitud: float = Query(..., ge=-90.0, le=90.0, description="Latitud de referencia (WGS84)"),
    longitud: float = Query(..., ge=-180.0, le=180.0, description="Longitud de referencia (WGS84)"),
    radio_km: float = Query(default=25.0, gt=0.0, le=500.0, description="Radio de búsqueda en kilómetros"),
    limit: int = Query(default=100, ge=1, le=500, description="Límite máximo de casos a evaluar"),
    db: Session = Depends(get_db),
):
    """Obtener casos epidemiológicos dentro de un radio (Haversine), ordenados por cercanía."""
    from ..services.geo import filtrar_casos_por_radio

    casos = crud.get_casos(db, skip=0, limit=limit)
    pares = filtrar_casos_por_radio(
        casos=casos,
        latitud=latitud,
        longitud=longitud,
        radio_km=radio_km,
    )
    respuesta = []
    for caso, distancia_km in pares:
        item = schemas.CasoResponse.model_validate(caso).model_dump()
        item["distancia_km"] = distancia_km
        respuesta.append(schemas.CasoCercanoResponse(**item))
    return respuesta


@router.get("/resumen", response_model=schemas.CasoResumenResponse)
def obtener_resumen_casos(db: Session = Depends(get_db)):
    """Obtener métricas agregadas de casos por municipio, especie y estado de salud."""
    return crud.get_casos_resumen(db=db)

@router.get("/{caso_id}", response_model=schemas.CasoResponse)
def obtener_caso_por_id(caso_id: int, db: Session = Depends(get_db)):
    """Obtener el detalle de un caso epidemiológico específico por su ID."""
    db_caso = crud.get_caso(db, caso_id=caso_id)
    if db_caso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso epidemiológico no encontrado"
        )
    return db_caso

@router.patch("/{caso_id}", response_model=schemas.CasoResponse)
def actualizar_caso_parcial(caso_id: int, caso_update: schemas.CasoUpdate, db: Session = Depends(get_db)):
    """Actualizar parcialmente un caso epidemiológico existente por su ID."""
    db_caso = crud.get_caso(db, caso_id=caso_id)
    if db_caso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso epidemiológico no encontrado"
        )
    if caso_update.folio is not None and caso_update.folio != db_caso.folio:
        folio_existente = crud.get_caso_by_folio(db, folio=caso_update.folio)
        if folio_existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe un caso registrado con el folio: {caso_update.folio}"
            )
    return crud.update_caso(db=db, caso_id=caso_id, caso_update=caso_update)

@router.delete("/{caso_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_caso(caso_id: int, db: Session = Depends(get_db)):
    """Eliminar un caso epidemiológico específico por su ID."""
    db_caso = crud.delete_caso(db=db, caso_id=caso_id)
    if db_caso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso epidemiológico no encontrado"
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
