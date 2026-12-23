import unittest
from routing import database
from clinic import evaluate, QUESTIONS

class ClinicTests(unittest.TestCase):
    def setUp(self):
        self.db=database()
        self.addCleanup(self.db.close)

    def call(self,stamp='2027-01-04 17:00',topic='Patient',site='Harbor',save=False,**extra):
        answers={k:v[0] for k,v in QUESTIONS[topic].items()}
        answers.update(extra)
        return evaluate(self.db,dict(site=site,topic=topic,stamp=stamp,answers=answers),save)

    def test_office_closing_and_weekly_rotation(self):
        self.assertEqual(self.call('2027-01-04 16:59')['target'],'Harbor office')
        self.assertEqual(self.call()['dial'],'202-555-0111')
        self.assertEqual(self.call('2027-01-11 17:00')['dial'],'202-555-0112')

    def test_closed_office_routes_urgent_calls_and_defers_nonurgent_calls(self):
        for day in ['01-01','01-09','12-24']:
            self.assertTrue(self.call('2027-'+day+' 11:00','Lab')['target'].startswith('Dr.'))
        self.assertEqual(self.call(Urgent='No')['dial'],'')

    def test_no_coverage_or_tied_primary_assignments_require_review(self):
        self.assertEqual(self.call('2027-02-06 11:00',site='Grove')['target'],'Supervisor review')
        self.db.execute("INSERT INTO shifts VALUES('Harbor','2027-01-02 00:00','2027-01-07 00:00',1,'Dr. Test','202-555-0199')")
        self.assertEqual(self.call()['dial'],'')
        self.assertEqual(self.call()['target'],'Supervisor review')

    def test_topic_validation_and_save_only_history(self):
        for topic in QUESTIONS:
            self.assertIn(topic,self.call(topic=topic)['summary'])
        with self.assertRaises(ValueError):
            self.call(topic='Billing',Urgent='Yes')
        self.assertEqual(self.call(topic='Billing',save=True)['history'],self.call()['history'])
        self.assertEqual(len(self.call()['history']),1)

    def test_missing_priority_one(self):
        self.db.execute("INSERT INTO shifts VALUES('Grove','2027-02-06 00:00','2027-02-07 00:00',2,'Dr. Test','202-555-0199')")
        result = self.call('2027-02-06 11:00', site='Grove')
        self.assertEqual(result['dial'], '202-555-0199')
        self.assertIn('Urgent · Active rank 2 · Assignments: 1', result['trace'])

    def test_conflicting_priorities(self):
        self.db.execute("INSERT INTO shifts VALUES('Grove','2027-02-06 00:00','2027-02-07 00:00',2,'Dr. Test','202-555-0199')")
        self.db.execute("INSERT INTO shifts VALUES('Grove','2027-02-06 01:00','2027-02-07 00:00',2,'Dr. Smith','202-555-0188')")
        result = self.call('2027-02-06 11:00', site='Grove')
        self.assertEqual((result['target'], result['dial']),('Supervisor review', ''))
        self.assertIn('Urgent · Active rank 2 · Assignments: 2', result['trace'])

    def test_empty_schedule(self):
        result = self.call('2027-02-06 11:00', site='Grove')
        self.assertEqual((result['target'], result['dial']), ('Supervisor review', ''))
        self.assertIn('Urgent · No active assignments', result['trace'])
        self.assertIn("missing coverage", result['trace'][-1])


class HandoffTests(unittest.TestCase):
    def test_exact_shift_change_on_closed_day(self):
        db = database()
        self.addCleanup(db.close)
        # Simulate a weekend handoff so staffed hours cannot mask the switch.
        db.execute("UPDATE shifts SET stop='2027-01-09 08:00' WHERE provider='Dr. Vale'")
        db.execute("UPDATE shifts SET start='2027-01-09 08:00' WHERE provider='Dr. Reed'")
        for clock, expected in [('07:59', 'Dr. Vale'), ('08:00', 'Dr. Reed')]:
            with self.subTest(clock=clock):
                result = evaluate(db, dict(site='Harbor', topic='Patient',
                    stamp='2027-01-09 '+clock,
                    answers={'Caller':'Patient','Reason':'Follow-up','Urgent':'Yes'}))
                self.assertEqual(result['target'], expected)
                self.assertEqual(len(result['roster']), 2)  # primary plus backup
