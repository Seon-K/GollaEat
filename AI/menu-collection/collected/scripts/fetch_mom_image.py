import json,hashlib
from discover_sources import P,cached,permitted,NOW
u='https://momstouch.co.kr/smarteditor2/upload/1792628646.PNG'
if permitted(u)[0]:
 raw,final,mime,ch=cached(u);sha=hashlib.sha256(raw).hexdigest();p=P/'sources'/f'02_{sha[:16]}.png';p.write_bytes(raw);s={'url':final,'source_file':str(p.relative_to(P)).replace('\\','/'),'mime':mime,'sha256':sha,'retrieved_at':NOW};(P/'metadata/mom_image_source.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
 from PIL import Image
 im=Image.open(p);print(im.size,str(p));im.thumbnail((1700,2500));im.save(P/'previews/mom.png')
