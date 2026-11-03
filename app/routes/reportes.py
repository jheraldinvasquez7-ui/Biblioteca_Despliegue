from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import reporte as reporte_controller
from app.core.dependencies import Staff, get_db
from app.schemas.pagina import Pagina
from app.schemas.reporte import (ReporteAutor, ReporteCategoria, ReporteLibroMasPrestado,
                                 ReportePrestamoVencido, ReporteResumen, ReporteSocioMulta)

router = APIRouter(prefix="/reportes", tags=["Reportes"])


def _pagina(items, skip: int, limit: int):
    return {"items": items[skip:skip + limit], "total": len(items), "skip": skip, "limit": limit}


@router.get("/libros-mas-prestados", response_model=Pagina[ReporteLibroMasPrestado])
def libros_mas_prestados(staff: Staff, limite: int = Query(5, ge=1, le=100), db: Session = Depends(get_db)):
    items = reporte_controller.get_libros_mas_prestados(db, limite)
    return _pagina(items, 0, limite)


@router.get("/categorias", response_model=Pagina[ReporteCategoria])
def reporte_categorias(staff: Staff, db: Session = Depends(get_db), skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)):
    return _pagina(reporte_controller.get_reporte_categorias(db), skip, limit)


@router.get("/prestamos-vencidos", response_model=Pagina[ReportePrestamoVencido])
def prestamos_vencidos(staff: Staff, db: Session = Depends(get_db), skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)):
    return _pagina(reporte_controller.get_prestamos_vencidos(db), skip, limit)


@router.get("/socios-con-multas", response_model=Pagina[ReporteSocioMulta])
def socios_con_multas(staff: Staff, db: Session = Depends(get_db), skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)):
    return _pagina(reporte_controller.get_socios_con_multas(db), skip, limit)


@router.get("/autores", response_model=Pagina[ReporteAutor])
def reporte_autores(staff: Staff, db: Session = Depends(get_db), skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)):
    return _pagina(reporte_controller.get_reporte_autores(db), skip, limit)


@router.get("/resumen", response_model=ReporteResumen)
def resumen_general(staff: Staff, db: Session = Depends(get_db)):
    return reporte_controller.get_resumen_general(db)
