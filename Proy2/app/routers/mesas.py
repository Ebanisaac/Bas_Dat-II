from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from database import Session
from modelos import Mesa
from schemas import MesaCrear, MesaActualizar, MesaRespuesta

router = APIRouter(prefix="/mesas", tags=["Mesas"])


@router.get("", status_code=200, response_model=list[MesaRespuesta])
def listar_mesas():
    with Session() as session:
        return session.execute(select(Mesa).order_by(Mesa.numero)).scalars().all()


@router.get("/{numero}", status_code=200, response_model=MesaRespuesta)
def obtener_mesa(numero: int):
    with Session() as session:
        mesa = session.execute(select(Mesa).where(Mesa.numero == numero)).scalar_one_or_none()
        if not mesa:
            raise HTTPException(status_code=404, detail="Mesa no encontrada")
        return mesa


@router.post("", status_code=201, response_model=MesaRespuesta)
def crear_mesa(datos: MesaCrear):
    with Session() as session:
        mesa_existente = session.execute(select(Mesa).where(Mesa.numero == datos.numero)).scalar_one_or_none()
        if mesa_existente:
            raise HTTPException(status_code=409, detail=f"La mesa número {datos.numero} ya existe")

        nueva_mesa = Mesa(**datos.model_dump())
        session.add(nueva_mesa)
        session.commit()
        session.refresh(nueva_mesa)
        return nueva_mesa


@router.patch("/{numero}", status_code=200, response_model=MesaRespuesta)
def actualizar_mesa(numero: int, datos: MesaActualizar):
    # El estado (libre/ocupada) solo cambia al crear o pagar pedidos.
    with Session() as session:
        mesa = session.execute(select(Mesa).where(Mesa.numero == numero)).scalar_one_or_none()
        if not mesa:
            raise HTTPException(status_code=404, detail="Mesa no encontrada")

        for clave, valor in datos.model_dump(exclude_unset=True, exclude_none=True).items():
            setattr(mesa, clave, valor)

        session.commit()
        session.refresh(mesa)
        return mesa
