import hashlib, hmac, os, time, jwt
from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Mapped, Session, mapped_column
from common.core import Base, SECRET, create_app, db, init_db

class User(Base):
    __tablename__ = "users"
    email: Mapped[str] = mapped_column(primary_key=True)
    password: Mapped[str]

class Creds(BaseModel):
    email: str
    password: str = Field(min_length=8)

def hashed(pw, salt):
    return salt.hex() + ":" + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 600_000).hex()

app = create_app("auth")
init_db()

@app.post("/register", status_code=201)
def register(c: Creds, s: Session = Depends(db)):
    if s.get(User, c.email):
        raise HTTPException(409, "User exists")
    s.add(User(email=c.email, password=hashed(c.password, os.urandom(16))))
    s.commit()
    return {"email": c.email}

@app.post("/login")
def login(c: Creds, s: Session = Depends(db)):
    u = s.get(User, c.email)
    if not u or not hmac.compare_digest(u.password, hashed(c.password, bytes.fromhex(u.password.split(":")[0]))):
        raise HTTPException(401, "Bad credentials")
    return {"access_token": jwt.encode({"sub": c.email, "exp": int(time.time()) + 3600}, SECRET, "HS256")}
