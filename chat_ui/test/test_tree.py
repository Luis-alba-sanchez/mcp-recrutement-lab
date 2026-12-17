import unittest

from app.tree import build_company_tree, shorten, to_dot

DATA = {
    "companies": [
        {"id": 1, "title": "Zeta", "description": None},
        {"id": 2, "title": "alpha", "description": "Startup"},
    ],
    "job_offers": [
        {"id": 10, "company_id": 1, "job_description": "Data engineer"},
        {"id": 11, "company_id": 1, "job_description": "Analyste"},
    ],
    "interviews": [
        {
            "id": 100,
            "job_offer_id": 10,
            "step_order": 2,
            "interview_date": "2026-12-20T10:00:00+00:00",
            "contacts": "RH",
            "interview_type": "Technique",
            "conclusion": None,
        },
        {
            "id": 101,
            "job_offer_id": 10,
            "step_order": 1,
            "interview_date": "2026-12-10T09:30:00+00:00",
            "contacts": "Manager",
            "interview_type": "Téléphone",
            "conclusion": "Positif",
        },
    ],
}


class TestBuildCompanyTree(unittest.TestCase):
    def test_companies_sorted_by_title(self):
        tree = build_company_tree(DATA)
        self.assertEqual([c["title"] for c in tree], ["alpha", "Zeta"])

    def test_company_without_offer_has_empty_list(self):
        tree = build_company_tree(DATA)
        self.assertEqual(tree[0]["job_offers"], [])

    def test_offers_attached_to_their_company(self):
        zeta = build_company_tree(DATA)[1]
        self.assertEqual([o["id"] for o in zeta["job_offers"]], [10, 11])

    def test_interviews_sorted_by_step(self):
        offer = build_company_tree(DATA)[1]["job_offers"][0]
        self.assertEqual([i["step_order"] for i in offer["interviews"]], [1, 2])

    def test_empty_data(self):
        self.assertEqual(build_company_tree({}), [])


class TestShorten(unittest.TestCase):
    def test_short_text_unchanged(self):
        self.assertEqual(shorten("Data  engineer"), "Data engineer")

    def test_long_text_truncated(self):
        result = shorten("a" * 100, max_length=10)
        self.assertEqual(len(result), 10)
        self.assertTrue(result.endswith("…"))

    def test_none_gives_empty_string(self):
        self.assertEqual(shorten(None), "")


class TestToDot(unittest.TestCase):
    def test_contains_nodes_and_edges(self):
        dot = to_dot(build_company_tree(DATA))
        self.assertTrue(dot.startswith("digraph"))
        self.assertIn("c1 -> o10;", dot)
        self.assertIn("o10 -> i101;", dot)
        self.assertIn("i101 -> i100;", dot)

    def test_quotes_are_escaped(self):
        tree = build_company_tree({"companies": [{"id": 3, "title": 'Le "Lab"'}]})
        self.assertIn('Le \\"Lab\\"', to_dot(tree))


if __name__ == "__main__":
    unittest.main()
