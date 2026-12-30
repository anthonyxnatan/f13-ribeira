# Compila o Setup no Linux. Uso: python3 build.py VERSAO saida.exe   (precisa de mono-devel)
import sys,os,zipfile,subprocess,struct
M=os.environ.get('MODS','../mods')
with zipfile.ZipFile('mods.zip','w',zipfile.ZIP_DEFLATED) as z:
    for r,_,fs in sorted(os.walk(M)):
        for f in sorted(fs):
            rel=os.path.relpath(os.path.join(r,f),M)
            if not rel.startswith('_') and f!='LEIA-ME.txt': z.write(os.path.join(r,f),rel)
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
subprocess.check_call(('mcs '+X+' -target:winexe -platform:anycpu -optimize+ -nostdlib -noconfig -codepage:utf8 -out:'+O+' -win32res:app.res -resource:mods.zip,mods.zip -resource:capa.jpg,capa.jpg -resource:pacote.json,pacote.json -r:/usr/lib/mono/4.5-api/mscorlib.dll,/usr/lib/mono/4.5-api/System.dll,/usr/lib/mono/4.5-api/System.Windows.Forms.dll,/usr/lib/mono/4.5-api/System.Drawing.dll,/usr/lib/mono/4.5-api/System.Web.Extensions.dll,/usr/lib/mono/4.5-api/System.IO.Compression.dll,/usr/lib/mono/4.5-api/System.Core.dll Setup.cs Versao.cs').split())
