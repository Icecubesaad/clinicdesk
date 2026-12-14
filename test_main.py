from datetime import datetime,timedelta,timezone
from fastapi.testclient import TestClient
import main
def payload(**kw):
 d={'patient_name':'Jordan Lee','email':'jordan@example.test','starts_at':(datetime.now(timezone.utc)+timedelta(days=2)).isoformat(),'reason':'Annual checkup'};d.update(kw);return d
def test_crud_validation_and_health(tmp_path,monkeypatch):
 monkeypatch.setattr(main,'DB_PATH',str(tmp_path/'clinic.db'))
 with TestClient(main.app) as c:
  assert c.get('/health').json()['database']=='sqlite'
  assert c.post('/api/appointments',json=payload(email='bad')).status_code==422
  r=c.post('/api/appointments',json=payload());assert r.status_code==201;i=r.json()['id']
  assert c.get('/api/appointments').json()[0]['patient_name']=='Jordan Lee'
  assert c.patch(f'/api/appointments/{i}',json=payload(patient_name='Morgan Chen')).json()['patient_name']=='Morgan Chen'
  assert c.get(f'/api/appointments/{i}').status_code==200
  assert c.delete(f'/api/appointments/{i}').status_code==204
  assert c.get(f'/api/appointments/{i}').status_code==404
