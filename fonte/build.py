# Compila o Setup no Linux. Uso: python3 build.py VERSAO saida.exe   (precisa de mono-devel)
# Tambem monta ../pacotes: um .zip por mod, em partes de ate 20 MB (o GitHub recusa arquivo com mais de 100 MB)
# A pasta mods/ nao vai para o Git: cada pacote e um zip com o conteudo dela (junte as partes na ordem de indice.txt)
import sys,os,zipfile,subprocess,struct,hashlib,io
M=os.environ.get('MODS','../mods'); PC=os.environ.get('PACOTES','../pacotes'); PARTE=20*10**6; os.makedirs(PC,exist_ok=True)
S=lambda b:hashlib.sha256(b).hexdigest(); linhas=[]; tudo={}
for mod in sorted(os.listdir(M)):
    raiz=os.path.join(M,mod,'Content'); fs=sorted(os.path.relpath(os.path.join(r,f),raiz).replace(os.sep,'/') for r,_,q in os.walk(raiz) for f in q)
    if mod.startswith('_') or not fs: continue
    assert '|' not in mod; b=io.BytesIO()
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for f in fs:
            d=open(os.path.join(raiz,f),'rb').read(); n=f.lower().replace('.remendo',''); assert n not in tudo,('dois mods mexem em',f); tudo[n]=S(d).upper()
            i=zipfile.ZipInfo(f,(1980,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,d)     # data fixa: mod igual gera pacote igual
    b=b.getvalue(); ps=[]
    for o in range(0,len(b),PARTE):
        p=b[o:o+PARTE]; ps.append(S(p)); f=os.path.join(PC,ps[-1]+'.parte')
        if not os.path.exists(f): open(f,'wb').write(p)
    linhas.append('|'.join((mod,S(b),str(len(b)),','.join(ps)))); print('  %-20s %6.1f MB em %d parte(s)'%(mod,len(b)/1e6,len(ps)))
cod=S('\n'.join(k+' '+tudo[k] for k in sorted(tudo)).encode()).upper()[:8]; open('indice.txt','w',encoding='utf-8').write('\n'.join([cod]+linhas)+'\n'); print('codigo',cod)
# recursos win32: icone + manifesto num .res unico
def res(t,n,data,fl=0x1010):
    h=struct.pack('<HHHH',0xffff,t,0xffff,n)+struct.pack('<IHHII',0,fl,0,0,0); b=struct.pack('<II',len(data),8+len(h))+h+data
    return b+b'\0'*(-len(b)%4)
ico=open('icon.ico','rb').read(); n=struct.unpack_from('<H',ico,4)[0]; out=res(0,0,b'',0); g=struct.pack('<HHH',0,1,n)
for i in range(n):
    e=ico[6+16*i:22+16*i]; sz,off=struct.unpack_from('<II',e,8); out+=res(3,i+1,ico[off:off+sz]); g+=e[:12]+struct.pack('<H',i+1)
out+=res(14,1,g)+res(24,1,open('app.manifest','rb').read()); open('app.res','wb').write(out)
V=sys.argv[1];O=sys.argv[2];X=' '.join(sys.argv[3:])
open('Versao.cs','w').write('static class Versao { public const string N = "%s"; }'%V)
subprocess.check_call(('mcs '+X+' -target:winexe -platform:anycpu -optimize+ -nostdlib -noconfig -codepage:utf8 -out:'+O+' -win32res:app.res -resource:indice.txt,indice.txt -resource:capa.jpg,capa.jpg -r:/usr/lib/mono/4.5-api/mscorlib.dll,/usr/lib/mono/4.5-api/System.dll,/usr/lib/mono/4.5-api/System.Windows.Forms.dll,/usr/lib/mono/4.5-api/System.Drawing.dll,/usr/lib/mono/4.5-api/System.Web.Extensions.dll,/usr/lib/mono/4.5-api/System.IO.Compression.dll,/usr/lib/mono/4.5-api/System.Core.dll Setup.cs Versao.cs').split())
