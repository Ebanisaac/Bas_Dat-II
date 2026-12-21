from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from database import Session
from modelos import Categoria, Producto
from schemas import ProductoCrear, ProductoRespuesta, ProductoActualizar

router = APIRouter(prefix="/productos", tags=["Productos"])


@router.get("", status_code=200, response_model=list[ProductoRespuesta])
def listar_productos(
    categoria_id: int | None = Query(None, description="Filtrar por id de categoría"),
    disponible: bool | None = Query(None, description="Filtrar por disponibilidad (True/False)"),
):
    with Session() as session:
        consulta = select(Producto).order_by(Producto.id)

        if disponible is not None:
            consulta = consulta.where(Producto.disponible == disponible)

        if categoria_id is not None:
            consulta = consulta.where(Producto.categoria_id == categoria_id)

        return session.execute(consulta).scalars().all()


@router.get("/{producto_id}", status_code=200, response_model=ProductoRespuesta)
def obtener_producto(producto_id: int):
    with Session() as session:
        producto = session.get(Producto, producto_id)
        if producto is None:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        return producto


@router.post("", status_code=201, response_model=ProductoRespuesta)
def crear_producto(datos: ProductoCrear):
    with Session() as session:
        if session.get(Categoria, datos.categoria_id) is None:
            raise HTTPException(status_code=404, detail=f"La categoría {datos.categoria_id} no existe")

        nuevo_producto = Producto(**datos.model_dump())
        nuevo_producto.disponible = nuevo_producto.stock > 0
        session.add(nuevo_producto)
        session.commit()
        session.refresh(nuevo_producto)
        return nuevo_producto


@router.put("/{producto_id}", status_code=200, response_model=ProductoRespuesta)
def actualizar_producto(producto_id: int, datos: ProductoActualizar):
    with Session() as session:
        producto = session.get(Producto, producto_id)
        if not producto:
            raise HTTPException(status_code=404, detail="Producto no encontrado")

        # exclude_none evita que un null explícito borre campos obligatorios
        dict_act = datos.model_dump(exclude_unset=True, exclude_none=True)

        if "categoria_id" in dict_act and session.get(Categoria, dict_act["categoria_id"]) is None:
            raise HTTPException(status_code=404, detail=f"La categoría {dict_act['categoria_id']} no existe")

        for clave, valor in dict_act.items():
            setattr(producto, clave, valor)

        # La disponibilidad sigue al stock
        if "stock" in dict_act:
            producto.disponible = producto.stock > 0

        session.commit()
        session.refresh(producto)
        return producto


@router.patch("/{producto_id}/desactivar", status_code=200, response_model=ProductoRespuesta)
def desactivar_producto(producto_id: int):
    """Los productos no se eliminan: se desactivan."""
    with Session() as session:
        producto = session.get(Producto, producto_id)
        if not producto:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        producto.activo = False
        session.commit()
        session.refresh(producto)
        return producto


@router.patch("/{producto_id}/activar", status_code=200, response_model=ProductoRespuesta)
def activar_producto(producto_id: int):
    with Session() as session:
        producto = session.get(Producto, producto_id)
        if not producto:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        producto.activo = True
        session.commit()
        session.refresh(producto)
        return producto
