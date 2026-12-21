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

    def test_boundary(self):
        self.assertEqual(self.call('2027-01-04 16:59')['target'],'Harbor office')
        self.assertEqual(self.call()['dial'],'202-555-0111')
        self.assertEqual(self.call('2027-01-11 17:00')['dial'],'202-555-0112')

    def test_closed(self):
        for day in ['01-01','01-09','12-24']:
            self.assertTrue(self.call('2027-'+day+' 11:00','Lab')['target'].startswith('Dr.'))
        self.assertEqual(self.call(Urgent='No')['dial'],'')

    def test_missing_and_conflicting(self):
        self.assertEqual(self.call('2027-02-06 11:00',site='Grove')['target'],'Supervisor review')
        self.db.execute("INSERT INTO shifts VALUES('Harbor','2027-01-02 00:00','2027-01-07 00:00',1,'Dr. Test','202-555-0199')")
        self.assertEqual(self.call()['dial'],'')
        self.assertEqual(self.call()['target'],'Supervisor review')

    def test_forms(self):
        for topic in QUESTIONS:
            self.assertIn(topic,self.call(topic=topic)['summary'])
        with self.assertRaises(ValueError):
            self.call(topic='Billing',Urgent='Yes')
        self.assertEqual(self.call(topic='Billing',save=True)['history'],self.call()['history'])
        self.assertEqual(len(self.call()['history']),1)
    def test_missing_priority_one(self):
        self.db.execute("INSERT INTO shifts VALUES('Grove','2027-02-06 00:00','2027-02-07 00:00',2,'Dr. Test','202-555-0199')")
        self.assertEqual(self.call('2027-02-06 11:00', site='Grove')['dial'], '202-555-0199')

    def test_conflicting_priorities(self):
        self.db.execute("INSERT INTO shifts VALUES('Grove','2027-02-06 00:00','2027-02-07 00:00',2,'Dr. Test','202-555-0199')")
        self.db.execute("INSERT INTO shifts VALUES('Grove','2027-02-06 01:00','2027-02-07 00:00',2,'Dr. Smith','202-555-0188')")
        result = self.call('2027-02-06 11:00', site='Grove')
        self.assertEqual((result['target'], result['dial']),('Supervisor review', ''))
    def test_empty_schedule(self):
        result = self.call('2027-02-06 11:00', site='Grove')
        self.assertEqual((result['target'], result['dial']), ('Supervisor review', ''))
        self.assertIn("missing coverage", result['trace'][-1])

