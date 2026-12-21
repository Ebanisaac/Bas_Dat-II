# API Restaurante – Proyecto 2 (Base de Datos II)

API REST con FastAPI + SQLAlchemy + PostgreSQL para gestionar la carta, las mesas y los pedidos de un restaurante.
Las tablas se versionan con Alembic.

## Requisitos
- Python 3.11 o superior
- PostgreSQL en ejecución

## Instalación
```bash
cd app
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install alembic "fastapi[standard]" "psycopg[binary]" sqlalchemy uvicorn
```

## Base de datos
1. Crear la base de datos (por defecto se llama `productos`):
   ```bash
   createdb productos
   ```
2. Si tu conexión es distinta, define la variable de entorno (la usan la API y Alembic):
   ```bash
   export DATABASE_URL="postgresql+psycopg://usuario:clave@localhost:5432/productos"
   ```
3. Crear las tablas con Alembic (no se usa `create_all`):
   ```bash
   alembic upgrade head
   ```
4. Cargar datos de prueba (categorías, productos, mesas, un pedido pagado y uno abierto):
   ```bash
   python seed.py
   ```

## Ejecutar
```bash
fastapi dev main.py        # o: uvicorn main:app --reload
```
Documentación interactiva: http://127.0.0.1:8000/docs

## Endpoints
| Recurso | Endpoints |
|---|---|
| Categorías | `GET /categorias`, `POST /categorias`, `DELETE /categorias/{categoria_id}` (solo si no tiene productos) |
| Productos | `GET /productos?categoria_id=&disponible=`, `GET /productos/{producto_id}`, `POST /productos`, `PUT /productos/{producto_id}`, `PATCH /productos/{producto_id}/desactivar`, `PATCH /productos/{producto_id}/activar` |
| Mesas | `GET /mesas`, `GET /mesas/{numero}`, `POST /mesas`, `PATCH /mesas/{numero}` |
| Pedidos | `GET /pedidos?estado=&monto_minimo=`, `GET /pedidos/{pedido_id}`, `POST /pedidos`, `POST /pedidos/{pedido_id}/pagar` |
| Reportes | `GET /reportes/ventas?fecha=YYYY-MM-DD`, `GET /reportes/productos-mas-vendidos?limite=N`, `GET /reportes/estado-mesas` |

## Reglas principales
- Los productos no se eliminan: se desactivan (`activo = false`).
- Crear un pedido: la mesa no debe tener otro pedido abierto (queda ocupada); los productos deben estar activos y con stock suficiente; se descuenta el stock (si llega a 0 el producto queda no disponible) y se calcula el total.
- Pagar un pedido: solo si está abierto; registra `fecha_pago` y libera la mesa.
- Las ventas del día consideran solo pedidos pagados, según su fecha de pago (UTC).

## Códigos de estado
200/201 en éxito; 404 recurso no encontrado; 409 conflicto con las reglas de negocio (mesa ocupada, stock insuficiente, nombre duplicado, pedido ya pagado); 422 datos inválidos.

## Declaración de IA
Ver `Declaracion_de_IA.txt`.
