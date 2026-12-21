from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from database import Session
from modelos import Categoria
from schemas import CategoriaCrear, CategoriaRespuesta

router = APIRouter(prefix="/categorias", tags=["Categorías"])


@router.get("", status_code=200, response_model=list[CategoriaRespuesta])
def listar_categorias():
    with Session() as session:
        return session.execute(select(Categoria)).scalars().all()


@router.post("", status_code=201, response_model=CategoriaRespuesta)
def crear_categoria(categoria: CategoriaCrear):
    with Session() as session:
        categoria_existente = session.execute(
            select(Categoria).where(Categoria.nombre == categoria.nombre)
        ).scalar_one_or_none()
        if categoria_existente:
            raise HTTPException(status_code=409, detail=f"La categoría '{categoria.nombre}' ya existe.")

        nueva_categoria = Categoria(**categoria.model_dump())
        session.add(nueva_categoria)
        session.commit()
        session.refresh(nueva_categoria)
        return nueva_categoria


@router.delete("/{categoria_id}", status_code=200)
def eliminar_categoria(categoria_id: int):
    with Session() as session:
        categoria = session.get(Categoria, categoria_id)
        if not categoria:
            raise HTTPException(status_code=404, detail="Categoría no encontrada")
        if len(categoria.productos) > 0:
            raise HTTPException(status_code=409, detail="No se puede eliminar la categoría porque tiene productos asociados.")

        session.delete(categoria)
        session.commit()
        return {"mensaje": "Categoría eliminada exitosamente"}
