from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal
from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database import Session
from modelos import Pedido, DetallePedido, Producto, Mesa
from schemas import PedidoCrear, PedidoRespuesta

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


def _cargar_pedido(session, pedido_id: int):
    """Devuelve el pedido con su detalle ya cargado."""
    return session.execute(
        select(Pedido).options(selectinload(Pedido.detalles)).where(Pedido.id == pedido_id)
    ).scalar_one_or_none()


@router.get("", status_code=200, response_model=list[PedidoRespuesta])
def listar_pedidos(
    estado: Literal["abierto", "pagado"] | None = Query(None, description="Filtrar por estado"),
    monto_minimo: Decimal | None = Query(None, ge=0, description="Filtrar por monto total mínimo"),
):
    with Session() as session:
        consulta = select(Pedido).options(selectinload(Pedido.detalles)).order_by(Pedido.fecha_creacion.desc())

        if estado:
            consulta = consulta.where(Pedido.estado == estado)
        if monto_minimo is not None:
            consulta = consulta.where(Pedido.total >= monto_minimo)

        return session.execute(consulta).scalars().all()


@router.post("", status_code=201, response_model=PedidoRespuesta)
def crear_pedido(datos: PedidoCrear):
    with Session() as session:
        mesa = session.get(Mesa, datos.mesa_id)
        if not mesa:
            raise HTTPException(status_code=404, detail="Mesa no encontrada")

        pedido_abierto = session.execute(
            select(Pedido).where(Pedido.mesa_id == datos.mesa_id, Pedido.estado == "abierto")
        ).scalars().first()
        if pedido_abierto or not mesa.disponible:
            raise HTTPException(status_code=409, detail=f"La mesa número {mesa.numero} ya está ocupada.")

        mesa.disponible = False
        nuevo_pedido = Pedido(mesa_id=datos.mesa_id, notas=datos.notas, estado="abierto", total=Decimal("0.00"))
        session.add(nuevo_pedido)
        session.flush()

        total_calculado = Decimal("0.00")
        for item in datos.items:
            producto = session.get(Producto, item.producto_id)
            if not producto:
                raise HTTPException(status_code=404, detail=f"El producto con ID {item.producto_id} no existe.")
            if not producto.activo or not producto.disponible:
                raise HTTPException(status_code=409, detail=f"El producto '{producto.nombre}' no está disponible.")
            if producto.stock < item.cantidad:
                raise HTTPException(status_code=409, detail=f"Stock insuficiente para '{producto.nombre}'. Disponible: {producto.stock}")

            producto.stock -= item.cantidad
            if producto.stock == 0:
                producto.disponible = False

            subtotal = producto.precio * item.cantidad
            total_calculado += subtotal
            session.add(DetallePedido(pedido_id=nuevo_pedido.id, producto_id=producto.id, cantidad=item.cantidad, precio_unitario=producto.precio, subtotal=subtotal))

        nuevo_pedido.total = total_calculado
        session.commit()
        return _cargar_pedido(session, nuevo_pedido.id)


@router.get("/{pedido_id}", status_code=status.HTTP_200_OK, response_model=PedidoRespuesta)
def obtener_pedido(pedido_id: int):
    with Session() as session:
        pedido = _cargar_pedido(session, pedido_id)
        if not pedido:
            raise HTTPException(status_code=404, detail="Pedido no encontrado")
        return pedido


@router.post("/{pedido_id}/pagar", status_code=status.HTTP_200_OK, response_model=PedidoRespuesta)
def pagar_pedido(pedido_id: int):
    with Session() as session:
        pedido = _cargar_pedido(session, pedido_id)
        if not pedido:
            raise HTTPException(status_code=404, detail="Pedido no encontrado")
        if pedido.estado != "abierto":
            raise HTTPException(status_code=409, detail=f"El pedido ya no está abierto (Estado actual: '{pedido.estado}').")

        pedido.estado = "pagado"
        pedido.fecha_pago = datetime.now(timezone.utc)
        mesa = session.get(Mesa, pedido.mesa_id)
        if mesa:
            mesa.disponible = True

        session.commit()
        return _cargar_pedido(session, pedido_id)
