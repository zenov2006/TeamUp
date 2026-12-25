import unittest
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.database import engine
from app.main import app
from app.models import Application, Project


class ApiTest(unittest.TestCase):
    def test_project_and_applications(self):
        tag = uuid4().hex[:16]
        data = dict(title="Карта", role="Дизайнер", description="Карта кампуса", tags=[tag])
        with TestClient(app) as client:
            projects = "/api/projects"
            apps = "/api/applications"
            invalid = client.post(projects, json={**data, "title": "   "})
            self.assertEqual(invalid.status_code, 422)
            created = client.post(projects, json=data)
            self.assertEqual(created.status_code, 201, created.text)
            key = created.json()["id"]
            url = f"{projects}/{key}"
            try:
                self.assertEqual(client.get(url).json(), created.json())
                self.assertEqual(client.get(projects, params={"tag": tag}).json(), [created.json()])
                data["title"] = "Новый кампус"
                self.assertEqual(client.put(url, json=data).status_code, 200)
                with Session(engine) as db:
                    self.assertEqual(db.get(Project, key).title, data["title"])

                payload = dict(project_id=key, applicant="Anna")
                response = client.post(apps, json=payload)
                self.assertEqual(response.status_code, 201, response.text)
                self.assertEqual(response.json()["status"], "pending")
                payload["applicant"] = "anna"
                self.assertEqual(client.post(apps, json=payload).status_code, 409)
                item = f"{apps}/{response.json()['id']}"
                self.assertEqual(client.patch(item, json={"status": "bad"}).status_code, 422)
                self.assertEqual(client.patch(item, json={"status": "accepted"}).status_code, 200)
                self.assertEqual(client.get(item).json()["status"], "accepted")
                self.assertEqual(len(client.get(apps, params={"project_id": key}).json()), 1)
                self.assertEqual(client.delete(item).status_code, 204)
                self.assertEqual(client.get(item).status_code, 404)
                second = client.post(apps, json=payload).json()["id"]
            finally:
                self.assertEqual(client.delete(url).status_code, 204)
            self.assertEqual(client.get(url).status_code, 404)
            self.assertEqual(client.post(apps, json=payload).status_code, 404)
            with Session(engine) as db:
                self.assertIsNone(db.get(Application, second))


    def test_validation_and_missing_records(self):
        with TestClient(app) as client:
            for endpoint in ("/api/projects", "/api/applications"):
                with self.subTest(endpoint=endpoint):
                    missing = f"{endpoint}/-1"
                    self.assertEqual(client.get(missing).status_code, 404)
                    self.assertEqual(client.delete(missing).status_code, 404)
                    self.assertEqual(client.get(f"{endpoint}/wrong").status_code, 422)

            valid = dict(title="Карта", description="Кампус", role="Дизайнер", tags=["UX"])
            for fields in ({"tags": []}, {"tags": ["  "]}, {"role": " "}, {"unknown": 1}):
                with self.subTest(fields=fields):
                    result = client.put("/api/projects/-1", json={**valid, **fields})
                    self.assertEqual(result.status_code, 422)
                    self.assertIn(next(iter(fields)), result.json()["detail"][0]["loc"])

            self.assertEqual(client.put("/api/projects/-1", json=valid).status_code, 404)
            result = client.patch("/api/applications/-1", json={"status": "accepted"})
            self.assertEqual(result.status_code, 404)
            invalid = client.post("/api/applications", json={"project_id": 0, "applicant": " "})
            self.assertEqual(invalid.status_code, 422)
            self.assertEqual(len(invalid.json()["detail"]), 2)
