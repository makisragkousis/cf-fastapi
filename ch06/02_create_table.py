"""
Create table using SQLAlchemy

TABLE Item

python ch6/02_create_table.py
"""

import os
from datetime import datetime
from decimal import Decimal

from dotenv import load_dotenv
from sqlalchemy import create_engine, String, Numeric, DateTime, func
from sqlalchemy.orm import DeclarativeMeta, DeclarativeBase, Mapped, mapped_column

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

class Base(DeclarativeBase):
    pass

class Item(Base):
    __tablename__ = "items"

    # id = Column(Integer, primary_key=True) # SQLAlchemy version 1.x
    id: Mapped[int] = mapped_column(primary_key=True) # SQLAlchemy version 2.x

    name: Mapped[str] = mapped_column(String(100), index=True)

    description: Mapped[str] = mapped_column(String(500))

    price: Mapped[Decimal] = mapped_column(Numeric(10,2))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


Base.metadata.create_all(engine)
print("Table 'items' created")