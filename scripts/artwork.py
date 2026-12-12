import json,re,urllib.request,urllib.parse,pathlib,concurrent.futures
root=pathlib.Path(__file__).resolve().parents[1]; path=root/'cards.js'; cards=json.loads(path.read_text().split('=',1)[1].strip().rstrip(';'))
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'FitnessHubArtwork/1.0'}),timeout=25) as r:return r.read()
def norm(s):return re.sub(r'[^a-z0-9]','',s.lower()).lstrip('0')
def process(item):
 i,c=item; old=c.get('image',''); dest=root/'artwork'/f'{i//90+1:02}'/f'{i+1:03}.png'; num=c['number'].split('/')[0]; name=re.sub(r'\s*\(.*?\)','',c['name']).strip(); lang='ja' if '(JP)' in c['name'] or c['set'] in ['Night Wanderer','VSTAR Universe','Terastal Festival ex'] else 'zh-cn' if '(CN)' in c['name'] else 'en'
 if old.startswith('artwork/') and (root/old).exists():return i,'cached'
 try:
  # Match exact set and collector number; do not guess special variants.
  if lang!='en' or any(x in c['set'] for x in ['Exclusives','Miscellaneous','Calendar','Classic']):raise ValueError('special edition requires review')
  q=f'number:"{num.lstrip("0")}"'; q+=' name:"'+name+'"'; url='https://api.pokemontcg.io/v2/cards?'+urllib.parse.urlencode({'q':q,'pageSize':100}); rows=json.loads(get(url))['data']; matches=[x for x in rows if norm(x['set']['name'])==norm(c['set']) and norm(x['number'])==norm(num)]
  if len(matches)!=1:raise ValueError('no unique exact match')
  data=get(matches[0]['images']['large']);
  if not data.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('not PNG')
  dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data); c['image']=dest.relative_to(root).as_posix();return i,'downloaded'
 except Exception as e:return i,str(e)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(process,enumerate(cards)))
path.write_text('const SEED='+json.dumps(cards,ensure_ascii=False)+';\n'); (root/'ARTWORK-STATUS.txt').write_text('\n'.join(f'{cards[i]["name"]} | {cards[i]["set"]} | {cards[i]["number"]} | {status}' for i,status in results)+'\n');print(sum(s in ('downloaded','cached') for _,s in results),'of',len(cards),'local images')
