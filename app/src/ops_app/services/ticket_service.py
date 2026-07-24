from ops_app.models.ticket import Ticket
from ops_app.repositories.ticket_repository import TicketRepository


class TicketService:
    ALLOWED_PRIORITIES = {"low", "medium", "high"}
    ALLOWED_STATUSES = {"open", "in_progress", "resolved", "closed"}

    def __init__(self, repository: TicketRepository) -> None:
        self._repository = repository

    def create(
        self,
        title: str,
        description: str,
        priority: str,
    ) -> Ticket:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title is required")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("description is required")

        if not isinstance(priority, str):
            raise ValueError("priority must be low, medium, or high")

        normalized_priority = priority.strip().lower()

        if normalized_priority not in self.ALLOWED_PRIORITIES:
            raise ValueError("priority must be low, medium, or high")

        return self._repository.create(
            title=title.strip(),
            description=description.strip(),
            priority=normalized_priority,
        )

    def list_all(self) -> list[Ticket]:
        return self._repository.list_all()

    def get_by_id(self, ticket_id: int) -> Ticket | None:
        return self._repository.get_by_id(ticket_id)

    def update_status(
        self,
        ticket_id: int,
        status: str,
    ) -> Ticket | None:
        if not isinstance(status, str):
            raise ValueError(
                "status must be open, in_progress, resolved, or closed"
            )

        normalized_status = status.strip().lower()

        if normalized_status not in self.ALLOWED_STATUSES:
            raise ValueError(
                "status must be open, in_progress, resolved, or closed"
            )

        return self._repository.update_status(
            ticket_id=ticket_id,
            status=normalized_status,
        )
