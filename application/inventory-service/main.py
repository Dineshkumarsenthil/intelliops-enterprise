from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import update
from sqlalchemy.orm import Mapped, Session, mapped_column
from common.core import Base, create_app, db, init_db, user

class Stock(Base):
    __tablename__ = "stock"
    product_id: Mapped[int] = mapped_column(primary_key=True)
    quantity: Mapped[int]

class Item(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

app = create_app("inventory")
init_db()

@app.put("/stock")
def set_stock(i: Item, s: Session = Depends(db), _=Depends(user)):
    s.merge(Stock(**i.model_dump()))
    s.commit()
    return i

def change(s, pid, delta, minimum):
    q = update(Stock).where(Stock.product_id == pid, Stock.quantity >= minimum)
    rows = s.execute(q.values(quantity=Stock.quantity + delta)).rowcount
    s.commit()
    return rows

@app.post("/reserve")
def reserve(i: Item, s: Session = Depends(db), _=Depends(user)):
    if not change(s, i.product_id, -i.quantity, i.quantity):
        raise HTTPException(409, "Not enough stock")
    return i

@app.post("/release")
def release(i: Item, s: Session = Depends(db), _=Depends(user)):
    change(s, i.product_id, i.quantity, 0)
    return i
