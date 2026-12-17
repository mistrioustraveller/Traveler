from flask import Flask, request, jsonify, render_template_string
import sqlite3, os, math
from contextlib import closing
app=Flask(__name__)
app.config['DB']=os.environ.get('TRAVEL_DB','trips.db')
def db():
    c=sqlite3.connect(app.config['DB'])
    c.row_factory=sqlite3.Row
    c.execute('CREATE TABLE IF NOT EXISTS trips(id INTEGER PRIMARY KEY, destination TEXT NOT NULL, days INTEGER NOT NULL, budget REAL NOT NULL)')
    return c
@app.get('/api/trips')
def trips():
    with closing(db()) as c, c: return jsonify([dict(r) for r in c.execute('SELECT * FROM trips ORDER BY id DESC')])
@app.post('/api/trips')
def add():
    d=request.get_json(silent=True) or {}
    try:
        if not isinstance(d,dict): raise ValueError()
        name=d['destination'].strip(); raw_days=d['days']; days=int(raw_days); budget=float(d['budget'])
        if isinstance(raw_days,bool) or float(raw_days)!=days or isinstance(d['budget'],bool) or not math.isfinite(budget): raise ValueError()
        if not name or len(name)>120 or not 1<=days<=365 or not 0<=budget<=1000000: raise ValueError()
    except (KeyError,ValueError,TypeError,AttributeError,OverflowError): return {'error':'Invalid trip details'},400
    with closing(db()) as c, c:
        cur=c.execute('INSERT INTO trips(destination,days,budget) VALUES(?,?,?)',(name,days,budget))
        return {'id':cur.lastrowid},201
@app.delete('/api/trips/<int:trip_id>')
def delete_trip(trip_id):
    with closing(db()) as c, c:
        cur=c.execute('DELETE FROM trips WHERE id=?',(trip_id,))
        if not cur.rowcount: return {'error':'Trip not found'},404
    return '',204
@app.get('/')
def home():
    return render_template_string("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Traveler</title><style>body{font:16px system-ui;background:#eef5f5;color:#173d42;margin:0}header{padding:24px;background:#173d42;color:white}main{max-width:800px;margin:auto;padding:24px}form,article{background:white;padding:20px;border-radius:12px;margin:12px 0}label{display:block;margin:10px 0}input,button{font:inherit;padding:10px;box-sizing:border-box;width:100%}button{background:#176b65;color:white;border:0;border-radius:8px}article{border:1px solid #d4e4e4}</style><header>TRAVELER / Trip planner</header><main><h1>Plan your next journey</h1><p>Local demonstration. Do not enter sensitive information.</p><form id="f"><label>Destination<input name="destination" required maxlength="120"></label><label>Days<input name="days" type="number" min="1" max="365" required></label><label>Budget (USD)<input name="budget" type="number" min="0" max="1000000" step=".01" required></label><button>Save trip</button></form><p id="status" role="status"></p><section id="list"></section></main><script>const f=document.querySelector('#f'),list=document.querySelector('#list'),status=document.querySelector('#status');async function load(){const r=await fetch('/api/trips');if(!r.ok)throw Error();list.replaceChildren();for(const t of await r.json()){const a=document.createElement('article');a.textContent=t.destination+' · '+t.days+' days · $'+t.budget.toFixed(2)+' · $'+(t.budget/t.days).toFixed(2)+'/day';const b=document.createElement('button');b.type='button';b.textContent='Remove trip';b.onclick=async()=>{if(!confirm('Remove this trip?'))return;try{const res=await fetch('/api/trips/'+t.id,{method:'DELETE'});if(!res.ok)throw Error();await load();status.textContent='Trip removed'}catch{status.textContent='Unable to remove trip'}};a.append(b);list.append(a)}}f.onsubmit=async e=>{e.preventDefault();try{const r=await fetch('/api/trips',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))});if(!r.ok)throw Error();f.reset();status.textContent='Trip saved';await load()}catch{status.textContent='Unable to save or refresh trip'}};load().catch(()=>status.textContent='Unable to load trips')</script></html>""")
if __name__=='__main__': app.run()
