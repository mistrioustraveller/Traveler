import unittest,tempfile,os
from app import app
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        app.config['DB']=os.path.join(self.tmp.name,'test.db')
        self.client=app.test_client()
    def tearDown(self): self.tmp.cleanup()
    def test_trip(self):
        self.assertEqual(self.client.post('/api/trips',json={'destination':'Paris','days':5,'budget':1000}).status_code,201)
        self.assertEqual(self.client.get('/api/trips').json[0]['destination'],'Paris')
    def test_invalid(self):
        self.assertEqual(self.client.post('/api/trips',json={'destination':'','days':0,'budget':-1}).status_code,400)
    def test_home(self): self.assertEqual(self.client.get('/').status_code,200)

    def test_fractional_days(self):
        self.assertEqual(self.client.post('/api/trips',json={'destination':'Paris','days':2.5,'budget':100}).status_code,400)
    def test_boolean_days(self):
        self.assertEqual(self.client.post('/api/trips',json={'destination':'Paris','days':True,'budget':100}).status_code,400)
    def test_non_object(self):
        self.assertEqual(self.client.post('/api/trips',json=[1]).status_code,400)

    def test_delete(self):
        trip=self.client.post('/api/trips',json={'destination':'Rome','days':3,'budget':300}).json
        self.assertEqual(self.client.delete('/api/trips/'+str(trip['id'])).status_code,204)
        self.assertEqual(self.client.get('/api/trips').json,[])
        self.assertEqual(self.client.delete('/api/trips/'+str(trip['id'])).status_code,404)
