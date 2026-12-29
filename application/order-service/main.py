import httpx
from fastapi import Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Mapped, Session, mapped_column
from common.core import Base, create_app, db, init_db, user

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str]
    product_id: Mapped[int]
    quantity: Mapped[int]
    total: Mapped[int]

class NewOrder(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

app = create_app("order")
init_db()

@app.post("/orders", status_code=201)
def place(o: NewOrder, email=Depends(user), authorization: str = Header(""), s: Session = Depends(db)):
    with httpx.Client(headers={"Authorization": authorization}, timeout=5) as h:
        p = h.get(f"http://catalog:8000/products/{o.product_id}")
        if p.status_code != 200:
            raise HTTPException(404, "Product not found")
        total = p.json()["price"] * o.quantity
        if h.post("http://inventory:8000/reserve", json=o.model_dump()).status_code != 200:
            raise HTTPException(409, "Not enough stock")
        try:
            paid = h.post("http://payment:8000/pay", json={"amount": total}).status_code == 200
        except httpx.HTTPError:
            paid = False
        if not paid:
            h.post("http://inventory:8000/release", json=o.model_dump())
            raise HTTPException(402, "Payment failed")
    row = Order(email=email, total=total, **o.model_dump())
    s.add(row)
    s.commit()
    return {"order_id": row.id, "total": total}
