import json
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent.parent;s=json.loads((P/'metadata/mom_image_source.json').read_text(encoding='utf-8'));jobs=json.loads((P/'intermediate/ocr_jobs.json').read_text(encoding='utf-8'));im=Image.open(P/s['source_file']).convert('RGB');scale=3;tile=560
for j,y in enumerate(range(0,im.height,tile)):
 crop=im.crop((0,max(0,y-20),im.width,min(im.height,y+tile+20)));crop=crop.resize((crop.width*scale,crop.height*scale));p=P/'previews'/f'mom_ocr_{j}.png';crop.save(p);jobs.append({'source':dict(s,brand='맘스터치'),'input':str(p),'output':str(p.with_suffix('.json')),'scale':scale,'y_offset':max(0,y-20)})
(P/'intermediate/ocr_jobs.json').write_text(json.dumps(jobs,ensure_ascii=False,indent=2),encoding='utf-8')
