"""
FastAPI integration

python 04_fastapi_integration.py
"""

import os
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import create_engine, String, Numeric, DateTime, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Base(DeclarativeBase):
    pass

class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True) # SQLAlchemy version 2.x
    name: Mapped[str] = mapped_column(String(100), index=True)
    description: Mapped[str] = mapped_column(String(500))
    price: Mapped[Decimal] = mapped_column(Numeric(10,2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

Base.metadata.create_all(engine)

SessionDep = Annotated[Session, Depends(get_db)]

class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

class ItemOut(ItemCreate):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

app = FastAPI()

@app.post("/items/", response_model=ItemOut, status_code=201)
async def create_item(item: ItemCreate, db: SessionDep):

    with db.begin():
        db_item = Item(**item.model_dump())
        db.add(db_item)

    db.refresh(db_item)

    return db_item

@app.get("/items/", response_model=list[ItemOut])
async def get_items(db: SessionDep):
    return db.scalars(select(Item).order_by(Item.price)).all()


@app.get("/items/{item_id}", response_model=ItemOut)
async def get_item(item_id: int, db: SessionDep):
    item = db.get(Item, item_id)

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    return item

@app.put("/items/{item_id}", response_model=ItemOut)
def update_item(item_id: int, item: ItemCreate, db: SessionDep):
    with db.begin():
        db_item = db.get(Item, item_id)

        if db_item is None:
            raise HTTPException(status_code=404, detail="Item not found")

        for key, value in item.model_dump().items():
            setattr(db_item, key, value)

    db.refresh(db_item)

    return db_item

@app.delete("/items/{item_id}", status_code=204)
async def delete_item(item_id: int, db: SessionDep):

    with db.begin():
        db_item = db.get(Item, item_id)

        if db_item is None:
            raise HTTPException(status_code=404, detail="Item not found")

        db.delete(db_item)

        return None