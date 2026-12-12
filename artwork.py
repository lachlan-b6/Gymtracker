import json,pathlib,urllib.request,time,concurrent.futures
root=pathlib.Path(__file__).resolve().parents[1]
p=root/'cards.js'
cards=json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
SOURCES = [["Cynthia's Roserade", 'Destined Rivals', '184/182', 'https://images.pokemontcg.io/sv10/184_hires.png'], ["Team Rocket's Giovanni", 'Destined Rivals', '238/182', 'https://images.pokemontcg.io/sv10/238_hires.png'], ["Team Rocket's Moltres ex", 'Destined Rivals', '229/182', 'https://images.pokemontcg.io/sv10/229_hires.png'], ['Arcanine', 'EX Sandstorm', '15', 'https://images.pokemontcg.io/ex2/15_hires.png'], ['Houndour (59)', 'EX Team Rocket Returns', '59', 'https://images.pokemontcg.io/ex7/59_hires.png'], ['Lucario GX (Full Art)', 'Forbidden Light', '122', 'https://images.pokemontcg.io/sm6/122_hires.png'], ['Mega Gardevoir ex', 'Mega Evolution Promos', '032', 'https://den-cards.pokellector.com/423/Mega-Gardevoir-ex.MEP.32.59745.png'], ['Lapras', 'Platinum', '79', 'https://images.pokemontcg.io/pl1/79_hires.png'], ['Charmander', 'Scarlet & Violet Promo', '044', 'https://images.pokemontcg.io/svp/44_hires.png'], ['Eevee', 'Scarlet & Violet Promo', '173', 'https://images.scrydex.com/pokemon/svp-173/medium'], ['Victini', 'Scarlet & Violet Promo', '208', 'https://archives.bulbagarden.net/media/upload/thumb/8/85/VictiniSVPPromo208.jpg/200px-VictiniSVPPromo208.jpg'], ['Lucario & Melmetal GX', 'Sun & Moon Promo', 'SM192', 'https://images.pokemontcg.io/smp/SM192_hires.png'], ['Lucario (Prerelease)', 'Sun & Moon Promo', 'SM95', 'https://images.pokemontcg.io/smp/SM95_hires.png'], ['Lapras V', 'Sword & Shield Base Set', '049/202', 'https://images.pokemontcg.io/swsh1/49_hires.png'], ['Lucario & Melmetal GX (Full Art)', 'Unbroken Bonds', '203', 'https://images.pokemontcg.io/sm10/203_hires.png'], ['Ditto VMAX', 'Shining Fates: Shiny Vault', 'SV119/SV122', 'https://images.pokemontcg.io/swsh45sv/SV119_hires.png'], ['Rapid Strike Urshifu V (Alternate Full Art)', 'Battle Styles', '153/163', 'https://images.pokemontcg.io/swsh5/153_hires.png'], ['Flying Pikachu V', 'Celebrations', '006/025', 'https://images.pokemontcg.io/cel25/6_hires.png'], ['Lumineon V (Alternate Full Art)', 'Brilliant Stars', '156/172', 'https://images.pokemontcg.io/swsh9/156_hires.png'], ['Flareon', 'Brilliant Stars Trainer Gallery', 'TG01/TG30', 'https://images.pokemontcg.io/swsh9tg/TG01_hires.png'], ['Galarian Zapdos V', 'Astral Radiance Trainer Gallery', 'TG19/TG30', 'https://images.pokemontcg.io/swsh10tg/TG19_hires.png'], ['Smeargle', 'Silver Tempest Trainer Gallery', 'TG10/TG30', 'https://images.pokemontcg.io/swsh12tg/TG10_hires.png'], ['Pikachu V', 'Sword & Shield Promo', 'SWSH143', 'https://images.pokemontcg.io/swshp/SWSH143_hires.png'], ['Lucario VSTAR', 'Sword & Shield Promo', 'SWSH291', 'https://images.pokemontcg.io/swshp/SWSH291_hires.png'], ['Pikachu V', 'Sword & Shield Promo', 'SWSH198', 'https://images.pokemontcg.io/swshp/SWSH198_hires.png'], ['Moltres', 'Sword & Shield Promo', 'SWSH185', 'https://images.pokemontcg.io/swshp/SWSH185_hires.png'], ['Giratina V (CN)', 'Dark Shadow of the Blue Sea (Banish)', '150/131', 'https://storage.googleapis.com/images.pricecharting.com/f6o3zm5ap7j5kxj3/240.jpg'], ['Roaring Moon ex (JP)', 'Terastal Festival ex', '218/187', 'https://www.serebii.net/card/terastalfestivalex/218.jpg'], ['Regigigas VSTAR (JP)', 'VSTAR Universe', '233/172', 'https://www.serebii.net/card/vstaruniverse/233.jpg'], ['Lapras', 'Trading Card Game Classic', '008/034', 'https://pkmncards.com/wp-content/uploads/clb_en_008-lapras.png']]
urls={tuple(x[:3]):x[3] for x in SOURCES}
urls[('Froakie','Chaos Rising','088/086')]='https://images.scrydex.com/pokemon/me4-88/large'
urls[('Metagross','Ancient Origins','50/98')]='https://images.pokemontcg.io/xy7/50_hires.png'
manual={8:('Lucario','64/99'),12:('Riolu','61'),15:('Giratina V (CN)','150/131'),16:('Lucario (SMShadows)','71'),17:('Lucario (SM Ultra Prism)','067/156'),37:('Lapras (Holiday Calendar)','048/202'),38:('Lucario (Cosmos Holo)','080/113'),39:('Riolu (SDCC 2009)','091/127'),40:('Houndoom (JP)','066/064'),57:('Lapras','008/034'),88:('Moltres','SWSH185')}
manual={v:f'artwork/manual/{k:03}.png' for k,v in manual.items()}
def process(item):
 i,c=item; key=(c['name'],c['set'],c['number']); old=c.get('image','')
 local=manual.get((c['name'],c['number']))
 if local and (root/local).is_file():
  c['image']=local;return 'cached'
 if key==('Moltres','Sword & Shield Promo','SWSH185') and (root/'artwork/manual/moltres-swsh185.png').is_file():
  c['image']='artwork/manual/moltres-swsh185.png';return 'cached'
 if old.startswith('artwork/') and (root/old).is_file():return 'cached'
 url=urls.get(key)
 if not url:return 'manual review required'
 for attempt in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as response:data=response.read(12000000)
   if data.startswith(b'\x89PNG\r\n\x1a\n'):ext='png'
   elif data.startswith(b'\xff\xd8\xff'):ext='jpg'
   elif data[:4]==b'RIFF' and data[8:12]==b'WEBP':ext='webp'
   else:raise ValueError('not a supported image')
   dest=root/'artwork'/f'{i//90+1:02}'/f'{i+1:03}.{ext}';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data);c['image']=dest.relative_to(root).as_posix();return 'downloaded'
  except Exception as e:
   error=str(e);time.sleep(2**attempt)
 return error
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(process,enumerate(cards)))
p.write_text('const SEED='+json.dumps(cards,ensure_ascii=False)+';\n')
(root/'ARTWORK-STATUS.txt').write_text('\n'.join(' | '.join([c['name'],c['set'],c['number'],status]) for c,status in zip(cards,results))+'\n')
print(sum(s in ('cached','downloaded') for s in results),'of',len(cards),'local images')
