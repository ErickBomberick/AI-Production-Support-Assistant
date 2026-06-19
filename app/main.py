from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pydantic import BaseModel
from app.ai import analyze_support_ticket

from app.database import (
    get_ticket_by_id,
    get_tickets,
    init_db,
    save_ticket_analysis,
    update_ticket_status,
)

app = FastAPI(
    title="AI Production Support Assistant",
    description="AI assistant for support ticket triage, log analysis and production support workflows.",
    version="0.1.0",
)

app.mount("/static", StaticFiles(directory="static"), name="static")

init_db()

class TicketAnalyzeRequest(BaseModel):
    title: str
    description: str
    error_log: str | None = None
    affected_module: str | None = None

class TicketStatusUpdateRequest(BaseModel):
    status: str


@app.get("/")
def root():
    return FileResponse("static/index.html")


@app.get("/health")
def health():
    return {
        "status": "ok"
    }

@app.post("/tickets/analyze")
def analyze_ticket(request: TicketAnalyzeRequest):
    if not request.title.strip():
        raise HTTPException(
            status_code=400,
            detail="Titlul ticketului nu poate fi gol."
        )

    if not request.description.strip():
        raise HTTPException(
            status_code=400,
            detail="Descrierea ticketului nu poate fi goală."
        )

    try:
        analysis = analyze_support_ticket(
            title=request.title,
            description=request.description,
            error_log=request.error_log,
            affected_module=request.affected_module,
        )

        ticket_id = save_ticket_analysis(
            title=request.title,
            description=request.description,
            affected_module=request.affected_module,
            error_log=request.error_log,
            analysis=analysis,
        )

        return {
            "ticket_id": ticket_id,
            "analysis": analysis
        }

    except Exception as error:
        error_message = str(error)

        if "429" in error_message or "quota" in error_message.lower():
            raise HTTPException(
                status_code=429,
                detail="Quota Gemini API a fost depășită. Încearcă mai târziu."
            )

        if "503" in error_message or "UNAVAILABLE" in error_message:
            raise HTTPException(
                status_code=503,
                detail="Serviciul AI este temporar indisponibil. Încearcă din nou peste câteva minute."
            )

        raise HTTPException(
            status_code=500,
            detail=f"Eroare la analiza ticketului: {error_message}"
        )
    
@app.get("/tickets")
def list_tickets():
    return {
        "tickets": get_tickets()
    }


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    ticket = get_ticket_by_id(ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticketul nu a fost găsit."
        )

    return {
        "ticket": ticket
    }

@app.patch("/tickets/{ticket_id}/status")
def update_status(ticket_id: int, request: TicketStatusUpdateRequest):
    allowed_statuses = ["new", "in_review", "escalated", "resolved"]

    if request.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Status invalid. Folosește: new, in_review, escalated sau resolved."
        )

    ticket = update_ticket_status(ticket_id, request.status)

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticketul nu a fost găsit."
        )

    return {
        "ticket": ticket
    }