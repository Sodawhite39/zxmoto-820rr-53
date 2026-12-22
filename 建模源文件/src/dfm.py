from pathlib import Path
import subprocess,json,hashlib,concurrent.futures,sys
def check(path):
    dst=Path('checks')/(path.stem+'.json')
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    if dst.exists() and json.loads(dst.read_text()).get('sha256')==digest:return
    r=subprocess.run(['cad','stl','dfm',str(path),'--process','printing','--technology','fdm','--material','pla','--nozzle','0.4','--layer-height','0.08','--build-volume','256x256x260','--json'],capture_output=True,text=True)
    if not r.stdout.strip().startswith('{'):
        print(path,r.stderr[:400]);return
    data=json.loads(r.stdout)
    data['sha256']=digest
    dst.write_text(json.dumps(data,ensure_ascii=False))
    if r.returncode or data['findings']:
        print(path.stem,r.returncode,[(w['severity'],w['code']) for w in data['findings']][:6],flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(check,sorted(Path('kit/parts').glob('*.stl'))))
