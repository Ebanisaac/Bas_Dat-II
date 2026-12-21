from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


# ---------- Categorías ----------
class CategoriaCrear(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=250)
    descripcion: str | None = Field(None, max_length=1050)


class CategoriaRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    descripcion: str | None


# ---------- Productos ----------
class ProductoCrear(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=250)
    descripcion: str | None = Field(None, max_length=1050)
    precio: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2, description="El precio debe ser mayor a 0")
    stock: int = Field(..., ge=0, description="El stock no puede ser negativo")
    categoria_id: int = Field(..., gt=0)


class ProductoActualizar(BaseModel):
    nombre: str | None = Field(None, min_length=1, max_length=250)
    descripcion: str | None = Field(None, max_length=1050)
    precio: Decimal | None = Field(None, gt=0, max_digits=10, decimal_places=2)
    stock: int | None = Field(None, ge=0)
    categoria_id: int | None = Field(None, gt=0)


class ProductoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    descripcion: str | None
    precio: Decimal
    stock: int
    disponible: bool
    activo: bool
    categoria_id: int


# ---------- Mesas ----------
class MesaCrear(BaseModel):
    numero: int = Field(..., gt=0)
    capacidad: int = Field(..., gt=0)


class MesaActualizar(BaseModel):
    capacidad: int | None = Field(None, gt=0)


class MesaRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    numero: int
    capacidad: int
    disponible: bool


# ---------- Pedidos ----------
class ItemPedidoCrear(BaseModel):
    producto_id: int = Field(..., gt=0)
    cantidad: int = Field(..., gt=0)


class PedidoCrear(BaseModel):
    mesa_id: int = Field(..., gt=0)
    notas: str | None = Field(None, max_length=250)
    items: list[ItemPedidoCrear] = Field(..., min_length=1)


class DetallePedidoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    producto_id: int
    cantidad: int
    precio_unitario: Decimal
    subtotal: Decimal


class PedidoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    mesa_id: int
    estado: Literal["abierto", "pagado"]
    notas: str | None
    total: Decimal
    fecha_creacion: datetime
    fecha_pago: datetime | None
    detalles: list[DetallePedidoRespuesta]


# ---------- Reportes ----------
class VentasDiaRespuesta(BaseModel):
    fecha: date
    total_ventas: Decimal
    cantidad_pedidos: int


class ProductoMasVendidoRespuesta(BaseModel):
    producto_id: int
    nombre: str
    total_vendido: int


class DetalleEstadoMesa(BaseModel):
    numero: int
    capacidad: int
    estado: str


class EstadoMesasRespuesta(BaseModel):
    total_mesas: int
    mesas_libres: int
    mesas_ocupadas: int
    detalle: list[DetalleEstadoMesa]
