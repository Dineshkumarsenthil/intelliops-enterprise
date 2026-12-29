import uuid
from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field
from common.core import create_app, init_db, user

class Payment(BaseModel):
    amount: int = Field(gt=0)

app = create_app("payment")
init_db()

@app.post("/pay")
def pay(p: Payment, _=Depends(user)):
    # Simulation only: large amounts are declined so you can test failures
    if p.amount > 100000:
        raise HTTPException(402, "Simulated decline")
    return {"transaction_id": str(uuid.uuid4()), "status": "SIMULATED"}
