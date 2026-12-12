import json
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen


BASE_URL = "http://localhost:5000/api"


def http_request(
        method: str, 
        path: str, 
        payload: dict | None = None, 
        raw_body: str | None = None, 
        headers: dict | None = None
    ) -> tuple[int, dict | list | None]:
    url = f"{BASE_URL}{path}"
    req_headers = {"Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    data = None
    if raw_body is not None:
        data = raw_body.encode("utf-8")
    elif payload is not None:
        req_headers.setdefault("Content-Type", "application/json")
        data = json.dumps(payload).encode("utf-8")

    req = Request(url, data=data, headers=req_headers, method=method)
    try:
        with urlopen(req, timeout=5) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body) if body else None
    except HTTPError as err:
        body = err.read().decode("utf-8")
        parsed = None
        if body:
            try:
                parsed = json.loads(body)
            except json.JSONDecodeError:
                parsed = {"raw": body}
        return err.code, parsed


class TestRecrutementApi(unittest.TestCase):
    def test_01_health_check(self):
        status, data = http_request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(data, {"status": "ok"})

    def test_02_crud_and_interview_ordering(self):
        status, company = http_request(
            "POST",
            "/companies",
            {"title": "TestCorp", "description": "Entreprise de test"},
        )
        self.assertEqual(status, 201)
        company_id = company["id"]

        status, fetched_company = http_request("GET", f"/companies/{company_id}")
        self.assertEqual(status, 200)
        self.assertEqual(fetched_company["title"], "TestCorp")

        status, updated_company = http_request(
            "PATCH",
            f"/companies/{company_id}",
            {"description": "Description mise a jour"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(updated_company["description"], "Description mise a jour")

        status, offer = http_request(
            "POST",
            "/job-offers",
            {"company_id": company_id, "job_description": "Developpeur Python"},
        )
        self.assertEqual(status, 201)
        offer_id = offer["id"]

        status, updated_offer = http_request(
            "PUT",
            f"/job-offers/{offer_id}",
            {"company_id": company_id, "job_description": "Developpeur Python Senior"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(updated_offer["job_description"], "Developpeur Python Senior")

        status, iv1 = http_request(
            "POST",
            "/interviews",
            {
                "job_offer_id": offer_id,
                "interview_date": "2026-12-01 09:30",
                "contacts": "Alice Martin",
                "interview_type": "RH",
                "conclusion": "RAS",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(iv1["step_order"], 1)

        status, iv2 = http_request(
            "POST",
            "/interviews",
            {
                "job_offer_id": offer_id,
                "interview_date": "2026-12-05T14:00:00",
                "contacts": "Bob Durand, Claire Petit",
                "interview_type": "Technique",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(iv2["step_order"], 2)

        status, iv3 = http_request(
            "POST",
            "/interviews",
            {
                "job_offer_id": offer_id,
                "interview_date": "2026-12-10 11:00",
                "contacts": "Directeur Technique",
                "interview_type": "Manager",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(iv3["step_order"], 3)

        status, interviews = http_request("GET", f"/interviews?job_offer_id={offer_id}")
        self.assertEqual(status, 200)
        self.assertEqual([item["step_order"] for item in interviews], [1, 2, 3])

        status, updated_iv2 = http_request(
            "PATCH",
            f"/interviews/{iv2['id']}",
            {"conclusion": "Tres bon niveau technique"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(updated_iv2["conclusion"], "Tres bon niveau technique")

        status, _ = http_request("DELETE", f"/interviews/{iv2['id']}")
        self.assertEqual(status, 200)

        status, iv4 = http_request(
            "POST",
            "/interviews",
            {
                "job_offer_id": offer_id,
                "interview_date": "2026-12-15 16:00",
                "contacts": "DRH",
                "interview_type": "Final",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(iv4["step_order"], 4)

        for iv_id in (iv1["id"], iv3["id"], iv4["id"]):
            del_status, _ = http_request("DELETE", f"/interviews/{iv_id}")
            self.assertEqual(del_status, 200)

        del_offer_status, _ = http_request("DELETE", f"/job-offers/{offer_id}")
        self.assertEqual(del_offer_status, 200)

        del_company_status, _ = http_request("DELETE", f"/companies/{company_id}")
        self.assertEqual(del_company_status, 200)

    def test_03_delete_restrictions_conflict(self):
        _, company = http_request("POST", "/companies", {"title": "BlocageCorp"})
        company_id = company["id"]

        _, offer = http_request(
            "POST",
            "/job-offers",
            {"company_id": company_id, "job_description": "Poste test"},
        )
        offer_id = offer["id"]

        _, interview = http_request(
            "POST",
            "/interviews",
            {
                "job_offer_id": offer_id,
                "interview_date": "2026-12-02 10:00",
                "contacts": "Recruteur",
                "interview_type": "RH",
            },
        )
        interview_id = interview["id"]

        status_company_del, _ = http_request("DELETE", f"/companies/{company_id}")
        self.assertEqual(status_company_del, 409)

        status_offer_del, _ = http_request("DELETE", f"/job-offers/{offer_id}")
        self.assertEqual(status_offer_del, 409)

        http_request("DELETE", f"/interviews/{interview_id}")
        http_request("DELETE", f"/job-offers/{offer_id}")
        http_request("DELETE", f"/companies/{company_id}")

    def test_04_validation_and_not_found_errors(self):
        status_not_found, _ = http_request("GET", "/companies/999999")
        self.assertEqual(status_not_found, 404)

        status_bad_json, _ = http_request(
            "POST",
            "/companies",
            raw_body="{json_invalide",
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status_bad_json, 400)

        status_missing_title, _ = http_request("POST", "/companies", {"description": "Sans titre"})
        self.assertEqual(status_missing_title, 400)

        status_bad_offer_fk, _ = http_request(
            "POST",
            "/job-offers",
            {"company_id": 999999, "job_description": "Entreprise inexistante"},
        )
        self.assertEqual(status_bad_offer_fk, 404)

        _, company = http_request("POST", "/companies", {"title": "DateCheckCorp"})
        _, offer = http_request(
            "POST",
            "/job-offers",
            {"company_id": company["id"], "job_description": "Data Engineer"},
        )

        status_bad_date, _ = http_request(
            "POST",
            "/interviews",
            {
                "job_offer_id": offer["id"],
                "interview_date": "pas-une-date",
                "contacts": "Personne",
                "interview_type": "Technique",
            },
        )
        self.assertEqual(status_bad_date, 400)

        http_request("DELETE", f"/job-offers/{offer['id']}")
        http_request("DELETE", f"/companies/{company['id']}")


if __name__ == "__main__":
    unittest.main(verbosity=2)