#!/usr/bin/env python3
"""Mertixtan Studios • MiMo Klasik akış web güncellemesi
Yalnızca yerel siteyi yamar. Harici kod, paket, model veya kullanıcı verisi indirmez.
Üretim: python3 -I -S -X utf8 kur.py    Deneme: ayrıca --test /kopya
Geri dönüş için yedekteki kur.py dosyasını --geri ile çalıştır.
"""
import fcntl, hashlib, json, os, signal, stat, subprocess, sys, tempfile, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
WEB=Path('/var/www/mertixtan')
VERSION='akis31'
FLOW=r'''// Yalnızca görünen yazı kademeli açılır. Tam yanıt, ses köprüsü ve geçmiş beklemez.
const mxFlow = new WeakMap();
const mxReduce = matchMedia('(prefers-reduced-motion: reduce)');
const mxSegment = typeof Intl.Segmenter==='function' ? new Intl.Segmenter('tr',{granularity:'grapheme'}) : null;
function mxReveal(m,old,next,follow){
  const g=next.querySelector(':scope > .govde');
  if(!g || !['isleniyor','bitti'].includes(m.durum) || document.hidden || mxReduce.matches || !$('sesMod')?.hidden) return;
  const before=old.querySelector(':scope > .govde')?.textContent||'';
  const all=g.textContent;
  if(!all.startsWith(before)||all.length-before.length<=8)return;
  const t=performance.now(), prev=mxFlow.get(m);
  const gap=prev?Math.min(700,Math.max(200,t-prev)):380;
  mxFlow.set(m,t);
  const end=m.durum==='bitti',tail=all.slice(before.length);
  const ms=Math.min(end?190:gap,tail.length*18);
  const cuts=[0];
  for(const s of (mxSegment?mxSegment.segment(tail):tail))cuts.push(cuts[cuts.length-1]+(mxSegment?s.segment:s).length);
  const tree=document.createTreeWalker(g,NodeFilter.SHOW_TEXT),parts=[];
  let n,pos=0;
  while((n=tree.nextNode())){
    const val=n.data;
    if(pos+val.length>before.length)parts.push({n,val,pos});
    pos+=val.length;
  }
  let index=0,last=-1;
  const first=before.length?1:Math.min(7,cuts.length-1);
  function paint(now){
    if(!next.isConnected)return;
    let f=mxReduce.matches||document.hidden?1:Math.min(1,Math.max(0,(now-t)/ms));
    const k=first+Math.floor((cuts.length-1-first)*f);
    if(k!==last){
      const at=before.length+cuts[k],stick=last<0?follow:yakinAltta(48);
      for(let j=index;j<parts.length;j++){
        const p=parts[j];
        if(last>=0&&p.pos>at)break;
        p.n.data=p.val.slice(0,Math.max(0,at-p.pos));
        if(at>=p.pos+p.val.length)index=j+1;
      }
      last=k;
      if(stick)$('akis').scrollTop=$('akis').scrollHeight;
    }
    if(f<1)requestAnimationFrame(paint);
  }
  paint(t);
  return true;
}
'''
CHECK={'mimo/index.html': None, 'mimo/mx-mimo-app.js': 'a1c443f2d6ed6e87671c5143e4000f13683b77328739bad27abea230187092da', 'mimo/mx-ui.js': '898fd9476770efe46a40f4114f275601c6a19ba862c3906f3797c88eb7111464', 'mimo/sw.js': '59169fbdf3bf8f935b597201e516dc803f19a036f00b8812e6e6e63a8ebe5fea'}
EXPECTED={'mimo/sw.js': '47c4da345ecc8dc52e54d03784f8cb99cf59f90f4de2a4ea53fb4974cd29e9fe', 'mimo/mx-mimo-app.js': 'e5a9518fe642c21056f63a2bfd446a2abe19b90f89d12d29612c07e7e41d7d38', 'mimo/mx-ui.js': '40e1d13e27a50d93ee6165192f0f9d5b83f45984efb7bc3e4e6f62f66568017a'}
def swap(s,a,b):
    require(s.count(a)==1,'Farklı MiMo sürümü, kurulum durdu.')
    return s.replace(a,b,1)
def make(old):
    def src(name):return old['mimo/'+name]
    app=src('mx-mimo-app.js')
    for a,b in [
        ("m.mxModel?'MiMo · '+m.mxModel:'MiMo'","'MiMo'"),
        ("if(s.model) ekle('Ana model · '+kacir(s.model));","if(s.model) ekle('Ana model · MiMo');"),
        ("function mesajGuncelle(sohbet, m) {",FLOW+"\nfunction mesajGuncelle(sohbet, m) {"),
        ("eski.replaceWith(yeni);\n  if (altta) asagiKaydir();","eski.replaceWith(yeni);\n  if (!mxReveal(m,eski,yeni,altta) && altta) asagiKaydir(true);"),
        ("setTimeout(yokla, 280)","setTimeout(yokla, 200)"),
        ("let enKisa = 5000;","let enKisa = 5000, degisti = false;"),
        ("const r = await istek('/istek/' + encodeURIComponent(m.istekId));","""const on = [m.metin,m.durum,m.dusunce,m.asama,m.okumaHatasi,m.kaynaklar?.length];
        const r = await istek('/istek/' + encodeURIComponent(m.istekId));"""),
        ("(suan()-m.basladi<12000 ? 550 : 1150)","(l.length>1 ? 600 : m.metin ? 320 : suan()-m.basladi<12000 ? 420 : 900)"),
        ("      mesajGuncelle(s, m);\n    }));\n    kaydet();","""      if([m.metin,m.durum,m.dusunce,m.asama,m.okumaHatasi,m.kaynaklar?.length].some((v,j)=>v!==on[j])){
        degisti=true;
        mesajGuncelle(s,m);
      }
    }));
    if(degisti)kaydet();"""),
        ("      try {\n        const on = [m.metin,m.durum,m.dusunce,m.asama,m.okumaHatasi,m.kaynaklar?.length];","      const on = [m.metin,m.durum,m.dusunce,m.asama,m.okumaHatasi,m.kaynaklar?.length];\n      try {")
    ]:app=swap(app,a,b)
    ui=swap(src('mx-ui.js'),"models.length?'MiMo sunucusu · '+models.join(' / '):j.model?'Ana model · '+j.model:","models.length||j.model?'MiMo':")
    page=src('index.html');sw=src('sw.js')
    for n in ['mx-ui.js','mx-mimo-app.js']:
        page=swap(page,n+'?v=mx30v1',n+'?v=akis31')
        sw=swap(sw,n+'?v=mx30v1',n+'?v=akis31')
    sw=swap(sw,'mimo-k-mx30v1','mimo-k-akis31')
    return {'mimo/index.html':page,'mimo/sw.js':sw,'mimo/mx-mimo-app.js':app,'mimo/mx-ui.js':ui}


def require(test,msg):
    if not test: raise ValueError(msg)
def checksum(data):
    return hashlib.sha256(data).hexdigest()
def regular(p):
    require(p.resolve()==p,'Bağlantı yolu reddedildi '+p.name)
    if not p.exists():return None
    i=p.lstat()
    require(stat.S_ISREG(i.st_mode) and i.st_size<3000000 and i.st_nlink==1 and not i.st_mode&0o7000, 'Beklenmeyen dosya '+p.name)
    return p.read_bytes()
def obj(data):
    return checksum(data) if data is not None else None
def atomic(p,current,data):
    require(regular(p)==current,'Dosya eşzamanlı değişti '+p.name)
    if data is None:
        if current is not None:p.unlink()
    else:
        info=p.stat() if current is not None else (p.parent/'index.html').stat()
        fd,t=tempfile.mkstemp(prefix='.mx-yaz-',dir=p.parent)
        try:
            with os.fdopen(fd,'wb') as f:
                f.write(data)
                f.flush()
                if os.geteuid()==0:os.fchown(f.fileno(),info.st_uid,info.st_gid)
                os.fchmod(f.fileno(),stat.S_IMODE(info.st_mode) if current is not None else 0o644)
                os.fsync(f.fileno())
            require(regular(p)==current,'Dosya değişti '+p.name)
            os.replace(t,p)
        finally:
            if os.path.exists(t):os.unlink(t)
    d=os.open(p.parent,os.O_DIRECTORY|os.O_RDONLY)
    try:os.fsync(d)
    finally:os.close(d)

def validate(root,data,lab):
    for name,b in data.items():
        require(regular(root/name)==b,'Disk doğrulaması başarısız '+name)
    if lab:return
    def fetch(name):
        url='https://mertixtanstudios.com/'+name.replace('index.html','')+'?mxcheck='+str(time.time_ns())
        for local in (True,False):
            args=['/usr/bin/curl','-q','--noproxy','*','-fsS','--max-time','7','--max-filesize','3000000','-H','Cache-Control: no-cache']
            if local:args+=['--resolve','mertixtanstudios.com:443:127.0.0.1']
            try:
                res=subprocess.run(args+[url],capture_output=True,timeout=9)
                b=res.stdout
                if res.returncode:continue
                if name.startswith('api/'):
                    js=json.loads(b)
                    if isinstance(js,dict) and ('durum' in js if 'mimo-ai' in name else js.get('acik') is True):return
                elif name.endswith('index.html'):
                    if b'mx-ui.js?v=akis31' in b and b'mx-mimo-app.js?v=akis31' in b:return
                elif b==data[name]:return
            except (ValueError,subprocess.TimeoutExpired):pass
        raise ValueError('HTTPS doğrulaması başarısız /'+name)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch,[*data,'api/mimo-ai/durum','api/mimo-ses/durum']))

def transform(old):
    for name,digest in CHECK.items():
        v=old[name]
        require(v is not None,'Bulunamadı '+name)
        if digest:
            require(checksum(v.replace(b'\r\n',b'\n').strip())==digest,'Sürüm değişmiş '+name)
    return {k:v.encode() for k,v in make({n:b.decode() for n,b in old.items()}).items()}

def main():
    os.umask(0o077)
    args=sys.argv[1:]
    src=Path(__file__).resolve()
    lab=len(args)==2 and args[0]=='--test'
    back=args==['--geri']
    require(not args or lab or back,'Seçenekler --test DİZİN veya --geri')
    folder=src.parent if back else None
    meta=None
    if back:
        require(folder.name.startswith('mimo-yedek-') and folder.stat().st_uid==os.geteuid() and not folder.stat().st_mode&0o077,'Yedekteki kur.py ile çalıştır.')
        meta=json.loads(regular(folder/'kayit.json'))
        lab=meta['lab']
    root=Path(meta['root'] if back else args[1]).absolute() if lab else WEB
    require(not lab or (root!=WEB and WEB not in root.parents),'Canlı site test dizini olamaz.')
    require(lab or (os.geteuid()==0 and Path('/usr/bin/curl').is_file()),'Site sunucusunda root ve curl gerekli.')
    for d in (root,root/'mimo'):
        require(d.is_dir() and d.resolve()==d, 'Site dizini bulunamadı veya bağlantı '+str(d))
    lock=os.open(root,os.O_DIRECTORY|os.O_NOFOLLOW|os.O_RDONLY)
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if back:
        require(str(root)==meta['root'],'Yedek siteyle eşleşmiyor.')
        old={n:regular(folder/n) for n in CHECK}
    else:
        old={n:regular(root/n) for n in CHECK}
        if all(b'mx-ui.js?v=akis31' in (old[n] or b'') for n in ('mimo/index.html',)):
            require(all(obj(regular(root/n))==v for n,v in EXPECTED.items()),'Kısmi veya farklı bir sürüm kurulu. Üzerine yazılmadı.')
            print('Bu MiMo güncellemesi zaten kurulu.');return
    delta=transform(old)
    files=sorted(delta,key=lambda n: (3 if n=='index.html' else 2 if n.endswith('/sw.js') else 1 if n.endswith('index.html') else 0,n))
    if back:
        files.reverse()
        require({n:checksum(v) for n,v in delta.items()}==meta['new'],'Yedek doğrulanamadı.')
    for n in CHECK:
        require(obj(old[n])==(meta['old'][n] if back else obj(regular(root/n))),'Kaynak değişti '+n)
    before={n:old.get(n) for n in files}
    if not back:
        for n in files:require(regular(root/n)==before[n],'Başka bir dosyanın üzerine yazılmadı '+n)
        base=root.parent if lab else Path('/root')
        require(base.resolve()==base and base!=root and root not in base.parents,'Yedek konumu uygun değil.')
        folder=Path(tempfile.mkdtemp(prefix='mimo-yedek-',dir=base))
        record={'root':str(root),'lab':lab,'old':{k:checksum(v) for k,v in old.items()},'new':{k:checksum(v) for k,v in delta.items()}}
        for n,data in {**old,'kur.py':src.read_bytes(),'kayit.json':json.dumps(record).encode()}.items():
            dst=folder/n
            dst.parent.mkdir(exist_ok=True)
            with dst.open('xb') as f:
                f.write(data);f.flush();os.fsync(f.fileno())
            require(regular(dst)==data,'Yedek doğrulanamadı.')
        print('Özel yedek hazır. Geri almak için', 'python3 -I -S -X utf8 '+str(folder/'kur.py')+' --geri', flush=True)
    else:
        before,delta=delta,before
        for n in files:require(regular(root/n) in (before[n],delta[n]),'Sonradan değişmiş '+n)
    changed=[]
    def stop(*_):raise KeyboardInterrupt()
    for sig in (signal.SIGHUP,signal.SIGTERM):signal.signal(sig,stop)
    try:
        for n in files:
            if back and regular(root/n)==delta[n]:continue
            changed.append(n)
            atomic(root/n,before[n],delta[n])
        print('Dosyalar ve bağlantılar kontrol ediliyor…',flush=True)
        validate(root,delta,lab or back)
    except BaseException:
        for sig in (signal.SIGHUP,signal.SIGTERM,signal.SIGINT):signal.signal(sig,signal.SIG_IGN)
        issues=[]
        for n in reversed(changed):
            try:
                got=regular(root/n)
                if got==delta[n]:atomic(root/n,got,before[n])
                if regular(root/n)!=before[n]:issues.append(n)
            except Exception:issues.append(n)
        if issues:print('Elle kontrol gerekli',issues,folder)
        else:print('Değişiklikler geri alındı.')
        raise
    print('Geri alındı.' if back else 'Yerel deneme tamamlandı.' if lab else 'MİMO GÜNCELLENDİ · Klasik /mimo/ · Akıcı yanıtlar · Ses ve model servisleri yanıt verdi.')
if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:print('İşlem durduruldu.');sys.exit(130)
    except Exception as e:print('DURDU |',str(e)[:220]);sys.exit(1)
