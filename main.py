# Import required libraries
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from datetime import date, datetime
import firebase_admin
from firebase_admin import credentials, firestore
import os
from fastapi.middleware.cors import CORSMiddleware

origins = [
    "http://localhost",
    "http://127.0.0.1",
    "http://127.0.0.1:5500",  # since vs live server is being used
]

# Initialize FastAPI

app = FastAPI(title="Subscription Tracker API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # allowing frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Firebase

cred_path = os.path.join(os.path.dirname(__file__), "firebase_key.json")
cred = credentials.Certificate(cred_path)
firebase_admin.initialize_app(cred)

db = firestore.client()

# Pydantic
class Subscription(BaseModel):
    id: str = None  # Firestore auto-generating (if not provided)
    name: str
    amount: float
    billing_cycle: str  # monthly/yearly
    start_date: date
    next_due_date: date
    active: bool = True

# POST /subscriptions

@app.post("/subscriptions", response_model=Subscription)
def add_subscription(sub: Subscription):
    doc_ref = db.collection("subscriptions").document()
    sub.id = doc_ref.id
    # Converting date to ISO string
    sub_dict = sub.dict()
    sub_dict['start_date'] = sub.start_date.isoformat()
    sub_dict['next_due_date'] = sub.next_due_date.isoformat()
    doc_ref.set(sub_dict)
    return sub

# GET /subscriptions

@app.get("/subscriptions", response_model=List[Subscription])
def get_subscriptions():
    docs = db.collection("subscriptions").stream()
    subs = []
    for doc in docs:
        data = doc.to_dict()
        # Converting date strings back to date objects
        data['start_date'] = datetime.strptime(data['start_date'], "%Y-%m-%d").date()
        data['next_due_date'] = datetime.strptime(data['next_due_date'], "%Y-%m-%d").date()
        subs.append(Subscription(**data))
    return subs

# GET /subscriptions/upcoming

@app.get("/subscriptions/upcoming", response_model=List[Subscription])
def get_upcoming_subscriptions():
    today = date.today()
    docs = db.collection("subscriptions").stream()
    upcoming = []
    for doc in docs:
        data = doc.to_dict()
        data['start_date'] = datetime.strptime(data['start_date'], "%Y-%m-%d").date()
        data['next_due_date'] = datetime.strptime(data['next_due_date'], "%Y-%m-%d").date()
        days_until_due = (data['next_due_date'] - today).days
        if 0 <= days_until_due <= 7 and data.get('active', True):
            upcoming.append(Subscription(**data))
    return upcoming

# DELETE /subscriptions/{sub_id}

@app.delete("/subscriptions/{sub_id}")
def delete_subscription(sub_id: str):
    doc_ref = db.collection("subscriptions").document(sub_id)
    doc_snapshot = doc_ref.get()
    if doc_snapshot.exists:
        doc_ref.delete()  # actually remove the document
        return {"message": f"Subscription {sub_id} deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Subscription not found")
