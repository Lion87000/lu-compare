import os,csv,io,json,sqlite3,hashlib,hmac
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from xml.etree import ElementTree as ET
from fastapi import FastAPI,Header,HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
DB=os.getenv('DATABASE_PATH','offers.db'); KEY=os.getenv('IMPORT_API_KEY',''); FEEDS=[x.strip() for x in os.getenv('FEED_URLS','').split(',') if x.strip()]
app=FastAPI(title='lu-compare');app.mount('/static',StaticFiles(directory='static'),name='static')
def db():
 c=sqlite3.connect(DB);c.row_factory=sqlite3.Row;c.execute('CREATE TABLE IF NOT EXISTS offers(id TEXT PRIMARY KEY,store TEXT,brand TEXT,name TEXT,description TEXT,price REAL,old_price REAL,discount_percent REAL,ram INTEGER,gpu TEXT,gpu_type TEXT,in_stock INTEGER,url TEXT,updated_at TEXT,source TEXT)');return c
def normalize(r,src):
 def v(*ks,default=''):
  for k in ks:
   if r.get(k) not in (None,''):return r[k]
  return default
 price=float(str(v('price','current_price')).replace(',','.'));old=float(str(v('old_price','price_before',default=price)).replace(',','.'));disc=round((old-price)/old*100) if old>price else 0
 brand=str(v('brand','manufacturer'));name=str(v('name','title','product_name'));url=str(v('url','product_url','link'));ident=str(v('id','sku','gtin',default=hashlib.sha256((src+brand+name+url).encode()).hexdigest()[:20]));ram=int(float(str(v('ram','memory_gb',default=0)).replace(',','.')));gpu=str(v('gpu','graphics','graphics_card'));gt=str(v('gpu_type',default='dedicated' if any(x in gpu.lower() for x in ['rtx','gtx','radeon rx']) else 'integrated'));stock=str(v('in_stock','availability',default='false')).lower() in ('1','true','yes','instock','in stock','available')
 return(ident,str(v('store','merchant',default=src)),brand,name,str(v('description')),price,old,disc,ram,gpu,gt,int(stock),url,datetime.now(timezone.utc).isoformat(),src)
def ingest(rows,src):
 c=db();n=0
 for r in rows:
  try:
   x=normalize({str(k).strip().lower():v for k,v in r.items()},src)
   if x[3] and x[5]>0 and x[12].startswith(('http://','https://')):c.execute('INSERT OR REPLACE INTO offers VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',x);n+=1
  except (ValueError,TypeError):pass
 c.commit();c.close();return n
def parse(url):
 req=Request(url,headers={'User-Agent':'lu-compare-feed/1.0'})
 with urlopen(req,timeout=25) as f:raw=f.read()
 if url.lower().split('?')[0].endswith('.json'):
  d=json.loads(raw);return d if isinstance(d,list) else d.get('offers',d.get('products',[]))
 if url.lower().split('?')[0].endswith(('.xml','.rss')) or raw.lstrip().startswith(b'<'):
  root=ET.fromstring(raw);out=[]
  for node in root.iter():
   if node.tag.lower().endswith(('item','product','offer')):out.append({ch.tag.split('}')[-1].lower():ch.text or '' for ch in node})
  return out
 return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
@app.on_event('startup')
def refresh_on_start():
 for u in FEEDS:
  try:ingest(parse(u),u)
  except Exception as e:print('Feed import error:',u,str(e))
@app.get('/')
def home():return FileResponse('static/index.html')
@app.get('/api/offers')
def offers():
 c=db();rows=c.execute('SELECT * FROM offers ORDER BY price').fetchall();c.close();return{'offers':[dict(r) for r in rows]}
def auth(a):
 if not KEY or not hmac.compare_digest(a.replace('Bearer ',''),KEY):raise HTTPException(401,'Import key required')
@app.post('/api/import')
def import_feeds(authorization:str=Header(default='')):
 auth(authorization);total=0
 for u in FEEDS:
  try:total+=ingest(parse(u),u)
  except Exception as e:raise HTTPException(502,str(e))
 return{'imported':total,'feeds':len(FEEDS)}
@app.post('/api/import-json')
def import_json(payload:dict,authorization:str=Header(default='')):
 auth(authorization);return{'imported':ingest(payload.get('offers',[]),'manual-api')}
