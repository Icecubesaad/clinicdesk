import os, sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
DB_PATH=os.getenv('SQLITE_PATH','./data/clinicdesk.db')
app=FastAPI(title='ClinicDesk')
def connect():
 p=Path(DB_PATH);p.parent.mkdir(parents=True,exist_ok=True);d=sqlite3.connect(p);d.row_factory=sqlite3.Row;return d
def initialize():
 with closing(connect()) as d:d.execute('CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY AUTOINCREMENT,patient_name TEXT NOT NULL,email TEXT NOT NULL,starts_at TEXT NOT NULL,reason TEXT NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP)');d.commit()
class Appointment(BaseModel):
 patient_name:str=Field(min_length=1,max_length=100);email:str=Field(min_length=3,max_length=254);starts_at:datetime;reason:str=Field(min_length=2,max_length=500)
 @field_validator('patient_name','email','reason')
 @classmethod
 def clean(cls,v):
  v=v.strip()
  if not v:raise ValueError('must not be blank')
  return v
 @field_validator('email')
 @classmethod
 def valid_email(cls,v):
  if '@' not in v or v.startswith('@') or v.endswith('@'):raise ValueError('invalid email')
  return v
 @field_validator('starts_at')
 @classmethod
 def future(cls,v):
  v=v.replace(tzinfo=timezone.utc) if v.tzinfo is None else v
  if v<=datetime.now(timezone.utc):raise ValueError('must be in the future')
  return v.astimezone(timezone.utc)
@app.on_event('startup')
def startup():initialize()
@app.get('/health')
def health():
 with closing(connect()) as d:d.execute('SELECT 1')
 return {'status':'ok','database':'sqlite'}
@app.get('/api/appointments')
def listing():
 with closing(connect()) as d:r=d.execute('SELECT * FROM appointments ORDER BY starts_at,id').fetchall()
 return [dict(x) for x in r]
@app.post('/api/appointments',status_code=201)
def create(x:Appointment):
 with closing(connect()) as d:
  c=d.execute('INSERT INTO appointments(patient_name,email,starts_at,reason) VALUES(?,?,?,?)',(x.patient_name,x.email,x.starts_at.isoformat(),x.reason));d.commit();r=d.execute('SELECT * FROM appointments WHERE id=?',(c.lastrowid,)).fetchone()
 return dict(r)
@app.get('/api/appointments/{i}')
def get(i:int):
 with closing(connect()) as d:r=d.execute('SELECT * FROM appointments WHERE id=?',(i,)).fetchone()
 if not r:raise HTTPException(404,'Appointment not found')
 return dict(r)
@app.patch('/api/appointments/{i}')
def update(i:int,x:Appointment):
 with closing(connect()) as d:
  c=d.execute('UPDATE appointments SET patient_name=?,email=?,starts_at=?,reason=? WHERE id=?',(x.patient_name,x.email,x.starts_at.isoformat(),x.reason,i));d.commit();r=d.execute('SELECT * FROM appointments WHERE id=?',(i,)).fetchone()
 if not c.rowcount:raise HTTPException(404,'Appointment not found')
 return dict(r)
@app.delete('/api/appointments/{i}',status_code=204)
def delete(i:int):
 with closing(connect()) as d:c=d.execute('DELETE FROM appointments WHERE id=?',(i,));d.commit()
 if not c.rowcount:raise HTTPException(404,'Appointment not found')
