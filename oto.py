"""MiMo 685 • Linux CPU. Salt okunur kaynaklar, ayrı adaptörler, etkileşimsiz çalışma."""
import fcntl, hashlib, io, json, os, platform, re, shutil, struct, subprocess as sp, sys, tempfile, time, urllib.request, zipfile
from pathlib import Path

ZIP_URL="https://raw.githubusercontent.com/MertixtanStudios/Mertixtan-apps/d13d8441d5da3e1888ed7d43d75ce7fd62ed3566/MIMO-685.zip"
ZIP_SHA="46d9edfec75675c0d683e5957b0790a67b238234b24b620d8006fb989ddee3f4"
G=2**30
SIZES={(2048,24,6144):'2B',(2560,32,9216):'4B'}
HOME=Path.home()
ROOT=HOME/'MIMO-685-CPU'
SRC=ROOT/'paket'
PY=ROOT/'ortam/bin/python'
here=Path(__file__).resolve()
def require(test,msg):
    if not test:raise ValueError(msg)
def fetch(url,expected,limit):
    for i in range(3):
        try:
            with urllib.request.urlopen(url,timeout=60) as f:b=f.read(limit+1)
            require(len(b)<=limit and hashlib.sha256(b).hexdigest()==expected,"İndirme doğrulanamadı.")
            return b
        except OSError:
            if i==2:raise
            time.sleep(2)
def private(folder):
    folder.mkdir(mode=0o700,exist_ok=True)
    st=folder.lstat()
    require(not folder.is_symlink() and folder.is_dir() and st.st_uid==os.geteuid() and not st.st_mode&0o077,"Özel çalışma dizini gerekiyor.")
def paket():
    z=ROOT/'MIMO-685.zip'
    if not z.exists():
        b=fetch(ZIP_URL,ZIP_SHA,50000)
        with tempfile.NamedTemporaryFile(dir=ROOT,delete=False) as f:f.write(b)
        os.replace(f.name,z)
    require(z.is_file() and not z.is_symlink() and z.stat().st_size<50000 and hashlib.sha256(z.read_bytes()).hexdigest()==ZIP_SHA,'ZIP doğrulaması başarısız.')
    if not SRC.exists():
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            with zipfile.ZipFile(z) as arc:arc.extractall(Path(tmp)/'kod')
            (Path(tmp)/'kod').rename(SRC)
    with zipfile.ZipFile(z) as arc:
        for n in arc.namelist():require((SRC/n).read_bytes()==arc.read(n),'Paketin yerel kopyası değiştirilmiş.')
    print("ZIP doğrulandı.",z)

def gguf_boyut(p):
    # Kimlik için yalnızca sürüm, mimari ve boyut alanları okunur.
    with p.open('rb') as f:
        magic,v,nt,nkv=struct.unpack('<4sIQQ',f.read(24))
        if magic!=b'GGUF' or v not in (2,3) or not 300<=nt<=500 or nkv>10000:return
        buf=f.read(524288)
    arch=b'general.architecture'
    if struct.pack('<Q',len(arch))+arch+struct.pack('<IQ',8,6)+b'qwen35' not in buf:return
    def number(name):
        k=('qwen35.'+name).encode()
        ix=buf.find(struct.pack('<Q',len(k))+k)
        if ix>=0:
            tag,val=struct.unpack_from('<II',buf,ix+8+len(k))
            if tag==4:return val
    return SIZES.get(tuple(number(k) for k in ('embedding_length','block_count','feed_forward_length')))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def api(endpoint,name=None):
    req=urllib.request.Request("http://127.0.0.1:11434/api/"+endpoint,
        data=json.dumps({'model':name}).encode() if name else None,headers={'Content-Type':'application/json'})
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    try:
        with op.open(req,timeout=4) as f:return json.loads(f.read(3000000))
    except (OSError,ValueError):return {}

def ollama():
    for item in api('tags').get('models',[])[:64]:
        name=item.get('name','')
        if not re.fullmatch('[a-zA-Z0-9._:/-]+',name):continue
        lines=api('show',name).get('modelfile','').splitlines()
        separate=any(x.strip().upper().startswith('ADAPTER ') for x in lines)
        for line in lines:
            if line.startswith('FROM /'):yield Path(line[5:].strip()),separate
    # Ollama çalışmıyorsa yerel manifestten yalnız model katmanına bak.
    homes=[HOME/'.ollama/models',Path('/usr/share/ollama/.ollama/models'),Path('/var/lib/ollama/models'),Path('/var/lib/ollama/.ollama/models')]
    if os.environ.get('OLLAMA_MODELS'):homes.append(Path(os.environ['OLLAMA_MODELS']))
    for d in homes:
        if not d.is_absolute():continue
        for m in (d/'manifests').glob('*/*/*/*'):
            try:
                if m.is_symlink() or not m.is_file() or m.stat().st_size>200000:continue
                layers=json.loads(m.read_text()).get('layers',[])
                separate=any(x.get('mediaType','').endswith('.adapter') for x in layers)
                for layer in layers:
                    ident=layer.get('digest','')
                    if layer.get('mediaType')=='application/vnd.ollama.image.model' and re.fullmatch('sha256:[a-f0-9]{64}',ident):
                        yield d/'blobs'/ident.replace(':','-'),separate
            except (OSError,ValueError,TypeError,AttributeError):continue

def kokler():
    return [Path(x) for x in ['/var/lib/insa','/var/lib/mimo','/var/lib/mimo-ai','/opt/insa','/opt/mimo','/opt/mimo-ai',
        '/opt/mertixtan','/opt/models','/opt/llama.cpp/models','/opt/insa-ai','/var/lib/mertixtan','/srv/mimo','/srv/models','/var/lib/llama.cpp','/usr/local/share/llama.cpp/models']]+[HOME/'models',HOME/'mimo',HOME/'llama.cpp/models',HOME/'.cache/llama.cpp',HOME/'.cache/huggingface/hub']
def yerel():
    for d in kokler():
        if not d.is_dir() or d.is_symlink():continue
        for base,dirs,files in os.walk(d):
            p=Path(base)
            dirs[:]=[n for n in dirs if len(p.relative_to(d).parts)<4 and n not in ('venv','node_modules','uploads','yayin','blobs','backups') and not n.startswith('.')]
            if 'adapter_config.json' in files or any(('lora' in f.lower() or 'adapter' in f.lower()) and f.lower().endswith(('.gguf','.safetensors')) for f in files):
                print("Ayrı adaptörlü dizin atlandı.",p)
                dirs.clear()
                continue
            if 'config.json' in files and 'tokenizer.json' in files and any(x.endswith('.safetensors') for x in files):yield p
            for f in files:
                if f.lower().endswith('.gguf'):yield p/f

def bul():
    found={'2B':{},'4B':{}}
    attached=list(ollama())
    ignore={p.resolve() for p,b in attached if b}
    for p in [x for x,b in attached if not b]+list(yerel()):
        try:
            if not p.is_absolute() or p.is_symlink() or not str(p).isprintable() or p.resolve() in ignore:continue
            if p.is_file() and 800000000<p.stat().st_size<13000000000:
                size=gguf_boyut(p)
            elif p.is_dir():
                f=p/'config.json'
                if f.stat().st_size>1000000:continue
                data=json.loads(f.read_text())
                cfg=data.get("text_config",data)
                if cfg.get("model_type")!="qwen3_5_text":continue
                size=SIZES.get(tuple(cfg.get(k) for k in ('hidden_size','num_hidden_layers','intermediate_size')))
                if not size:continue
                import plan
                plan.check(data,size)
            else:continue
            if size:
                s=p.stat()
                found[size][s.st_dev,s.st_ino]=p
        except (OSError,ValueError,struct.error,TypeError,AttributeError):continue
    return found

def cal(*args,**kw):
    sp.run([str(a) for a in args],check=True,stdin=sp.DEVNULL,**kw)
def uv_ve_python():
    # İşletim sisteminin Python'unu veya paketlerini değiştirme.
    variants={
      'x86_64':('3a/a9/a83cee9b8cf63e57ce64ba27c77777cc66410e144fd178368f55af1fa18d','8efec4ef5acddc35f0867998c44e0b15fc4dace1e4c26d01443871a2fbb04bf6'),
      'aarch64':('e4/eb/289b6a59fff1613958499a886283f52403c5ce4f0a8a550b86fbd70e8e4f','d6a33bd5309f8fb77d9fc249bb17f77a23426e6153e43b03ca1cd6640f0a423d')}
    a=platform.machine()
    require(a in variants,'Linux x86_64 veya aarch64 gerekli.')
    part,dig=variants[a]
    u=ROOT/'uv'
    url=f'https://files.pythonhosted.org/packages/{part}/uv-0.8.22-py3-none-manylinux_2_17_{a}.manylinux2014_{a}.musllinux_1_1_{a}.whl'
    with zipfile.ZipFile(io.BytesIO(fetch(url,dig,40000000))) as w:
        binary=w.read(next(n for n in w.namelist() if n.endswith('/scripts/uv')))
    with tempfile.NamedTemporaryFile(dir=ROOT,delete=False) as f:f.write(binary)
    os.chmod(f.name,0o700)
    os.replace(f.name,u)
    os.environ.update(UV_PYTHON_INSTALL_DIR=str(ROOT/'python'),UV_CACHE_DIR=str(ROOT/'uv-cache'),UV_NO_PROGRESS='1')
    if not PY.exists():cal(u,'venv','--python','3.11',ROOT/'ortam')
    return [u,'pip','install','--python',PY,'--no-cache']

def ortam():
    os.environ.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',PIP_DISABLE_PIP_VERSION_CHECK='1',PIP_NO_INPUT='1',
        PIP_NO_CACHE_DIR='1',HF_HOME=str(ROOT/'hf'),HF_HUB_DISABLE_TELEMETRY='1',PYTHONUNBUFFERED='1',PYTHONDONTWRITEBYTECODE='1')
    for name in ('PYTHONPATH','PYTHONHOME','VIRTUAL_ENV'):os.environ.pop(name,None)
    if (ROOT/'kuruldu').exists() and PY.exists():return
    if not PY.exists():
        py=next((shutil.which('python3.'+i) for i in ('12','11','13') if shutil.which('python3.'+i)),None)
        if py:
            try:cal(py,'-I','-m','venv',ROOT/'ortam',stdout=sp.DEVNULL,stderr=sp.DEVNULL)
            except sp.CalledProcessError:pass
    if PY.exists() and sp.run([str(PY),'-m','pip','--version'],capture_output=True).returncode==0:
        installer=[PY,'-m','pip','install','--no-cache-dir']
    else:installer=uv_ve_python()
    print("Özel Python ortamı ve CPU paketleri hazırlanıyor.")
    cal(*installer,'--index-url','https://download.pytorch.org/whl/cpu','torch==2.8.0')
    cal(*installer,'--index-url','https://pypi.org/simple','-r',SRC/'requirements.txt')
    cal(PY,SRC/'plan.py','--dogrula')
    cal(PY,'-c','import gguf, safetensors, jinja2')
    (ROOT/'kuruldu').touch()

def source_key(p):
    h=hashlib.sha256()
    files=[p] if p.is_file() else sorted(x for x in p.iterdir() if x.suffix in ('.safetensors','.json','.jinja'))
    for file in files:
        st=file.stat()
        h.update(repr((str(file.resolve()),st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)).encode())
    return h.hexdigest()[:16]

def islem(size,p):
    import egit
    private_dir=ROOT/(size+'-'+source_key(p))
    private(private_dir)
    mark=private_dir/'tamam'
    base=private_dir/'metin' if p.is_file() else p
    output=private_dir/'kayit'
    dest=private_dir/'mimo.gguf'
    answer=private_dir/'cevaplar.jsonl'
    first=output/'adim-000002'
    final=output/'adim-000064'
    if mark.exists() and dest.is_file() and answer.is_file():
        print(size,'daha önce tamamlandı.',dest)
        return
    n=egit.hesap(size,'685')
    need=(7.84 if size=='4B' else 3.51)+8*n/G+2.1
    disk=(0 if base.exists() else (8 if size=='4B' else 4))+sum(4*n/G+.08 for d in (first,final) if not d.exists())+(0 if dest.exists() else 2*n/G)+(1.5 if (ROOT/'kuruldu').exists() else 4)
    free=egit.bos_ram()
    space=shutil.disk_usage(ROOT).free/G
    print(f"{size} için {need:.2f} GiB RAM, {disk:.2f} GiB disk gerekli. Boş RAM {free:.2f}, disk {space:.2f} GiB.")
    require(space>=disk and free>=need,"Boş alan veya RAM yetersiz. Çalışan servisler durdurulmadı.")
    ortam()
    if not base.exists():
        print(size,"GGUF eğitim kopyası hazırlanıyor.")
        cal(PY,SRC/'gguf_al.py',size,p,base)
    train=[PY,SRC/'egit.py',size,base,output,'--profil','685','--kaydet','64','--islemci','2']
    if not final.exists():
        if not first.exists():
            if output.exists():
                require(not any(x.name.startswith('adim-') for x in output.iterdir()),'Beklenmeyen eski kayıt var.')
                output.rename(private_dir/('yarim-'+str(time.time_ns())))
            print(size,"2 adım deneme başladı.")
            cal(*train,'--adim','2')
        print(size,"Eğitim son kayıttan 64 adıma tamamlanıyor.")
        cal(*train,'--adim','64','--devam',first)
    if not dest.exists():cal(PY,SRC/'aktar.py',final,dest)
    require(dest.stat().st_size>2*n,'Adaptör boyutu hatalı.')
    print(size,'Adaptör hazır.',dest)
    tmp=private_dir/'sorular.tmp'
    with tmp.open('w',encoding='utf8') as f:cal(PY,SRC/'karsilastir.py',base,final,stdout=f)
    lines=tmp.read_text(encoding='utf8').splitlines()
    require(len(lines)==6 and all('sonra' in json.loads(line) for line in lines),'Karşılaştırma tamamlanamadı.')
    tmp.replace(answer)
    mark.touch()
    print(size,'tamamlandı. Önce ve sonra yanıtları',answer)

def worker():
    os.nice(8)
    paket()
    sys.path.insert(0,str(SRC))
    print("Yerel Ollama ve model klasörleri kontrol ediliyor.")
    jobs=bul()
    ok=[]
    skipped=[]
    for size,models in jobs.items():
        if not models:
            print(size,'bu sunucuda uygun yerel model bulunamadı.')
            continue
        if len(models)>1:
            print(size,'birden çok kopya var. Bu boyut atlandı.')
            skipped.append(size)
            continue
        try:
            islem(size,next(iter(models.values())))
            ok.append(size)
        except sp.CalledProcessError as e:
            print(size,"işlem tamamlanamadı, çıkış kodu",e.returncode)
            skipped.append(size)
        except (ValueError,OSError) as e:
            print(size,"durdu.",e)
            skipped.append(size)
    print("Tamamlanan modeller",', '.join(ok) or 'yok')
    if skipped:print('Atlanan veya yarım kalan',', '.join(skipped))
    print("Orijinal model dosyaları ve canlı servisler değiştirilmedi.")
    return 0 if ok and not skipped else 1

def son_log(path):
    if path.is_file():
        with path.open('rb') as f:
            f.seek(max(0,path.stat().st_size-1400))
            print(f.read().decode('utf-8','replace'))

def main():
    os.umask(0o077)
    private(ROOT)
    os.chdir(ROOT)
    log=ROOT/'egitim.log'
    if sys.argv[1:]==['--log']:
        son_log(log)
        return 0
    if sys.argv[1:]==['--is']:
        return worker()
    if sys.argv[1:]==['--kontrol']:
        paket()
        sys.path.insert(0,str(SRC))
        print({k:len(v) for k,v in bul().items()})
        return 0
    require(not sys.argv[1:],"Geçersiz seçenek")
    lock=open(ROOT/'kilit','a')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        print("Eğitim işlemi zaten açık. İkinci işlem başlatılmadı.",log)
        son_log(log)
        return 0
    with log.open('ab',buffering=0) as out:
        start=out.tell()
        proc=sp.Popen([sys.executable,'-I','-u',str(here),'--is'],start_new_session=True,
            stdin=sp.DEVNULL,stdout=out,stderr=sp.STDOUT,pass_fds=(lock.fileno(),))
    lock.close()
    print('MiMo arka planda başladı. İşlem numarası',proc.pid,flush=True)
    print("Kayıt",log,flush=True)
    print("Bu ekranı kapatmak yalnızca takibi sonlandırır.",flush=True)
    try:
        with log.open('rb') as f:
            f.seek(start)
            while True:
                end=proc.poll()
                data=f.read()
                if data:print(data.decode(errors='replace'),end='',flush=True)
                if end is not None:return end
                time.sleep(.5)
    except (KeyboardInterrupt,BrokenPipeError):return 0

if __name__=='__main__':
    try:sys.exit(main())
    except (OSError,ValueError,zipfile.BadZipFile) as e:sys.exit("MiMo durdu. "+str(e))
