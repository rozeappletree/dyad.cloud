from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from pathlib import Path

# Use an environment variable to allow overriding the user data path
# Default to './userData' for consistency with the original app's dev mode
USER_DATA_PATH = Path(os.environ.get("DYAD_USER_DATA_PATH", "./userData"))

# Ensure the user data directory exists
USER_DATA_PATH.mkdir(parents=True, exist_ok=True)

SQLALCHEMY_DATABASE_URL = f"sqlite:///{USER_DATA_PATH / 'sqlite.db'}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
