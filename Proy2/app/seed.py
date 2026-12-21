from decimal import Decimal
from datetime import datetime, timezone

from sqlalchemy import select, func

from database import Session
from modelos import Categoria, Producto, Mesa, Pedido, DetallePedido


def cargar_datos_iniciales():
    # Requiere haber corrido antes: alembic upgrade head
    with Session() as session:
        if session.execute(select(func.count(Categoria.id))).scalar_one() > 0:
            print("La base de datos ya contiene información inicial.")
            return

        print("Insertando datos iniciales...")
        cat_entradas = Categoria(nombre="Entradas", descripcion="Platos para compartir")
        cat_fondos = Categoria(nombre="Platos de Fondo", descripcion="Platos principales")
        cat_bebidas = Categoria(nombre="Bebidas", descripcion="Jugos y refrescos")
        cat_postres = Categoria(nombre="Postres", descripcion="Dulces")
        session.add_all([cat_entradas, cat_fondos, cat_bebidas, cat_postres])
        session.flush()

        prod1 = Producto(nombre="Empanadas de Pino", descripcion="2 unidades tradicionales", precio=Decimal("3500.00"), stock=20, disponible=True, categoria_id=cat_entradas.id)
        prod2 = Producto(nombre="Lomo a lo Pobre", descripcion="Lomo con papas fritas y huevo", precio=Decimal("12500.00"), stock=3, disponible=True, categoria_id=cat_fondos.id)
        prod3 = Producto(nombre="Jugo Natural de Frambuesa", descripcion="Vaso 500ml", precio=Decimal("2800.00"), stock=1, disponible=True, categoria_id=cat_bebidas.id)
        prod4 = Producto(nombre="Leche Asada", descripcion="Postre tradicional", precio=Decimal("3000.00"), stock=10, disponible=True, categoria_id=cat_postres.id)
        session.add_all([prod1, prod2, prod3, prod4])

        mesa1 = Mesa(numero=1, capacidad=2, disponible=True)
        mesa2 = Mesa(numero=2, capacidad=4, disponible=True)
        mesa3 = Mesa(numero=3, capacidad=6, disponible=False)  # tiene un pedido abierto (abajo)
        session.add_all([mesa1, mesa2, mesa3])
        session.flush()

        ahora = datetime.now(timezone.utc)

        # Pedido pagado (para probar reportes)
        pagado = Pedido(mesa_id=mesa1.id, estado="pagado", total=Decimal("10000.00"), fecha_creacion=ahora, fecha_pago=ahora)
        session.add(pagado)
        session.flush()
        session.add_all([
            DetallePedido(pedido_id=pagado.id, producto_id=prod1.id, cantidad=2, precio_unitario=Decimal("3500.00"), subtotal=Decimal("7000.00")),
            DetallePedido(pedido_id=pagado.id, producto_id=prod4.id, cantidad=1, precio_unitario=Decimal("3000.00"), subtotal=Decimal("3000.00")),
        ])

        # Pedido abierto
        abierto = Pedido(mesa_id=mesa3.id, estado="abierto", notas="Sin ají", total=Decimal("15300.00"))
        session.add(abierto)
        session.flush()
        session.add_all([
            DetallePedido(pedido_id=abierto.id, producto_id=prod2.id, cantidad=1, precio_unitario=Decimal("12500.00"), subtotal=Decimal("12500.00")),
            DetallePedido(pedido_id=abierto.id, producto_id=prod3.id, cantidad=1, precio_unitario=Decimal("2800.00"), subtotal=Decimal("2800.00")),
        ])
        prod2.stock -= 1
        prod3.stock -= 1
        prod3.disponible = False

        session.commit()
        print("¡Datos de prueba cargados exitosamente!")


if __name__ == "__main__":
    cargar_datos_iniciales()
