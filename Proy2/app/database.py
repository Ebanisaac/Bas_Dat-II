import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# La URL se toma de la variable de entorno DATABASE_URL (ver README).
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+psycopg:///productos")

engine = create_engine(DATABASE_URL)
Session = sessionmaker(engine)

# Las tablas se crean SOLO con Alembic (alembic upgrade head).
