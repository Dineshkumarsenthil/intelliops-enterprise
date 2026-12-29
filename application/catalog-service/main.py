import json, os, redis
from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Mapped, Session, mapped_column
from common.core import Base, create_app, db, init_db, user

class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    price: Mapped[int]

class NewProduct(BaseModel):
    name: str
    price: int = Field(gt=0)

cache = redis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"), socket_timeout=1)
app = create_app("catalog")
init_db()

def view(p):
    return {"id": p.id, "name": p.name, "price": p.price}

@app.post("/products", status_code=201)
def add(n: NewProduct, s: Session = Depends(db), _=Depends(user)):
    p = Product(**n.model_dump())
    s.add(p)
    s.commit()
    try:
        cache.delete("products")
    except redis.RedisError:
        pass
    return view(p)

@app.get("/products")
def all_products(s: Session = Depends(db)):
    try:
        if hit := cache.get("products"):
            return json.loads(hit)
    except redis.RedisError:
        pass
    data = [view(p) for p in s.scalars(select(Product))]
    try:
        cache.setex("products", 60, json.dumps(data))
    except redis.RedisError:
        pass
    return data

@app.get("/products/{pid}")
def one(pid: int, s: Session = Depends(db)):
    if not (p := s.get(Product, pid)):
        raise HTTPException(404, "Not found")
    return view(p)
