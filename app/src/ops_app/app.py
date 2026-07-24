from flask import Flask, jsonify, request

from ops_app.config import Config
from ops_app.repositories.ticket_repository import TicketRepository
from ops_app.services.ticket_service import TicketService


app = Flask(__name__)
app.config.from_object(Config)

ticket_repository = TicketRepository()
ticket_service = TicketService(ticket_repository)


@app.get("/")
def index():
    return jsonify(
        service=app.config["APP_NAME"],
        message="Ops Platform API is running",
    ), 200


@app.get("/healthz")
def healthz():
    return jsonify(status="healthy"), 200


@app.get("/readyz")
def readyz():
    return jsonify(status="ready"), 200


@app.get("/api/version")
def version():
    return jsonify(
        service=app.config["APP_NAME"],
        version=app.config["APP_VERSION"],
    ), 200


@app.post("/api/tickets")
def create_ticket():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(error="request body must be a JSON object"), 400

    try:
        ticket = ticket_service.create(
            title=data.get("title"),
            description=data.get("description"),
            priority=data.get("priority"),
        )
    except ValueError as error:
        return jsonify(error=str(error)), 400

    return jsonify(ticket.to_dict()), 201


@app.get("/api/tickets")
def list_tickets():
    tickets = [
        ticket.to_dict()
        for ticket in ticket_service.list_all()
    ]

    return jsonify(
        tickets=tickets,
        count=len(tickets),
    ), 200


@app.get("/api/tickets/<int:ticket_id>")
def get_ticket(ticket_id: int):
    ticket = ticket_service.get_by_id(ticket_id)

    if ticket is None:
        return jsonify(error="ticket not found"), 404

    return jsonify(ticket.to_dict()), 200


@app.patch("/api/tickets/<int:ticket_id>/status")
def update_ticket_status(ticket_id: int):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(error="request body must be a JSON object"), 400

    try:
        ticket = ticket_service.update_status(
            ticket_id=ticket_id,
            status=data.get("status"),
        )
    except ValueError as error:
        return jsonify(error=str(error)), 400

    if ticket is None:
        return jsonify(error="ticket not found"), 404

    return jsonify(ticket.to_dict()), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
