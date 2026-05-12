from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.retriever import get_retriever
from core.llm_service import extract_context_summary, generate_empathetic_response

app = FastAPI(title="Customer Support Intelligence API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

retriever = get_retriever()

class QueryRequest(BaseModel):
    query: str

class SummaryRequest(BaseModel):
    text: str

class TicketRequest(BaseModel):
    customer: str
    issue: str
    priority: str

tickets_db = [
    {"id": "TKT-1042", "customer": "Alice Smith", "issue": "Missing Package", "status": "Open", "priority": "High", "time": "2 hrs ago"},
    {"id": "TKT-1043", "customer": "Bob Jones", "issue": "Refund Request", "status": "Pending", "priority": "Medium", "time": "4 hrs ago"},
    {"id": "TKT-1044", "customer": "Charlie Davis", "issue": "App Sync Error", "status": "Open", "priority": "High", "time": "1 day ago"},
    {"id": "TKT-1045", "customer": "Diana Prince", "issue": "Login Issue", "status": "Resolved", "priority": "Low", "time": "2 days ago"}
]

class SummaryRequest(BaseModel):
    text: str

@app.post("/api/search")
def search_policy(req: QueryRequest):
    if not req.query:
        return {"policy": None, "suggested_response": ""}
    
    results = retriever.search(req.query, top_k=1)
    if not results:
         return {"policy": None, "suggested_response": "I couldn't find a specific policy for this issue. Could you provide more details?"}
    
    best_match = results[0]
    suggested_response = generate_empathetic_response(best_match['content'], req.query)
    
    return {
        "policy": best_match,
        "suggested_response": suggested_response
    }

@app.post("/api/summarize")
def summarize_context(req: SummaryRequest):
    if not req.text:
        return {"summary": {}}
    
    summary = extract_context_summary(req.text)
    return {"summary": summary}

@app.get("/api/knowledge")
def get_knowledge():
    # If the retriever is JSONRetriever it has .documents
    if hasattr(retriever, 'documents'):
        return {"policies": retriever.documents}
    return {"policies": []}

@app.get("/api/tickets")
def get_tickets():
    return {"tickets": tickets_db}

@app.post("/api/tickets")
def create_ticket(req: TicketRequest):
    new_id = f"TKT-{1046 + len(tickets_db) - 4}"
    new_ticket = {
        "id": new_id,
        "customer": req.customer,
        "issue": req.issue,
        "status": "Open",
        "priority": req.priority,
        "time": "Just now"
    }
    tickets_db.insert(0, new_ticket)
    return {"message": "Success", "ticket": new_ticket}

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Serve the static frontend
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend_web")
os.makedirs(frontend_dir, exist_ok=True)
app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="static")
