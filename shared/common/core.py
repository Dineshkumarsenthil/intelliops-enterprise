import os, time, jwt
from fastapi import FastAPI, Header, HTTPException, Request, Response
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session

SECRET = os.environ["JWT_SECRET"]
engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
REQUESTS = Counter("http_requests_total", "Requests", ["service", "status"])

class Base(DeclarativeBase):
    pass

def db():
    with Session(engine) as s:
        yield s

def init_db():
    for attempt in range(30):
        try:
            return Base.metadata.create_all(engine)
        except Exception:
            if attempt == 29:
                raise
            time.sleep(2)

def user(authorization: str = Header("")):
    try:
        return jwt.decode(authorization.removeprefix("Bearer "), SECRET, algorithms=["HS256"])["sub"]
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid or missing token")

def create_app(name):
    app = FastAPI(title=name)

    @app.middleware("http")
    async def count(request: Request, call_next):
        response = await call_next(request)
        REQUESTS.labels(name, str(response.status_code)).inc()
        return response

    @app.get("/health")
    def health():
        return {"status": "ok", "service": name}

    @app.get("/ready")
    def ready():
        with engine.connect() as c:
            c.execute(text("SELECT 1"))
        return {"status": "ready"}

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    return app
