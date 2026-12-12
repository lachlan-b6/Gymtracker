import time,json,re,urllib.request,urllib.parse,pathlib,concurrent.futures
root=pathlib.Path(__file__).resolve().parents[1]; path=root/'cards.js'; cards=json.loads(path.read_text().split('=',1)[1].strip().rstrip(';'))
def get(url):
 for attempt in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'FitnessHubArtwork/2.0'}),timeout=25) as r:return r.read()
  except Exception:
   if attempt==2:raise
   time.sleep(2**attempt)
def norm(s):return re.sub(r'[^a-z0-9]','',s.lower()).lstrip('0')
def process(item):
 i,c=item; old=c.get('image',''); dest=root/'artwork'/f'{i//90+1:02}'/f'{i+1:03}.png'; num=c['number'].split('/')[0]; name=re.sub(r'\s*\(.*?\)','',c['name']).strip(); lang='ja' if '(JP)' in c['name'] or c['set'] in ['Night Wanderer','VSTAR Universe','Terastal Festival ex'] else 'zh-cn' if '(CN)' in c['name'] else 'en'
 if old.startswith('artwork/') and (root/old).exists():return i,'cached'
 try:
  if old.startswith('https://images.pokemontcg.io/'):
   try:
    data=get(old)
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
     dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data);c['image']=dest.relative_to(root).as_posix();return i,'downloaded direct'
   except Exception:pass
  # Direct set identifiers avoid unreliable search endpoints.
  codes={'Ascended Heroes':'me2pt5','Destined Rivals':'sv10','EX Sandstorm':'ex2','EX Team Rocket Returns':'ex7','Forbidden Light':'sm6','Hidden Fates: Shiny Vault':'sma','Plasma Storm':'bw8','Platinum':'pl1','Primal Clash':'xy5','Sword & Shield Base Set':'swsh1','Unbroken Bonds':'sm10','Unified Minds':'sm11','Ancient Origins':'xy7','Shining Fates: Shiny Vault':'swsh45sv','Battle Styles':'swsh5','Celebrations':'cel25','Brilliant Stars':'swsh9','Brilliant Stars Trainer Gallery':'swsh9tg','Astral Radiance Trainer Gallery':'swsh10tg','Silver Tempest Trainer Gallery':'swsh12tg','Crown Zenith':'swsh12','Sword & Shield Promo':'swshp','Scarlet & Violet Promo':'svp','Sun & Moon Promo':'smp'}
  code=codes.get(c['set']); number=num.lstrip('0') if num.isdigit() else num
  if code and lang=='en':
   try:
    data=get(f'https://images.pokemontcg.io/{code}/{number}_hires.png')
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('not PNG')
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data);c['image']=dest.relative_to(root).as_posix();return i,'downloaded direct set number'
   except Exception:pass
  # Match exact set and collector number; do not guess special variants.
  if lang!='en' or any(x in c['set'] for x in ['Exclusives','Miscellaneous','Calendar','Classic']):raise ValueError('special edition requires review')
  q=f'number:"{num.lstrip("0")}"'; q+=' name:"'+name+'"'; url='https://api.pokemontcg.io/v2/cards?'+urllib.parse.urlencode({'q':q,'pageSize':100}); rows=json.loads(get(url))['data']; matches=[x for x in rows if norm(x['set']['name'])==norm(c['set']) and norm(x['number'])==norm(num)]
  if len(matches)!=1:raise ValueError('no unique exact match')
  data=get(matches[0]['images']['large']);
  if not data.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('not PNG')
  dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data); c['image']=dest.relative_to(root).as_posix();return i,'downloaded'
 except Exception as e:
  try:
   if lang!='en' and lang!='ja':raise ValueError('manual review')
   if any(x in c['set'] for x in ['Exclusives','Miscellaneous','Calendar','Classic']):raise ValueError('manual review')
   base='https://api.tcgdex.net/v2/'+lang
   sets=json.loads(get(base+'/sets')); matches=[x for x in sets if norm(x['name'])==norm(c['set'])]
   if len(matches)!=1:raise ValueError('no exact set')
   st=json.loads(get(base+'/sets/'+matches[0]['id'])); rows=[x for x in st['cards'] if norm(x['localId'])==norm(num) and norm(x['name'])==norm(name)]
   if len(rows)!=1 or not rows[0].get('image'):raise ValueError('no exact card')
   data=get(rows[0]['image']+'/high.png')
   if not data.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('not PNG')
   dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data);c['image']=dest.relative_to(root).as_posix();return i,'downloaded TCGdex'
  except Exception as fallback:return i,str(e)+'; fallback: '+str(fallback)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(process,enumerate(cards)))
path.write_text('const SEED='+json.dumps(cards,ensure_ascii=False)+';\n'); (root/'ARTWORK-STATUS.txt').write_text('\n'.join(f'{cards[i]["name"]} | {cards[i]["set"]} | {cards[i]["number"]} | {status}' for i,status in results)+'\n');print(sum(s.startswith('downloaded') or s=='cached' for _,s in results),'of',len(cards),'local images')
