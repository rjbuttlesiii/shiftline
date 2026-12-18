import unittest
from routing import database, route


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.db = database()
        self.addCleanup(self.db.close)

    def simulate(self, **changes):
        args = dict(site="Harbor", topic="Network", impact="Office",
                    date="2027-01-04", time="17:00")
        return route(self.db, **(args | changes))

    def test_boundaries(self):
        for time, expected in [("07:59","Beacon team"), ("08:00","Harbor service desk"),
                               ("16:59","Harbor service desk"), ("17:00","Beacon team")]:
            with self.subTest(time=time):
                self.assertEqual(self.simulate(time=time)["target"], expected)

    def test_holiday_and_weekend(self):
        for day in ["2027-01-01", "2027-01-09"]:
            self.assertEqual(self.simulate(date=day,time="10:00")["target"], "Beacon team")

    def test_missing_coverage(self):
        r = self.simulate(site="Grove", topic="Access", date="2027-02-06")
        self.assertEqual(r["target"], "Supervisor review")

    def test_rotation(self):
        self.assertEqual(self.simulate(date="2027-02-04")["target"], "Summit team")

    def test_callback(self):
        self.assertEqual(self.simulate(impact="Individual")["target"], "Callback queue")

    def test_billing_shortcut(self):
        self.assertEqual(len(self.simulate(topic="Billing")["trace"]), 1)
        self.assertEqual(self.simulate(topic="Billing")["target"], "Billing queue")

    def test_invalid_input(self):
        for bad in [dict(time="24:00"), dict(date="2027-02-29"), dict(site="Unknown")]:
            with self.assertRaises(ValueError):
                self.simulate(**bad, save=True)
        self.assertEqual(self.simulate()["history"], [])

    def test_save_only_on_request(self):
        self.assertEqual(self.simulate()["history"], [])
        self.simulate(save=True)
        self.assertEqual(self.simulate()["history"][0]["target"], "Beacon team")
