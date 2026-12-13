from datetime import date
from typing import Optional
from sqlalchemy import func
from sqlalchemy.orm import Session
from . import models, schemas


def get_caso(db: Session, caso_id: int):
    return db.query(models.CasoEpidemiologico).filter(models.CasoEpidemiologico.id == caso_id).first()


def get_caso_by_folio(db: Session, folio: str):
    return db.query(models.CasoEpidemiologico).filter(models.CasoEpidemiologico.folio == folio).first()


def get_casos(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    municipio: Optional[str] = None,
    localidad: Optional[str] = None,
    especie_plasmodium: Optional[str] = None,
    tipo_caso: Optional[str] = None,
    estado_salud: Optional[str] = None,
    fecha_inicio: Optional[date] = None,
    fecha_fin: Optional[date] = None,
):
    query = db.query(models.CasoEpidemiologico)

    if municipio:
        query = query.filter(models.CasoEpidemiologico.municipio == municipio)
    if localidad:
        query = query.filter(models.CasoEpidemiologico.localidad == localidad)
    if especie_plasmodium:
        query = query.filter(models.CasoEpidemiologico.especie_plasmodium == especie_plasmodium)
    if tipo_caso:
        query = query.filter(models.CasoEpidemiologico.tipo_caso == tipo_caso)
    if estado_salud:
        query = query.filter(models.CasoEpidemiologico.estado_salud == estado_salud)
    if fecha_inicio:
        query = query.filter(models.CasoEpidemiologico.fecha_diagnostico >= fecha_inicio)
    if fecha_fin:
        query = query.filter(models.CasoEpidemiologico.fecha_diagnostico <= fecha_fin)

    return query.offset(skip).limit(limit).all()


def get_casos_resumen(db: Session):
    total_casos = db.query(func.count(models.CasoEpidemiologico.id)).scalar() or 0

    rows_municipio = (
        db.query(models.CasoEpidemiologico.municipio, func.count(models.CasoEpidemiologico.id))
        .group_by(models.CasoEpidemiologico.municipio)
        .all()
    )
    rows_especie = (
        db.query(models.CasoEpidemiologico.especie_plasmodium, func.count(models.CasoEpidemiologico.id))
        .group_by(models.CasoEpidemiologico.especie_plasmodium)
        .all()
    )
    rows_estado = (
        db.query(models.CasoEpidemiologico.estado_salud, func.count(models.CasoEpidemiologico.id))
        .group_by(models.CasoEpidemiologico.estado_salud)
        .all()
    )

    return {
        "total_casos": total_casos,
        "por_municipio": {k or "Sin especificar": v for k, v in rows_municipio},
        "por_especie_plasmodium": {k or "Sin especificar": v for k, v in rows_especie},
        "por_estado_salud": {k or "Sin especificar": v for k, v in rows_estado},
    }


def create_caso(db: Session, caso: schemas.CasoCreate):
    db_caso = models.CasoEpidemiologico(**caso.model_dump())
    db.add(db_caso)
    db.commit()
    db.refresh(db_caso)
    return db_caso


def update_caso(db: Session, caso_id: int, caso_update: schemas.CasoUpdate):
    db_caso = db.query(models.CasoEpidemiologico).filter(models.CasoEpidemiologico.id == caso_id).first()
    if not db_caso:
        return None
    update_data = caso_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_caso, field, value)
    db.commit()
    db.refresh(db_caso)
    return db_caso


def delete_caso(db: Session, caso_id: int):
    db_caso = db.query(models.CasoEpidemiologico).filter(models.CasoEpidemiologico.id == caso_id).first()
    if not db_caso:
        return None
    db.delete(db_caso)
    db.commit()
    return db_caso
