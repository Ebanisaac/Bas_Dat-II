from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import categorias, productos, mesas, pedidos, reportes


app = FastAPI(
    title="API Restaurante",
    description="Sistema de gestión de carta, mesas, pedidos y reportes",
    version="1.0.0"
)


# CORS para el frontend (como en 6-fastapi-auth, origen del frontend en desarrollo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["*"],
)


@app.get("/")
def raiz():
    return {"mensaje": "API Restaurante Activa"}


app.include_router(categorias.router)
app.include_router(productos.router)
app.include_router(mesas.router)
app.include_router(pedidos.router)
app.include_router(reportes.router)
