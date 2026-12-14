import hashlib,json,shutil
from pathlib import Path
from discover_sources import P,NOW
from PIL import Image
names='f722cd5c-08ea-4f8b-91f0-1c3a8d1b07f8 a1e193f5-29d2-4f2c-8cb8-118f1ca03744 ab1837a3-1e87-469e-bcd4-457564f34a37 54911d59-5149-4902-9879-1d015f881b4e be50733a-eacc-42a9-995a-2dc6713e704d c353e408-9af7-4f52-b61c-b4aac07e71b2 ddbb713a-0447-46aa-9721-1f7b1341af3e a3adbfe1-d515-4a4b-8ee1-49065de0e3c7 e5809231-4f87-48bd-bffc-7431c2d0f73a 031bb9bf-3150-4e03-9160-ff885c34e24f 62f7fe19-811d-403d-8e58-b23d5e0bb251 5b306c38-b215-48e4-a8c8-eb982a0a8509 fd75c238-4114-44fb-be25-07603d5ae037 fc59ec23-4f0d-4c72-b6fa-c9c4b19cc92f 640dba3d-fdac-414a-86ec-72fb3e12ce9f d251227d-f881-4725-b346-d60aac46783e 34c54997-2df4-441c-81a7-3c897560cd12'.split()
out=[]
for i,n in enumerate(names,1):
 path=Path('C:/Users/human/AppData/Local/Temp')/('codex-clipboard-'+n+'.png');raw=path.read_bytes();sha=hashlib.sha256(raw).hexdigest();target=P/'sources'/f'user_attachment_{i:02}_{sha[:16]}.png';target.write_bytes(raw)
 out.append({'attachment_number':i,'url':'','source_file':target.relative_to(P).as_posix(),'sha256':sha,'mime':'image/png','retrieved_at':NOW,'origin':'user_attachment','pixel_size':Image.open(target).size})
(P/'metadata/user_attachment_sources.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('Archived',len(out),flush=True)
