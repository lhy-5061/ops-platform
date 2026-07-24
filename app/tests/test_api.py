import unittest

from ops_app.app import app, ticket_repository


class ApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        ticket_repository._tickets.clear()
        ticket_repository._next_id = 1

        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_home(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_create_ticket(self) -> None:
        response = self.client.post(
            "/api/tickets",
            json={
                "title": "Disk usage is high",
                "description": "Disk usage exceeded 80%.",
                "priority": " HIGH ",
            },
        )

        data = response.get_json()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(data["title"], "Disk usage is high")
        self.assertEqual(data["description"], "Disk usage exceeded 80%.")
        self.assertEqual(data["priority"], "high")
        self.assertEqual(data["status"], "open")
        self.assertIn("id", data)
        self.assertIn("created_at", data)
        self.assertIn("updated_at", data)


    def test_list_tickets(self) -> None:
        first_response = self.client.post(
            "/api/tickets",
            json={
                "title": "Disk space is low",
                "description": "Available disk space is below 10%.",
                "priority": "high",
            },
        )
        second_response = self.client.post(
            "/api/tickets",
            json={
                "title": "Redis is unavailable",
                "description": "The application cannot connect to Redis.",
                "priority": "medium",
            },
        )

        self.assertEqual(first_response.status_code, 201)
        self.assertEqual(second_response.status_code, 201)

        response = self.client.get("/api/tickets")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["count"], 2)
        self.assertEqual(len(data["tickets"]), 2)
        self.assertEqual(data["tickets"][0]["id"], 1)
        self.assertEqual(data["tickets"][0]["title"], "Disk space is low")
        self.assertEqual(data["tickets"][1]["id"], 2)
        self.assertEqual(data["tickets"][1]["title"], "Redis is unavailable")


    def test_create_ticket_requires_json(self) -> None:
        response = self.client.post(
            "/api/tickets",
            data="not-json",
            content_type="text/plain",
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", data)

    def test_create_ticket_rejects_missing_title(self) -> None:
        response = self.client.post(
            "/api/tickets",
            json={
                "description": "The ticket has no title.",
                "priority": "high",
            },
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", data)

    def test_create_ticket_rejects_invalid_priority(self) -> None:
        response = self.client.post(
            "/api/tickets",
            json={
                "title": "Invalid priority test",
                "description": "Priority is outside the allowed values.",
                "priority": "urgent",
            },
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", data)


    def test_get_ticket(self) -> None:
        create_response = self.client.post(
            "/api/tickets",
            json={
                "title": "Database connection failed",
                "description": "The API cannot connect to MySQL.",
                "priority": "high",
            },
        )
        self.assertEqual(create_response.status_code, 201)

        response = self.client.get("/api/tickets/1")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["id"], 1)
        self.assertEqual(data["title"], "Database connection failed")
        self.assertEqual(data["status"], "open")

    def test_get_ticket_not_found(self) -> None:
        response = self.client.get("/api/tickets/999")
        data = response.get_json()

        self.assertEqual(response.status_code, 404)
        self.assertEqual(data["error"], "ticket not found")

    def test_update_ticket_status(self) -> None:
        create_response = self.client.post(
            "/api/tickets",
            json={
                "title": "Redis connection timeout",
                "description": "Redis did not respond within the timeout.",
                "priority": "medium",
            },
        )
        self.assertEqual(create_response.status_code, 201)

        response = self.client.patch(
            "/api/tickets/1/status",
            json={"status": "resolved"},
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["id"], 1)
        self.assertEqual(data["status"], "resolved")

    def test_update_ticket_status_not_found(self) -> None:
        response = self.client.patch(
            "/api/tickets/999/status",
            json={"status": "resolved"},
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 404)
        self.assertEqual(data["error"], "ticket not found")

    def test_update_ticket_status_requires_json(self) -> None:
        response = self.client.patch(
            "/api/tickets/1/status",
            data="not-json",
            content_type="text/plain",
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            data["error"],
            "request body must be a JSON object",
        )

    def test_update_ticket_status_rejects_invalid_status(self) -> None:
        response = self.client.patch(
            "/api/tickets/1/status",
            json={"status": "unknown"},
        )

        self.assertEqual(response.status_code, 400)


    def test_healthz(self) -> None:
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)

    def test_readyz(self) -> None:
        response = self.client.get("/readyz")
        self.assertEqual(response.status_code, 200)

    def test_version(self) -> None:
        response = self.client.get("/api/version")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["version"], "0.2.0")


if __name__ == "__main__":
    unittest.main()
