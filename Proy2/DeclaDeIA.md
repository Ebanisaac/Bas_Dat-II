Declaración de Uso de Inteligencia Artificial
Hago constar que durante el desarrollo de este proyecto se utilizó la herramienta de Inteligencia Artificial (ChatGPT y Gemini) como apoyo.

Usos específicos de la herramienta:
1. Resolución de dudas conceptuales: Comprensión del uso de session.flush() en SQLAlchemy para manejar transacciones atómicas y recuperacion de claves primarias autoincrementales sin cerrar la transacción.
2. Depuración y corrección de errores: Diagnóstico de excepciones como UnboundLocalError, errores sintácticos en consultas select().where(), y ajustes en esquemas de Pydantic con Field, tambien en la revision de las Tablas Modelos.py.
3. Estructuración del proyecto: Guía en la modularización de la aplicación FastAPI utilizando `APIRouter'.
4. En la generacion del seed.py

Adaptación y comprensión:
Todo el código sugerido por la IA fue revisado, adaptado e integrado manualmente para cumplir con el modelo relacional propuesto y los requisitos específicos de las reglas de negocio solicitadas en la pauta de la asignatura.


------------------------------------------------------------
ACTUALIZACIÓN (revisión final del proyecto)
------------------------------------------------------------
Para la versión final utilicé Claude (Anthropic) para detectar y corregir errores de mi proyecto. Claude NO escribió el proyecto desde cero: revisó mi código y propuso/aplicó las correcciones que se listan a continuación. Estas partes fueron generadas o reescritas con ayuda de IA:

- schemas.py: corrección del nombre Category_create, schemas de respuesta (CategoryResponse, ProductResponse, TableResponse, OrderResponse, OrderDetailResponse) y restricciones Field.
- Modelos.py: campo is_active en Product, category_id obligatorio, campo paid_at en Order y CheckConstraint.
- routers/: validación de categoría existente al crear/actualizar productos, endpoints deactivate/activate, códigos 409, y respuestas de pedidos con su detalle (función _cargar_orden en orders.py).
- reports.py: las ventas del día se filtran por fecha de pago (paid_at).
- database.py, alembic/env.py y la migración inicial: eliminación de create_all y generación de la migración con alembic revision --autogenerate.
- seed.py: ampliado con un pedido pagado y uno abierto.
- README.md redactado con ayuda de IA.

Qué debo entender y poder explicar (completar con mis propias palabras antes de entregar): por qué las tablas se crean solo con Alembic, la diferencia entre availability e is_active, por qué se recarga el pedido con selectinload antes de responder, y por qué se usa 409 en conflictos de negocio.


------------------------------------------------------------
ACTUALIZACIÓN: nombres en español
------------------------------------------------------------
Con ayuda de Claude (Anthropic) se tradujeron al español los nombres del código para seguir la convención de los materiales de clase y de la pauta (Categoría, Producto, Mesa, Pedido, DetallePedido): archivos (modelos.py y los routers categorias, productos, mesas, pedidos, reportes), clases, tablas, columnas, rutas, parámetros, esquemas de Pydantic y funciones. Se regeneró la migración de Alembic para que coincida con los nuevos nombres. La lógica y las reglas de negocio no cambiaron.
