HASHES={'Mertixtan-Combo-MOS.apk': '294f2f1d6c89f8c62f05b202e3c793681137ecb5438b2b32a67b66e1136a4027', 'Mertixtan-Combo-MOS.exe': 'db583c35233b45696bcd03df2211a21fe9363e29e4ef721663b3075ca161067b'}
import hashlib, os, re, shutil, sys, tempfile, urllib.request
from pathlib import Path
base=Path(sys.argv[1] if len(sys.argv)>1 else '/var/www/mertixtan').resolve()
index=base/'index.html'
old=index.read_text()
marker='<!-- MX-LUMERA START -->'
start='<!-- MX-COMBO START -->'
end='<!-- MX-COMBO END -->'
if not index.is_file() or old.count(marker)!=1 or old.count(start)!=old.count(end) or old.count(start)>1:
 raise SystemExit('Ana sayfa biçimi beklenenden farklı. Değişiklik yapılmadı.')
card=start+'''
<article data-category="teknoloji" class="category-card bg-white rounded-3xl p-7 border-2 border-primary-100">
<h3 class="font-display font-bold text-xl text-slate-900 mb-2">Mertixtan Combo MOS</h3>
<p class="text-slate-500 mb-6">Yerel Linux, Freefall 0.3.0 ve Dosya Merkezi.</p>
<div class="flex gap-5 text-primary-600 font-bold"><a download href="/combo-mos/Mertixtan-Combo-MOS.apk">APK indir</a><a download href="/combo-mos/Mertixtan-Combo-MOS.exe">EXE indir</a></div>
</article>
'''+end
new=re.sub(re.escape(start)+'.*?'+re.escape(end),lambda _:card,old,flags=re.S) if start in old else old.replace(marker,card+'\n\n'+marker)
assets=base/'combo-mos'
if assets.is_symlink():raise SystemExit('Hedef klasör bağlantı içeriyor.')
assets.mkdir(exist_ok=True,mode=0o755)
url='https://raw.githubusercontent.com/MertixtanStudios/Mertixtan-apps/combo-mos-1-0/'
with tempfile.TemporaryDirectory(dir=base) as td:
 stage=Path(td)
 for name,digest in HASHES.items():
  with urllib.request.urlopen(url+name,timeout=120) as response,(stage/name).open('wb') as file:
   shutil.copyfileobj(response,file)
  if hashlib.sha256((stage/name).read_bytes()).hexdigest()!=digest:
   raise SystemExit('İndirme doğrulanamadı.')
 backup=Path(tempfile.mkdtemp(prefix='combo-mos-yedek-'))/'index.html'
 shutil.copy2(index,backup)
 (stage/'index.html').write_text(new)
 st=index.stat()
 os.chmod(stage/'index.html',st.st_mode & 0o777)
 if os.geteuid()==0: os.chown(stage/'index.html',st.st_uid,st.st_gid)
 for name in HASHES:
  os.chmod(stage/name,0o644)
  os.replace(stage/name,assets/name)
 os.replace(stage/'index.html',index)
 print('Kart eklendi. Yedek',backup)
