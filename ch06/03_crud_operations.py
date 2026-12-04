"""
Crud operations


"""

import os
from datetime import datetime
from decimal import Decimal

from dotenv import load_dotenv
from sqlalchemy import create_engine, String, Numeric, DateTime, func, select
from sqlalchemy.orm import DeclarativeMeta, DeclarativeBase, Mapped, mapped_column, Session

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL, echo=True)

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

# Create
with Session(engine) as session, session.begin():

    item = Item(name="Ram", description="64GB DDR5", price=Decimal("270.99"))

    session.add(item)

    session.flush()

    created_id = item.id

input("Press Enter to continue...")

#Read
with Session(engine) as session:
    # item = session.query(Item).order_by(Item.id).all() # SQLALCHEMY 1.x
    items = session.scalars(select(Item).order_by(Item.id)).all() # SQLALCHEMY 2.x
    for i in items:
        print(i.id, i.name, i.description, i.price, i.created_at)

input("Press Enter to continue...")

#Update
with Session(engine) as session, session.begin():

    # item = session.query(Item).filter(Item.id == created_id).first()
    item = session.get(Item, created_id)

    if item:
        item.description = "128GB DDR6"
        item.price = Decimal("250.90")
        print(f"Updated price: {item.price}")
    else:
        print(f"Item {created_id} not found.")

input("Press Enter to continue...")

#Delete
with Session(engine) as session, session.begin():
    item = session.get(Item, created_id)
    if item:
        session.delete(item)
        print(f"Deleted item: {item.id}")
    else:
        print(f"Item {created_id} not found.")

input("Press Enter to continue...")
