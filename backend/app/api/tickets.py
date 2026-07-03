from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException

from app.core.state import APP_STATE
from app.db.repository import persist_ticket
from app.schemas import TicketResponse, TicketsResponse, TicketUpdateRequest

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


@router.get("", response_model=TicketsResponse)
def list_tickets(
    status: str | None = None,
    urgency: str | None = None,
    intent: str | None = None,
) -> TicketsResponse:
    tickets = list(APP_STATE.tickets.values())
    if status:
        tickets = [ticket for ticket in tickets if ticket.status == status]
    if urgency:
        tickets = [ticket for ticket in tickets if ticket.urgency == urgency]
    if intent:
        tickets = [ticket for ticket in tickets if ticket.intent == intent]
    return TicketsResponse(tickets=tickets)


@router.patch("/{ticket_id}", response_model=TicketResponse)
def update_ticket(ticket_id: str, request: TicketUpdateRequest) -> TicketResponse:
    ticket = APP_STATE.tickets.get(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="ticket not found")
    updated = ticket.model_copy(
        update={
            "status": request.status,
            "updated_at": datetime.now(UTC),
        }
    )
    APP_STATE.tickets[ticket_id] = updated
    persist_ticket(
        updated,
        payload={"resolution_note": request.resolution_note, "assignee": request.assignee},
    )
    return TicketResponse(ticket=updated)
