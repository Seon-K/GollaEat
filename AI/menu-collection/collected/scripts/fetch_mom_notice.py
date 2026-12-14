import json,hashlib,urllib.parse,re
from discover_sources import P,cached,permitted,doc,NOW
from extract_master import txt
u='https://momstouch.co.kr/brand/notice-view.php?idx=50'
if permitted(u)[0]:
 raw,final,mime,ch=cached(u);sha=hashlib.sha256(raw).hexdigest();p=P/'sources'/f'02_{sha[:16]}.html';p.write_bytes(raw);s={'url':final,'source_file':str(p.relative_to(P)).replace('\\','/'),'mime':mime,'sha256':sha,'retrieved_at':NOW};(P/'metadata/mom_notice_source.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8');d=doc(raw)
 print([(e.get('href'),txt(e)[:80]) for e in d.xpath('//a') if re.search('첨부|다운|pdf|xls',txt(e)+' '+e.get('href',''),re.I)])
 print('images',d.xpath('//img/@src')[-12:]);print(txt(d)[-1800:])
