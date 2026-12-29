import importlib.util, os, sys, tempfile, time, jwt
sys.path.insert(0, "shared")
os.environ["JWT_SECRET"] = "test-only-secret-not-for-real-use-123"
os.environ["DATABASE_URL"] = "sqlite:///" + tempfile.mkdtemp() + "/t.db"
from fastapi.testclient import TestClient

def client(name):
    spec = importlib.util.spec_from_file_location(name, f"application/{name}-service/main.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return TestClient(m.app)

token = jwt.encode({"sub": "a@b.c", "exp": int(time.time()) + 60}, os.environ["JWT_SECRET"], "HS256")
auth = {"Authorization": f"Bearer {token}"}

def test_login():
    c = client("auth")
    body = {"email": "x@y.z", "password": "password123"}
    assert c.post("/register", json=body).status_code == 201
    assert "access_token" in c.post("/login", json=body).json()

def test_stock_and_payment():
    i = client("inventory")
    i.put("/stock", json={"product_id": 1, "quantity": 2}, headers=auth)
    assert i.post("/reserve", json={"product_id": 1, "quantity": 3}, headers=auth).status_code == 409
    p = client("payment")
    assert p.post("/pay", json={"amount": 10}).status_code == 401
    assert p.post("/pay", json={"amount": 200000}, headers=auth).status_code == 402
