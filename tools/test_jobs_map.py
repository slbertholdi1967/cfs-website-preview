#!/usr/bin/env python3
"""Tests of tools/jobs_map.py. Run: python3 -m unittest discover -s tools -p "test_*.py" """
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobs_map  # noqa: E402


def job(name, city, state="VA", zip_="22407", site=None):
    return {"name": name, "city": city, "state": state, "zip": zip_, "site": site}


class TestJobsAreDropped(unittest.TestCase):
    def test_is_test(self):
        for name, city in [("Anything", "Test City"), ("TEST - do not use", "Raleigh"), ("Teste Sergio", "Stafford"),
                           ("Demo Job", "Stafford"), ("zzz old", "Stafford"), ("Lobby", "TEST")]:
            self.assertTrue(jobs_map.is_test(name, city), (name, city))
        for name, city in [("Wardman Park ACM", "Washington"), ("Materials Testing Lab", "Richmond"),
                           ("Contest Hall", "Protest Hill"), ("Democracy Center", "Demopolis")]:
            self.assertFalse(jobs_map.is_test(name, city), (name, city))

    def test_places_leave_test_jobs_out(self):
        raw = [job("Real Tower ACM", "Raleigh", "NC", "27601"), job("Anything", "Test City", "NC", "27601"),
               job("Test Job", "Durham", "NC", "27703")]
        self.assertEqual([p["loc"] for p in jobs_map.places(raw, [])], ["Raleigh, NC"])

    def test_same_address_is_one_place(self):
        raw = [job("Wardman Park ACM", "Washington", "DC", site="a1"), job("Wardman Park Bending", "Washington", "DC", site="a1")]
        self.assertEqual([p["name"] for p in jobs_map.places(raw, [])], ["Wardman Park"])


if __name__ == "__main__":
    unittest.main()
