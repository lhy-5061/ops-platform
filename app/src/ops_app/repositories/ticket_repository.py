from ops_app.models.ticket import Ticket, utc_now


class TicketRepository:
    def __init__(self) -> None:
        self._tickets: dict[int, Ticket] = {}
        self._next_id = 1

    def create(
        self,
        title: str,
        description: str,
        priority: str,
    ) -> Ticket:
        ticket = Ticket(
            id=self._next_id,
            title=title,
            description=description,
            priority=priority,
        )

        self._tickets[ticket.id] = ticket
        self._next_id += 1

        return ticket

    def list_all(self) -> list[Ticket]:
        return list(self._tickets.values())

    def get_by_id(self, ticket_id: int) -> Ticket | None:
        return self._tickets.get(ticket_id)

    def update_status(
        self,
        ticket_id: int,
        status: str,
    ) -> Ticket | None:
        ticket = self._tickets.get(ticket_id)

        if ticket is None:
            return None

        ticket.status = status
        ticket.updated_at = utc_now()

        return ticket
