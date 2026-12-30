from pathlib import Path as P
import sys,json,hashlib,zipfile
def build(base,inputs,out):
 manifest=json.loads((base/'INPUTS.json').read_text(encoding='utf8'))
 files={}
 for path,digest in manifest.items():
  p=P(path)
  if p.is_absolute() or p.drive or '..' in p.parts or p.parts[0] not in ('sibiac_x64','sibiac_ocr_x64'):raise ValueError(path)
  f=base/'source'/p
  data=(f if f.is_file() else inputs/p).read_bytes()
  if hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Hash mismatch '+path)
  files[path]=data
 out.mkdir(parents=True,exist_ok=False)
 for pkg in ('sibiac_x64','sibiac_ocr_x64'):
  with zipfile.ZipFile(out/(pkg+'.nvda-addon'),'x',8) as z:
   for n,d in files.items():
    if n.startswith(pkg+'/'):z.writestr(n.split('/',1)[1],d)
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('python rebuild.py PRIVATE_INPUTS NEW_OUTPUT_FOLDER')
 build(P(__file__).resolve().parent,P(sys.argv[1]),P(sys.argv[2]))
