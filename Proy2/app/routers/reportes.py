from datetime import date
from fastapi import APIRouter, Query
from sqlalchemy import func, select

from database import Session
from modelos import Pedido, DetallePedido, Producto, Mesa
from schemas import VentasDiaRespuesta, ProductoMasVendidoRespuesta, EstadoMesasRespuesta

router = APIRouter(prefix="/reportes", tags=["Reportes"])


@router.get("/ventas", status_code=200, response_model=VentasDiaRespuesta)
def ventas_del_dia(fecha: date):
    # Solo se consideran pedidos pagados, según su fecha de pago
    with Session() as session:
        reporte = session.execute(
            select(
                func.coalesce(func.sum(Pedido.total), 0).label("total_ventas"),
                func.count(Pedido.id).label("cantidad_pedidos"),
            ).where(Pedido.estado == "pagado", func.date(Pedido.fecha_pago) == fecha)
        ).one()

        return {"fecha": fecha, "total_ventas": reporte.total_ventas, "cantidad_pedidos": reporte.cantidad_pedidos}


@router.get("/productos-mas-vendidos", status_code=200, response_model=list[ProductoMasVendidoRespuesta])
def productos_mas_vendidos(
    limite: int = Query(5, gt=0, description="Cantidad de productos a retornar")
):
    with Session() as session:
        # Unir DetallePedido con Pedido (solo pagados) y agrupar por producto
        consulta = (
            select(
                Producto.id.label("producto_id"),
                Producto.nombre.label("nombre"),
                func.sum(DetallePedido.cantidad).label("total_vendido"),
            )
            .join(DetallePedido, Producto.id == DetallePedido.producto_id)
            .join(Pedido, DetallePedido.pedido_id == Pedido.id)
            .where(Pedido.estado == "pagado")
            .group_by(Producto.id, Producto.nombre)
            .order_by(func.sum(DetallePedido.cantidad).desc())
            .limit(limite)
        )

        resultados = session.execute(consulta).all()
        return [{"producto_id": r.producto_id, "nombre": r.nombre, "total_vendido": r.total_vendido} for r in resultados]


@router.get("/estado-mesas", status_code=200, response_model=EstadoMesasRespuesta)
def estado_mesas():
    with Session() as session:
        lista_mesas = session.execute(select(Mesa).order_by(Mesa.numero)).scalars().all()

        libres = sum(1 for m in lista_mesas if m.disponible)
        ocupadas = len(lista_mesas) - libres

        return {
            "total_mesas": len(lista_mesas),
            "mesas_libres": libres,
            "mesas_ocupadas": ocupadas,
            "detalle": [
                {"numero": m.numero, "capacidad": m.capacidad, "estado": "libre" if m.disponible else "ocupada"}
                for m in lista_mesas
            ],
        }
