from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date
from dateutil.relativedelta import relativedelta
import firebase_admin
from firebase_admin import credentials, firestore

# -------------------- FIREBASE INIT --------------------

if not firebase_admin._apps:
    cred = credentials.Certificate("firebase_key.json")
    firebase_admin.initialize_app(cred)

db = firestore.client()

# -------------------- APP --------------------

app = FastAPI(title="Subscription Tracker API")

# -------------------- MODELS --------------------

class Subscription(BaseModel):
    name: str
    category: str
    amount: float
    billing_cycle: str   # Monthly / Yearly
    start_date: date
    reminder_days: int

# -------------------- HELPERS --------------------

def calculate_next_renewal(start_date: date, cycle: str) -> date:
    if cycle == "Monthly":
        return start_date + relativedelta(months=1)
    if cycle == "Yearly":
        return start_date + relativedelta(years=1)
    return start_date

# -------------------- ROUTES --------------------

@app.post("/subscriptions")
def add_subscription(sub: Subscription):
    next_renewal = calculate_next_renewal(sub.start_date, sub.billing_cycle)

    data = {
        "name": sub.name,
        "category": sub.category,
        "amount": sub.amount,
        "billing_cycle": sub.billing_cycle,
        "start_date": sub.start_date.isoformat(),
        "next_renewal": next_renewal.isoformat(),
        "reminder_days": sub.reminder_days,
        "is_active": True
    }

    db.collection("subscriptions").add(data)
    return {"message": "Subscription added"}

@app.get("/subscriptions")
def get_subscriptions():
    subs = db.collection("subscriptions").where("is_active", "==", True).stream()
    result = []

    for sub in subs:
        data = sub.to_dict()
        data["id"] = sub.id
        result.append(data)

    return result

@app.get("/subscriptions/upcoming")
def upcoming(days: int = 30):
    today = date.today()
    subs = db.collection("subscriptions").where("is_active", "==", True).stream()

    upcoming = []
    for sub in subs:
        data = sub.to_dict()
        renewal = date.fromisoformat(data["next_renewal"])
        if 0 <= (renewal - today).days <= days:
            data["id"] = sub.id
            upcoming.append(data)

    return upcoming

@app.delete("/subscriptions/{sub_id}")
def cancel(sub_id: str):
    ref = db.collection("subscriptions").document(sub_id)
    if not ref.get().exists:
        raise HTTPException(status_code=404, detail="Not found")

    ref.update({"is_active": False})
    return {"message": "Cancelled"}
