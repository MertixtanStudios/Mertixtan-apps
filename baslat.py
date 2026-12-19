"""MiMo 685. ZIP'i doğrular. İki modeli belleğe aynı anda yüklemez."""
import hashlib,json,os,shutil,subprocess,sys,urllib.request,zipfile
from pathlib import Path

KAYNAK='https://raw.githubusercontent.com/MertixtanStudios/Mertixtan-apps/d13d8441d5da3e1888ed7d43d75ce7fd62ed3566/MIMO-685.zip'
OZET='46d9edfec75675c0d683e5957b0790a67b238234b24b620d8006fb989ddee3f4'
ARSIV=Path('MIMO-685.zip')

def indir():
    if ARSIV.exists():
        buf=ARSIV.read_bytes()
    else:
        with urllib.request.urlopen(KAYNAK,timeout=45) as r:
            buf=r.read(50000)
    if hashlib.sha256(buf).hexdigest()!=OZET:
        raise ValueError('ZIP doğrulanamadı. Çalıştırılmadı.')
    if not ARSIV.exists():
        with ARSIV.open('xb') as f:f.write(buf)
    with zipfile.ZipFile(ARSIV) as z:
        if z.testzip():raise ValueError('Arşiv hasarlı.')
    print('MiMo ZIP doğrulandı.',ARSIV.resolve(),flush=True)

class YonlendirmeYok(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw):return None

def sorgu(api,body=None):
    client=urllib.request.build_opener(urllib.request.ProxyHandler({}),YonlendirmeYok())
    req=urllib.request.Request("http://127.0.0.1:11434/api/"+api,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Content-Type":"application/json"})
    with client.open(req,timeout=10) as r:return json.load(r)

def ollama():
    choices={"2B":[],"4B":[]}
    try: models=sorgu("tags").get("models",[])
    except (OSError,ValueError):return choices
    for obj in models:
        tag=obj.get("name","")
        if not tag or not all(c.isalnum() or c in '._:/-' for c in tag):continue
        try:data=sorgu("show",{"model":tag})
        except (OSError,ValueError):continue
        meta=data.get("model_info",{})
        if meta.get("general.architecture")!="qwen35":continue
        shape=(meta.get("qwen35.embedding_length"),meta.get("qwen35.block_count"))
        size={(2048,24):'2B',(2560,32):'4B'}.get(shape)
        if not size:continue
        lines=data.get('modelfile','').splitlines()
        if any(x.strip().upper().startswith("ADAPTER ") for x in lines):
            print(tag,"ayrı adaptör içeriyor, atlandı.")
            continue
        files=[x[5:].strip() for x in lines if x.startswith("FROM /")]
        if len(files)!=1 or not Path(files[0]).is_file():
            print(tag,"temel dosya okunamadı, atlandı.")
            continue
        choices[size].append(tag)
    return choices

def yerel():
    # Sadece MiMo/İnşa model dizinleri. Bağlantılar izlenmez.
    roots=['/var/lib/insa','/var/lib/mimo','/var/lib/mimo-ai','/opt/insa','/opt/mimo',
           '/opt/mimo-ai','/opt/models','/srv/mimo',str(Path.home()/'models')]
    found=[]
    for name in roots:
        root=Path(name)
        if not root.is_dir() or root.is_symlink():continue
        for base,dirs,files in os.walk(root):
            path=Path(base)
            dirs[:]=[n for n in dirs if not n.startswith('.') and n not in ('venv','node_modules','yayin','uploads') and len(path.relative_to(root).parts)<2]
            for fn in files:
                p=path/fn
                if not fn.lower().endswith('.gguf') or not all(x.isprintable() for x in str(p)):continue
                try:
                    if p.is_file() and not p.is_symlink() and p.stat().st_size>800000000 and p not in found:
                        found.append(p)
                        if len(found)>=16:return found
                except OSError:continue
    return found

def sec():
    choices=ollama()
    selected=[]
    for size,items in choices.items():
        if len(items)==1:
            selected.append((size,items[0]))
        elif items:
            print(size,'için aynı boyutta birden çok model var.')
            for i,name in enumerate(items,1):print(i,name)
            n=input('Numara seç veya atlamak için Enter > ').strip()
            if not n:continue
            if not n.isdigit() or not 1<=int(n)<=len(items):raise ValueError("Geçersiz seçim")
            selected.append((size,items[int(n)-1]))
    if selected or any(choices.values()):return selected
    print('Yerel Ollama üzerinden doğrudan kullanılabilir Qwen3.5 bulunamadı.')
    print('Ayrı eski LoRA varsa dur. Birleşik GGUF veya tam HF modelini seç.')
    files=yerel()
    for i,f in enumerate(files,1):print(i,f)
    size=input('Model boyutu (2B veya 4B, çıkmak için Enter) > ').strip().upper()
    if not size:return []
    if size not in choices:raise ValueError("Boyut yanlış.")
    path=input('Dosya numarası, GGUF veya HF klasörünün tam yolu > ').strip()
    if path.isdigit() and 0<int(path)<=len(files):path=str(files[int(path)-1])
    p=Path(path).expanduser()
    if not p.is_absolute() or not p.exists():raise ValueError("Model yolu bulunamadı.")
    if p.is_file():
        with p.open('rb') as f:
            if f.read(4)!=b'GGUF':raise ValueError('GGUF dosyası bekleniyordu.')
    elif not (p/'config.json').is_file():raise ValueError('HF config.json bulunamadı.')
    return [(size,str(p.resolve()))]

def run(jobs,python=sys.executable):
    for size,name in jobs:
        print('Başlıyor',size,name,flush=True)
        args=[python,'-u',str(ARSIV),'--tur']
        subprocess.run(args,input=f'{size}\n{name}\n685\nEVET\n',text=True,check=True,
                       env=dict(os.environ,PYTHONUNBUFFERED="1",PIP_DISABLE_PIP_VERSION_CHECK="1"))
        dest=Path('MIMO-685')/('deneme-'+size+'-685')/'tek-tur.gguf'
        if not dest.is_file() or dest.stat().st_size<1000:
            raise ValueError("Adaptör doğrulanamadı.")
        print('Kayıt',dest.resolve(),flush=True)
    print("Seçilen modeller tamamlandı. Canlı servisler ve orijinal ağırlıklar değişmedi.")

def main():
    os.umask(0o077)
    if sys.version_info[:2] not in [(3,11),(3,12),(3,13)]:
        for name in ('python3.12','python3.11','python3.13'):
            py=shutil.which(name)
            if py and os.path.realpath(py)!=os.path.realpath(sys.executable):
                os.execv(py,[py,*sys.argv])
        raise ValueError('Python 3.11 veya 3.12 ve venv modülü gerekiyor.')
    if sys.argv[1:] not in ([],['--kontrol']):raise ValueError('Geçersiz seçenek.')
    indir()
    if sys.argv[1:]:
        subprocess.run([sys.executable,str(ARSIV),'--kontrol'],check=True)
        return
    jobs=sec()
    if not jobs:raise ValueError('Model seçilmedi.')
    print('Çalışma klasörü',Path.cwd())
    print("685 profili. Sıra",", ".join(s+" "+t for s,t in jobs))
    print("Her model için iki adımlık deneme, ardından toplam 64 adım. Canlı siteye kurulum yapılmaz.")
    run(jobs)

if __name__=='__main__':
    try:main()
    except (OSError,ValueError,EOFError,zipfile.BadZipFile) as err:sys.exit('Durdu. '+str(err))
    except subprocess.CalledProcessError:sys.exit('Eğitim tamamlanmadı. Yukarıdaki son hata satırına bak.')
    except KeyboardInterrupt:sys.exit('İşlem kesildi.')
