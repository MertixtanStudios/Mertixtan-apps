HASHES={'Combo-MOS-1.2.png': '0c898f2d8199afd3de617eb16a4eccecd1506cc4320958543c84622b25c07e50', 'Mertixtan-Combo-MOS-1.2.apk': 'b823ddbd9c28915c2a5928098f5ed492598ea04a233827780a745ac1c4f846a3', 'Mertixtan-Combo-MOS-1.2.exe': '5d78428ece59475d12583b833f3b53ad21c86b9e5d5c0105cab931f0050f8c06'}
import os, fcntl, re, sys, shutil, tempfile, urllib.request, hashlib
from pathlib import Path
base=Path(sys.argv[1] if len(sys.argv)>1 else '/var/www/mertixtan').resolve(strict=True)
index=base/'index.html'
marker='<!-- MX-LUMERA START -->'
start='<!-- MX-COMBO START -->'
end='<!-- MX-COMBO END -->'
if not index.is_file() or index.is_symlink():
 raise SystemExit('Sitenin asıl index.html dosyası bulunamadı.')
lock=os.open(base,os.O_RDONLY|os.O_DIRECTORY)
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
old=index.read_bytes()
text=old.decode('utf-8')
if text.count(start)!=text.count(end) or text.count(start)>1 or (start in text and text.find(end)<text.find(start)) or (start not in text and text.count(marker)!=1):
 raise SystemExit('Kart bölümü beklenenden farklı. Ana sayfa değiştirilmedi.')
card=start+'''
<article id="mx-combo" class="category-card group bg-white rounded-3xl p-7 border-2 shadow-sm hover:shadow-xl hover:-translate-y-1 transition-all duration-300 relative overflow-hidden" data-category="teknoloji" style="border-color:#dce8ff;background:linear-gradient(145deg,#edf5ff,#fff 75%)">
<div style="display:flex;flex-direction:column;height:100%">
<div class="flex justify-between items-start mb-4"><img src="/combo-mos/Combo-MOS-1.2.png" width="68" height="68" alt="" style="border-radius:16px"><span class="px-3 py-1 rounded-full text-xs font-extrabold" style="background:#dfeaff;color:#19468b">v1.2</span></div>
<h3 class="font-display font-bold text-xl text-slate-900 mb-2">Mertixtan Combo MOS</h3>
<p class="text-slate-600 text-sm leading-relaxed mb-6">Yerel Linux, Freefall ve Dosya Merkezi. Android 10 ve üzeri veya Windows x64 ile WebView2. Windows sürümüne DeskDive dahildir.</p>
<div style="margin-top:auto;display:flex;gap:10px;align-items:center;flex-wrap:wrap" class="pt-4 border-t border-slate-100">
<a download="Mertixtan-Combo-MOS-1.2.apk" href="/combo-mos/Mertixtan-Combo-MOS-1.2.apk" style="padding:10px 14px;border-radius:12px;background:#19468b;color:white;font-weight:700">APK indir</a>
<a download="Mertixtan-Combo-MOS-1.2.exe" href="/combo-mos/Mertixtan-Combo-MOS-1.2.exe" style="padding:10px 14px;border-radius:12px;background:#dfeaff;color:#153976;font-weight:700">EXE indir</a>
</div></div></article>
'''+end
if start in text:
 block=text[text.index(start):text.index(end)+len(end)]
 if len(block)>16000 or 'Combo MOS' not in block:raise SystemExit('Kart içeriği tanınmadı.')
 new=text.replace(block,card)
else:new=text.replace(marker,card+'\n\n'+marker)
assets=base/'combo-mos'
if assets.is_symlink():raise SystemExit('Hedef bir bağlantı. İşlem durdu.')
url='https://raw.githubusercontent.com/MertixtanStudios/Mertixtan-apps/combo-mos-1-2/'
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as source:
  for b in iter(lambda:source.read(262144),b''):h.update(b)
 return h.hexdigest()
os.umask(0o022)
with tempfile.TemporaryDirectory(dir=base) as temp:
 stage=Path(temp)
 for name,expected in HASHES.items():
  existing=assets/name
  if existing.is_symlink():raise SystemExit('Beklenmeyen bağlantı bulundu.')
  if existing.is_file() and digest(existing)==expected:continue
  print('İndiriliyor',name,flush=True)
  with urllib.request.urlopen(url+name,timeout=150) as r,(stage/name).open('xb') as out:
   total=0
   while True:
    chunk=r.read(262144)
    if not chunk:break
    total+=len(chunk)
    if total>55000000:raise SystemExit('Dosya boyutu beklenenden büyük.')
    out.write(chunk)
   out.flush()
   os.fsync(out.fileno())
  if digest(stage/name)!=expected:raise SystemExit('Dosya doğrulanamadı. Ana sayfa değişmedi.')
 if index.is_symlink() or index.read_bytes()!=old:raise SystemExit('Ana sayfa değişmiş. Tekrar dene.')
 assets.mkdir(exist_ok=True,mode=0o755)
 for name in HASHES:
  if (stage/name).is_file():os.replace(stage/name,assets/name)
 if old!=new.encode():
  backup=Path(tempfile.mkdtemp(prefix='combo-mos-yedek-',dir=Path.home()))/'index.html'
  shutil.copy2(index,backup)
  if backup.read_bytes()!=old:raise SystemExit('Yedek doğrulanamadı.')
  print('Ana sayfa yedeği',backup)
  st=index.stat()
  with (stage/'index.html').open('xb') as html:
   html.write(new.encode())
   html.flush()
   if os.geteuid()==0:os.fchown(html.fileno(),st.st_uid,st.st_gid)
   os.fchmod(html.fileno(),st.st_mode & 0o777)
   os.fsync(html.fileno())
  if index.read_bytes()!=old:raise SystemExit('Ana sayfa değişmiş. Tekrar dene.')
  os.replace(stage/'index.html',index)
 print('Combo MOS 1.2 kartı ve iki indirme dosyası hazır.')
