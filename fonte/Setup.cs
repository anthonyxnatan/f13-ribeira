using System; using System.Collections.Generic; using System.Diagnostics; using System.Drawing; using System.Drawing.Drawing2D; using System.IO; using System.IO.Compression;
using System.Linq; using System.Reflection; using System.Security.Cryptography; using System.Text; using System.Text.RegularExpressions;
using System.Net; using System.Threading; using System.Web.Script.Serialization; using System.Windows.Forms; using Microsoft.Win32;
[assembly: AssemblyTitle("Ribeira 13 - Instalador de mods")] [assembly: AssemblyProduct("Ribeira 13")] [assembly: AssemblyVersion(Versao.N)]

class Recado : Exception { public Recado(string m) : base(m) {} }
public class Arq { public string rel { get; set; } public bool novo { get; set; } public string mod { get; set; } }
public class Estado { public string codigo { get; set; } public bool pakRenomeado { get; set; } public List<Arq> arquivos { get; set; } }

// A pasta de backup continua "_F13Amigos" (nome antigo) para reconhecer quem ja tinha instalado.
// Os mods ficam FORA do .exe, em pacotes no GitHub (um .zip por mod, partido em pedacos menores que o limite de 100 MB).
// O .exe so leva a lista (recurso indice.txt): 1a linha = codigo do conjunto; depois "nome|sha256 do zip|tamanho|sha256 de cada parte,..."
class Pacote { public string Mod, Sha; public long Tam; public string[] Partes; public string Zip { get { return Path.Combine(Pacotes.Pasta, Sha + ".zip"); } } }
class Item { public string Rel, Mod, Ent; public Pacote De; public bool Remendo { get { return Ent.EndsWith(Motor.Rem); } } }

static class Pacotes {
    public static readonly string Pasta = Environment.GetEnvironmentVariable("RIBEIRA13_PACOTES") ?? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Ribeira13", "pacotes");
    public static readonly string Codigo; public static readonly List<Pacote> Lista = new List<Pacote>();
    static Pacotes() {
        using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream("indice.txt")) using (var r = new StreamReader(s, Encoding.UTF8)) {
            Codigo = r.ReadLine().Trim(); string l;
            while ((l = r.ReadLine()) != null) { var c = l.Trim().Split(new[] { '|' }); if (c.Length == 4) Lista.Add(new Pacote { Mod = c[0], Sha = c[1], Tam = long.Parse(c[2]), Partes = c[3].Split(new[] { ',' }) }); }
        }
    }
    static string Soma(string f) { using (var h = SHA256.Create()) using (var s = File.OpenRead(f)) return BitConverter.ToString(h.ComputeHash(s)).Replace("-", "").ToLowerInvariant(); }
    static bool Confere(string f, string sha) { try { return File.Exists(f) && Soma(f) == sha; } catch { return false; } }
    // Baixa so o que falta. Cada parte e conferida; se a internet cair, a proxima tentativa continua de onde parou
    public static void Baixar(Action<int, string> prog) {
        Directory.CreateDirectory(Pasta); var falta = Lista.Where(p => !Confere(p.Zip, p.Sha)).ToList(); long total = falta.Sum(p => p.Tam), feito = 0;
        if (falta.Count > 0) try { var d = new DriveInfo(Path.GetPathRoot(Path.GetFullPath(Pasta))); if (d.AvailableFreeSpace < total * 2 + 50000000) throw new Recado("Falta espaço no disco " + d.Name + " para baixar os personagens (" + (total * 2 / 1000000 + 50) + " MB).\n\nNada foi alterado no jogo."); } catch (ArgumentException) { }
        foreach (var p in falta) {
            foreach (var sha in p.Partes) {
                var f = Path.Combine(Pasta, sha + ".parte"); long antes = feito;
                // pasta "pacotes" ao lado do Setup (teste, ou instalar sem internet)
                var perto = Path.Combine(Path.GetDirectoryName(Application.ExecutablePath), "pacotes", sha + ".parte"); if (!Confere(f, sha) && Confere(perto, sha)) { File.Copy(perto, f, true); File.SetAttributes(f, FileAttributes.Normal); prog(total == 0 ? 0 : (int)Math.Min(100, antes * 100 / total), "Baixando " + p.Mod + " (" + antes / 1000000 + " de " + total / 1000000 + " MB)"); }
                if (!Confere(f, sha)) {
                    Exception erro = null; bool ok = false;
                    for (int n = 0; n < 4 && !ok; n++) try {
                        if (n > 0) Thread.Sleep(1500 * n);
                        Atualizador.Arquivo("pacotes/" + sha + ".parte", f + ".tmp", lidos => prog(total == 0 ? 0 : (int)Math.Min(100, (antes + lidos) * 100 / total), "Baixando " + p.Mod + " (" + (antes + lidos) / 1000000 + " de " + total / 1000000 + " MB)"));
                        if (Soma(f + ".tmp") != sha) throw new Exception("um arquivo chegou incompleto");
                        if (File.Exists(f)) File.Delete(f); File.Move(f + ".tmp", f); ok = true;
                    } catch (Exception x) { erro = x; }
                    if (!ok) throw new Recado("Não consegui baixar " + p.Mod + ".\n\nConfira a internet e tente de novo: ele continua de onde parou.\n\nNada foi alterado no jogo. (" + erro.Message + ")");
                }
                feito = antes + new FileInfo(f).Length;
            }
            using (var o = File.Create(p.Zip + ".tmp")) foreach (var sha in p.Partes) using (var i = File.OpenRead(Path.Combine(Pasta, sha + ".parte"))) i.CopyTo(o);
            if (Soma(p.Zip + ".tmp") != p.Sha) throw new Recado("O pacote de " + p.Mod + " veio com defeito. Tente de novo mais tarde.\n\nNada foi alterado no jogo.");
            if (File.Exists(p.Zip)) File.Delete(p.Zip); File.Move(p.Zip + ".tmp", p.Zip);
            foreach (var sha in p.Partes) File.Delete(Path.Combine(Pasta, sha + ".parte"));
        }
    }
    // Joga fora os pacotes de versoes antigas (so mexe nos nomes que o proprio Setup cria)
    public static void Limpar() { try { var bons = new HashSet<string>(Lista.Select(p => p.Sha + ".zip")); foreach (var f in Directory.GetFiles(Pasta)) { var n = Path.GetFileName(f); if (Regex.IsMatch(n, @"^[0-9a-f]{64}\.(zip|parte)(\.tmp)?$") && !bons.Contains(n)) File.Delete(f); } } catch { } }
}

static class Motor {
    // ".remendo": pequena mudanca aplicada no arquivo ORIGINAL do proprio jogo (mapas), para nao distribuir o arquivo inteiro
    public const string Rem = ".remendo"; public static readonly List<string> Pulados = new List<string>();
    static string Hex(byte[] b) { return BitConverter.ToString(b); }
    static string SomaArq(string f) { using (var h = SHA256.Create()) using (var s = File.OpenRead(f)) return Hex(h.ComputeHash(s)); }
    static byte[] LerEntrada(ZipArchive z, string n) { using (var x = z.GetEntry(n).Open()) using (var m = new MemoryStream()) { x.CopyTo(m); return m.ToArray(); } }
    // "TXT1": troca um trecho de um arquivo de configuracao (tamanho do trecho antigo, antigo, novo)
    static bool Texto(byte[] r) { return Encoding.ASCII.GetString(r, 0, 4) == "TXT1"; }
    static byte[] Trocar(byte[] a, byte[] r) {
        int n = BitConverter.ToInt32(r, 4), em = -1, vezes = 0;
        for (int i = 0; i + n <= a.Length; i++) { int k = 0; while (k < n && a[i + k] == r[8 + k]) k++; if (k == n) { vezes++; em = i; } }
        return vezes != 1 ? null : a.Take(em).Concat(r.Skip(8 + n)).Concat(a.Skip(em + n)).ToArray();
    }
    static bool Serve(string arq, byte[] r) { if (Texto(r)) return File.Exists(arq) && Trocar(File.ReadAllBytes(arq), r) != null; if (Encoding.ASCII.GetString(r, 0, 4) != "RMD1") throw new Exception("Remendo invalido"); return File.Exists(arq) && new FileInfo(arq).Length == BitConverter.ToInt64(r, 68) && SomaArq(arq) == Hex(r.Skip(4).Take(32).ToArray()); }
    static byte[] Remendar(byte[] a, byte[] r) {
        if (Texto(r)) return Trocar(a, r);
        int n = BitConverter.ToInt32(r, 76), p = 80; long de = 0;
        using (var m = new MemoryStream(a.Length + 4096)) {
            for (int i = 0; i < n; i++) {
                long o = BitConverter.ToInt64(r, p); int tira = BitConverter.ToInt32(r, p + 8), poe = BitConverter.ToInt32(r, p + 12); p += 16;
                if (o < de || tira < 0 || poe < 0 || o + tira > a.Length || p + poe > r.Length) throw new Exception("Remendo invalido");
                m.Write(a, (int)de, (int)(o - de)); m.Write(r, p, poe); p += poe; de = o + tira;
            }
            m.Write(a, (int)de, (int)(a.Length - de)); var f = m.ToArray();
            using (var h = SHA256.Create()) if (Hex(h.ComputeHash(f)) != Hex(r.Skip(36).Take(32).ToArray())) throw new Exception("O remendo do mapa nao conferiu");
            return f;
        }
    }
    static readonly string[] Ok = { ".uasset", ".uexp", ".ubulk", ".umap", ".ufont", ".locres", ".bnk", ".wem", ".mp4" };
    static string J(string a, string b) { return Path.Combine(a, b.Replace('/', Path.DirectorySeparatorChar)); }
    public static string Cont(string g) { return J(g, "SummerCamp/Content"); }
    // "@Config/DefaultEngine.ini" e o unico item fora da pasta Content
    const string Ini = "@Config/DefaultEngine.ini";
    static string Destino(string g, string rel) { return rel.Equals(Ini, StringComparison.OrdinalIgnoreCase) ? J(g, "SummerCamp/Config/DefaultEngine.ini") : J(Cont(g), rel); }
    static string Dados(string g) { return Path.Combine(g, "_F13Amigos"); }

    static List<Item> Carregar() {
        var l = new List<Item>(); var visto = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var k in Pacotes.Lista) using (var s = File.OpenRead(k.Zip)) using (var z = new ZipArchive(s))
            foreach (var e in z.Entries) {
                var p = e.FullName; if (p.EndsWith("/")) continue; if (p.EndsWith(Rem)) p = p.Substring(0, p.Length - Rem.Length);
                if (p.Contains("\\") || p.Contains(":") || p.StartsWith("/") || p.Split(new[] { '/' }).Contains("..")) throw new Exception("Pacote invalido: " + p);
                if (!Ok.Contains(Path.GetExtension(p).ToLower()) && !(p == Ini && e.FullName.EndsWith(Rem))) throw new Exception("Arquivo nao permitido: " + p);
                if (!visto.Add(p)) throw new Exception("Dois mods mexem em " + p);
                l.Add(new Item { Mod = k.Mod, Rel = p, Ent = e.FullName, De = k });
            }
        return l;
    }
    public static string Codigo() { return Pacotes.Codigo; }

    static bool EhJogo(string p) { return Directory.Exists(J(p, "SummerCamp/Content/Paks")); }
    public static string Resolver(string p) {
        try {
            if (string.IsNullOrWhiteSpace(p) || !Directory.Exists(p)) return null;
            // aceita a pasta de cima, a do jogo, ou qualquer uma de dentro dela
            for (var d = new DirectoryInfo(p); d != null; d = d.Parent) if (EhJogo(d.FullName)) return d.FullName;
            return Directory.GetDirectories(p).FirstOrDefault(EhJogo);
        } catch { return null; }
    }
    // Lembra a pasta escolhida na mao, para a proxima abertura atualizar sozinha
    static readonly string Lembrete = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Ribeira13", "pasta.txt");
    public static void Lembrar(string g) { try { Directory.CreateDirectory(Path.GetDirectoryName(Lembrete)); File.WriteAllText(Lembrete, g); } catch { } }
    public static string Achar() {
        var c = new List<string>();
        try { c.Add(File.ReadAllText(Lembrete)); } catch { }
        try {
            var steam = Registry.GetValue(@"HKEY_CURRENT_USER\Software\Valve\Steam", "SteamPath", null) as string;
            if (steam != null) {
                c.Add(Path.Combine(steam, @"steamapps\common\F13Game"));
                var v = Path.Combine(steam, @"steamapps\libraryfolders.vdf");
                if (File.Exists(v)) foreach (Match m in Regex.Matches(File.ReadAllText(v), "\"path\"\\s+\"([^\"]+)\"")) c.Add(Path.Combine(m.Groups[1].Value.Replace(@"\\", @"\"), @"steamapps\common\F13Game"));
            }
        } catch { }
        try { foreach (var d in DriveInfo.GetDrives()) if (d.DriveType == DriveType.Fixed && d.IsReady)
            foreach (var s in new[] { "Friday the 13th The Game", "F13Game", @"SteamLibrary\steamapps\common\F13Game", @"Games\Friday the 13th The Game" }) c.Add(Path.Combine(d.Name, s)); } catch { }
        return c.Select(Resolver).FirstOrDefault(x => x != null);
    }

    public static string Falta(string g) {
        foreach (var x in new[] { "SummerCamp/AssetRegistry.bin", "SummerCamp/Content/Maps/Lobby.umap", "SummerCamp/Config/DefaultEngine.ini", "Engine/Config/BaseEngine.ini" }) if (!File.Exists(J(g, x))) return x;
        return Directory.Exists(J(g, "Engine/Content")) ? null : "Engine/Content";
    }
    public static Estado Ler(string g) {
        var f = Path.Combine(Dados(g), "estado.json"); if (!File.Exists(f)) return null;
        return new JavaScriptSerializer { MaxJsonLength = int.MaxValue }.Deserialize<Estado>(File.ReadAllText(f, Encoding.UTF8));
    }
    static void Fechado() { if (Process.GetProcesses().Any(p => { try { return p.ProcessName.StartsWith("SummerCamp", StringComparison.OrdinalIgnoreCase); } catch { return false; } })) throw new Recado("Feche o jogo antes de continuar."); }
    // Lanca UnauthorizedAccessException se esta conta nao puder gravar na pasta do jogo
    public static void TestarEscrita(string g) { var t = Path.Combine(J(g, "SummerCamp/Content/Paks"), "_f13teste.tmp"); File.WriteAllText(t, ""); File.Delete(t); }

    public static bool Remover(string g) {
        Fechado(); var e = Ler(g); if (e == null) return false; TestarEscrita(g);
        foreach (var a in e.arquivos) {
            var d = Destino(g, a.rel);
            if (a.novo) { if (File.Exists(d)) File.Delete(d); }
            else File.Copy(J(Path.Combine(Dados(g), "backup"), a.rel), d, true);
        }
        if (e.pakRenomeado) { var pak = J(Cont(g), "Paks/SummerCamp-WindowsNoEditor.pak"); var org = Path.ChangeExtension(pak, ".org"); if (File.Exists(org) && !File.Exists(pak)) File.Move(org, pak); }
        Directory.Delete(Dados(g), true); return true;
    }
    public static void Instalar(string g, Action<int, string> prog) {
        Fechado(); var falta = Falta(g);
        if (falta != null) throw new Recado("Achei o jogo, mas ele ainda não foi desempacotado neste PC, e os mods só funcionam assim.\n\nFalta: " + falta + "\n\nNada foi alterado.");
        TestarEscrita(g); Pacotes.Baixar(prog); var Itens = Carregar(); Fechado(); prog(0, "Instalando...");
        var pak = J(Cont(g), "Paks/SummerCamp-WindowsNoEditor.pak"); var org = Path.ChangeExtension(pak, ".org");
        Remover(g);
        bool ren = File.Exists(pak); if (ren && File.Exists(org)) throw new Recado("A pasta Paks tem o arquivo .pak e o .org ao mesmo tempo. Deixe só o .pak e tente de novo.");
        // mapa diferente do esperado neste PC: fica como esta (os dois arquivos do mapa juntos) e o aviso aparece no fim
        Pulados.Clear(); var fora = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var k in Itens.Where(i => i.Remendo).GroupBy(i => i.De)) using (var s = File.OpenRead(k.Key.Zip)) using (var z = new ZipArchive(s))
            foreach (var i in k) if (!Serve(Destino(g, i.Rel), LerEntrada(z, i.Ent))) fora.Add(Path.ChangeExtension(i.Rel, null));
        Itens = Itens.Where(i => !i.Remendo || !fora.Contains(Path.ChangeExtension(i.Rel, null))).ToList(); Pulados.AddRange(fora.Select(Path.GetFileName));
        var e = new Estado { codigo = Codigo(), pakRenomeado = ren, arquivos = new List<Arq>() };
        foreach (var i in Itens) {
            var d = Destino(g, i.Rel); bool novo = !File.Exists(d);
            if (!novo) { var b = J(Path.Combine(Dados(g), "backup"), i.Rel); Directory.CreateDirectory(Path.GetDirectoryName(b)); File.Copy(d, b, true); }
            e.arquivos.Add(new Arq { rel = i.Rel, novo = novo, mod = i.Mod });
        }
        // Estado gravado ANTES de mexer no jogo: uma falha no meio ainda pode ser desfeita
        Directory.CreateDirectory(Dados(g)); File.WriteAllText(Path.Combine(Dados(g), "estado.json"), new JavaScriptSerializer { MaxJsonLength = int.MaxValue }.Serialize(e), new UTF8Encoding(false));
        try {
            int n = 0; foreach (var k in Itens.GroupBy(i => i.De)) using (var s = File.OpenRead(k.Key.Zip)) using (var z = new ZipArchive(s))
                foreach (var i in k) { var d = Destino(g, i.Rel); Directory.CreateDirectory(Path.GetDirectoryName(d)); if (i.Remendo) File.WriteAllBytes(d, Remendar(File.ReadAllBytes(d), LerEntrada(z, i.Ent)));
                    else using (var x = z.GetEntry(i.Ent).Open()) using (var o = File.Create(d)) x.CopyTo(o);
                    prog(++n * 100 / Itens.Count, "Instalando..."); }
            if (ren) File.Move(pak, org);
        } catch { Remover(g); throw; }
        Pacotes.Limpar();
    }
}

static class Atualizador {
#if TESTE
    const string Base = "http://127.0.0.1:8099/", Direto = "http://127.0.0.1:8098/versao.txt";
#else
    const string Base = "https://raw.githubusercontent.com/anthonyxnatan/f13-ribeira/main/", Direto = "https://api.github.com/repos/anthonyxnatan/f13-ribeira/contents/versao.txt";
#endif
    public class Info { public Version V; public string Arquivo, Sha; }
    class Web : WebClient { public int Ms; protected override WebRequest GetWebRequest(Uri u) { var q = base.GetWebRequest(u); q.Timeout = Ms; return q; } }
    static Web Novo(int ms) { ServicePointManager.SecurityProtocol |= (SecurityProtocolType)3072; /* TLS 1.2 */ return new Web { Ms = ms }; }
    // versao.txt: "1.2.0 F13-Amigos-1.2.0.exe SHA256". Devolve null se ja estiver na ultima
    // Le de dois lugares e fica com a maior: o raw guarda cache de 5 min; a API e mais fresca, mas limita consultas por hora
    public static Info Checar() {
        Info m = null; Exception erro = null;
        foreach (var u in new[] { Direto, Base + "versao.txt" }) try { var i = Ler(u); if (m == null || i.V > m.V) m = i; } catch (Exception x) { erro = x; }
        if (m == null) throw erro;
        return m.V > new Version(Versao.N) ? m : null;
    }
    static Info Ler(string url) {
        using (var w = Novo(6000)) {
            w.Headers[HttpRequestHeader.UserAgent] = "Ribeira13-Setup"; w.Headers[HttpRequestHeader.Accept] = "application/vnd.github.raw+json";
            var p = w.DownloadString(url).Trim().Split(new[] { ' ' });
            if (p.Length != 3 || !Regex.IsMatch(p[1], @"^[\w.\-]+\.exe$") || !Regex.IsMatch(p[2], "^[0-9A-Fa-f]{64}$")) throw new Exception("versao.txt invalido");
            return new Info { V = new Version(p[0]), Arquivo = p[1], Sha = p[2] };
        }
    }
    // Baixa, confere e troca o proprio .exe (o Windows deixa renomear um programa aberto)
    public static void Aplicar(Info i) {
        byte[] b; using (var w = Novo(120000)) b = w.DownloadData(Base + i.Arquivo);
        string sha; using (var h = SHA256.Create()) sha = BitConverter.ToString(h.ComputeHash(b)).Replace("-", "");
        if (!sha.Equals(i.Sha, StringComparison.OrdinalIgnoreCase)) throw new Exception("o arquivo baixado veio diferente do esperado");
        string eu = Application.ExecutablePath, novo = eu + ".novo", velho = eu + ".velho";
        File.WriteAllBytes(novo, b); if (File.Exists(velho)) File.Delete(velho);
        File.Move(eu, velho); try { File.Move(novo, eu); } catch { File.Move(velho, eu); throw; }
    }
    public static void Arquivo(string nome, string destino, Action<long> prog) {
        ServicePointManager.SecurityProtocol |= (SecurityProtocolType)3072; var q = (HttpWebRequest)WebRequest.Create(Base + nome); q.UserAgent = "Ribeira13-Setup"; q.Timeout = 20000; q.ReadWriteTimeout = 30000;
        using (var r = q.GetResponse()) using (var i = r.GetResponseStream()) using (var o = File.Create(destino)) { var b = new byte[131072]; long t = 0; int n; while ((n = i.Read(b, 0, b.Length)) > 0) { o.Write(b, 0, n); t += n; prog(t); } }
    }
    public static void Limpar() { for (int n = 0; n < 20; n++) try { File.Delete(Application.ExecutablePath + ".velho"); return; } catch { Thread.Sleep(250); } }
}

static class Cor {
    public static readonly Color Fundo = Color.FromArgb(9, 19, 27), Carta = Color.FromArgb(17, 34, 45), Linha = Color.FromArgb(38, 62, 74), Osso = Color.FromArgb(238, 226, 200),
        Fraco = Color.FromArgb(146, 166, 170), Lua = Color.FromArgb(240, 186, 104), LuaClara = Color.FromArgb(250, 208, 138), Brasa = Color.FromArgb(226, 74, 48);
    public static GraphicsPath Redondo(RectangleF r, float a) { var p = new GraphicsPath(); a *= 2; p.AddArc(r.X, r.Y, a, a, 180, 90); p.AddArc(r.Right - a, r.Y, a, a, 270, 90); p.AddArc(r.Right - a, r.Bottom - a, a, a, 0, 90); p.AddArc(r.X, r.Bottom - a, a, a, 90, 90); p.CloseFigure(); return p; }
}
class Capa : Control {
    readonly Image img; public Capa() { DoubleBuffered = true; img = Image.FromStream(Assembly.GetExecutingAssembly().GetManifestResourceStream("capa.jpg")); }
    protected override void OnPaint(PaintEventArgs e) { e.Graphics.InterpolationMode = InterpolationMode.HighQualityBicubic; e.Graphics.PixelOffsetMode = PixelOffsetMode.HighQuality; e.Graphics.DrawImage(img, ClientRectangle); }
}
class Botao : Button {
    public bool Cheio; bool em;
    public Botao() { SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer, true); Cursor = Cursors.Hand; }
    protected override void OnMouseEnter(EventArgs e) { em = true; Invalidate(); base.OnMouseEnter(e); }
    protected override void OnMouseLeave(EventArgs e) { em = false; Invalidate(); base.OnMouseLeave(e); }
    protected override void OnPaint(PaintEventArgs e) {
        var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias; g.Clear(Cor.Fundo); var r = new RectangleF(1, 1, Width - 3, Height - 3); Color t;
        using (var p = Cor.Redondo(r, Math.Min(8, Height / 5f))) {
            if (Cheio) { var c = !Enabled ? Cor.Carta : em ? Cor.LuaClara : Cor.Lua; t = Enabled ? Color.FromArgb(24, 20, 12) : Cor.Fraco; using (var b = new SolidBrush(c)) g.FillPath(b, p); }
            else { t = !Enabled ? Color.FromArgb(74, 94, 102) : em ? Cor.LuaClara : Cor.Osso; using (var n = new Pen(Enabled && em ? Cor.Lua : Cor.Linha)) g.DrawPath(n, p); }
            if (Focused && ShowFocusCues) using (var n = new Pen(Cor.Osso, 2)) g.DrawPath(n, p);
        }
        TextRenderer.DrawText(g, Text, Font, ClientRectangle, t, TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.SingleLine);
    }
}
class Barra : Control { int v; public int Value { get { return v; } set { v = value; Invalidate(); } } public Barra() { DoubleBuffered = true; }
    protected override void OnPaint(PaintEventArgs e) { e.Graphics.Clear(Cor.Linha); using (var b = new SolidBrush(Cor.Lua)) e.Graphics.FillRectangle(b, 0, 0, Width * v / 100f, Height); } }

class Janela : Form {
    [System.Runtime.InteropServices.DllImport("dwmapi.dll")] static extern int DwmSetWindowAttribute(IntPtr h, int a, ref int v, int s);
    Label st, sub, pasta, lv; Botao bIns, bRem, bProc; Barra bar = new Barra(); bool ocupado, checar; string auto;
    Label L(string t, int x, int y, int w, int h, float f, Color c, FontStyle s = FontStyle.Regular) { var l = new Label { Text = t, ForeColor = c, Font = new Font("Segoe UI", f, s), UseMnemonic = false }; l.SetBounds(x, y, w, h); Controls.Add(l); return l; }
    Botao B(string t, int x, int y, int w, int h, float f, bool cheio, EventHandler e) { var b = new Botao { Text = t, Cheio = cheio, Font = new Font("Segoe UI", f, cheio ? FontStyle.Bold : FontStyle.Regular) }; b.SetBounds(x, y, w, h); b.Click += e; Controls.Add(b); return b; }
    public Janela(string jogo, string acao, bool checarNova) {
        auto = acao; checar = checarNova; SuspendLayout(); AutoScaleDimensions = new SizeF(96, 96); AutoScaleMode = AutoScaleMode.Dpi;
        Text = "Ribeira 13"; ClientSize = new Size(820, 432); BackColor = Cor.Fundo; FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen;
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        var capa = new Capa(); capa.SetBounds(0, 0, 820, 230); Controls.Add(capa);
        pasta = L("", 20, 248, 640, 24, 9.5f, Cor.Fraco); pasta.AutoEllipsis = true; pasta.TextAlign = ContentAlignment.MiddleLeft;
        bProc = B("Trocar pasta", 680, 246, 120, 28, 9.5f, false, (s, e) => Procurar());
        st = L("", 18, 290, 500, 34, 15, Cor.Osso, FontStyle.Bold); sub = L("", 20, 326, 490, 46, 10, Cor.Fraco);
        bIns = B("Instalar", 540, 290, 260, 56, 14, true, (s, e) => Rodar("instalar")); bRem = B("Desfazer mods", 540, 354, 260, 32, 9.5f, false, (s, e) => Rodar("remover"));
        bar.SetBounds(20, 382, 490, 4); bar.Visible = false; Controls.Add(bar);
        lv = L("Versão " + Versao.N, 20, 402, 780, 20, 8.5f, Cor.Fraco); AcceptButton = bIns; ResumeLayout(false);
        Jogo = jogo ?? Motor.Achar() ?? ""; Atualizar();
        Shown += (s, e) => { bIns.Focus(); if (checar) Buscar(); else Pronto(""); };
        FormClosing += (s, e) => { if (ocupado) e.Cancel = true; };
    }
    string jg = ""; string Jogo { get { return jg; } set { jg = value; pasta.Text = value == "" ? "Pasta do jogo não encontrada" : value; } }
    protected override void OnHandleCreated(EventArgs e) { base.OnHandleCreated(e); try { int v = 1; if (DwmSetWindowAttribute(Handle, 20, ref v, 4) != 0) DwmSetWindowAttribute(Handle, 19, ref v, 4); } catch { } }   // barra de titulo escura
    void Aviso(string m) { MessageBox.Show(this, m, "Ribeira 13", MessageBoxButtons.OK, MessageBoxIcon.Warning); }
    void Buscar() {
        ocupado = true; Atualizar(); st.Text = "Procurando atualização..."; sub.Text = "";
        new Thread(() => {
            string nota = " (é a mais nova)"; bool trocou = false; Version alvo = null;
            try {
                var i = Atualizador.Checar();
                if (i != null) { alvo = i.V; BeginInvoke((Action)(() => { st.Text = "Baixando a versão " + i.V + "..."; })); Atualizador.Aplicar(i); trocou = true; }
            }
            catch (UnauthorizedAccessException) { nota = " (tem versão nova: mova o Setup para a Área de Trabalho e abra de novo)"; }
            catch (Exception) { nota = alvo == null ? " (não consegui procurar atualização, usando a deste PC)" : " (não consegui baixar a " + alvo + ", tente abrir de novo depois)"; }
            BeginInvoke((Action)(() => {
                ocupado = false;
                if (trocou) { Process.Start(new ProcessStartInfo(Application.ExecutablePath, "--atualizado \"" + Jogo + "\"") { UseShellExecute = false }); Close(); return; }
                Pronto(nota);
            }));
        }) { IsBackground = true }.Start();
    }
    void Pronto(string nota) {
        lv.Text = "Versão " + Versao.N + nota; Atualizar(); var a = auto; auto = null;
        // Quem ja tinha os mods recebe os novos sem precisar clicar
        if (a == null && Jogo != "") try { var e = Motor.Ler(Jogo); if (e != null && e.codigo != Motor.Codigo()) a = "instalar"; } catch { }
        if (a != null) Rodar(a);
    }
    void Procurar() {
        using (var d = new FolderBrowserDialog { Description = "Escolha a pasta do Friday the 13th: The Game" }) {
            if (d.ShowDialog(this) != DialogResult.OK) return; var r = Motor.Resolver(d.SelectedPath);
            if (r == null) { Aviso("Não achei o jogo nessa pasta. Escolha a pasta que tem \"SummerCamp\" dentro."); return; }
            Jogo = r; Motor.Lembrar(r); Atualizar();
        }
    }
    void Atualizar() {
        var g = Jogo; bIns.Enabled = g != "" && !ocupado; bProc.Enabled = !ocupado; bRem.Enabled = false; bIns.Text = "Instalar";
        if (g == "") { st.Text = "Não achei o jogo sozinho"; sub.Text = "Clique em Trocar pasta e escolha onde ele está."; return; }
        Estado e = null; try { e = Motor.Ler(g); } catch { }
        if (e == null) { var f = Motor.Falta(g); st.Text = f == null ? "Pronto para instalar" : "O jogo precisa ser desempacotado antes"; sub.Text = f == null ? "Vai baixar os personagens na primeira vez.\nOs arquivos originais ficam guardados." : "Os mods só funcionam com o jogo desempacotado. Falta: " + f; bIns.Enabled = f == null && !ocupado; return; }
        bRem.Enabled = !ocupado; bool igual = e.codigo == Motor.Codigo();
        st.Text = igual ? "Tudo pronto, pode abrir o jogo" : "Tem mods de outra versão instalados";
        sub.Text = igual ? "Código do pacote: " + e.codigo + "\nConfira se é igual no PC dos seus amigos." : "Clique em Atualizar para usar os deste pacote.";
        bIns.Text = igual ? "Instalar de novo" : "Atualizar";
    }
    void Rodar(string a) {
        if (ocupado || Jogo == "") return; var g = Jogo; ocupado = true; Atualizar(); bar.Value = 0; bar.Visible = true; st.Text = a == "instalar" ? "Instalando..." : "Desfazendo..."; sub.Text = "";
        new Thread(() => {
            Exception erro = null;
            try { if (a == "instalar") { Motor.Lembrar(g); int up = -1; string ut = null; Motor.Instalar(g, (p, tx) => { if (p == up && tx == ut) return; up = p; ut = tx; BeginInvoke((Action)(() => { bar.Value = p; if (tx.StartsWith("Baixando")) { st.Text = "Baixando os personagens..."; sub.Text = tx.Substring(9); } else { st.Text = tx; sub.Text = ""; } })); }); } else Motor.Remover(g); } catch (Exception x) { erro = x; }
            BeginInvoke((Action)(() => {
                ocupado = false; bar.Visible = false; Atualizar();
                if (erro == null) { if (a == "instalar") {
                    var mapas = Motor.Pulados.Where(x => x != "DefaultEngine").ToList();
                    if (mapas.Count > 0) Aviso("Os mods foram instalados, mas alguns mapas deste PC são de outra versão do jogo e ficaram como estavam:\n\n" + string.Join(", ", mapas) + "\n\nNesses mapas não escolha o Habo Man, porque a partida não começa.");
                    if (mapas.Count < Motor.Pulados.Count) Aviso("Os mods foram instalados, mas os bots da partida privada não puderam ser ligados: o arquivo de configuração deste PC (DefaultEngine.ini) é diferente do esperado.\n\nO resto funciona normalmente."); } return; }
                if (erro is UnauthorizedAccessException && !Program.Elevado) { if (Program.Elevar(a, g)) { Close(); return; } }
                Aviso(erro is Recado ? erro.Message : "Não deu certo: " + erro.Message);
            }));
        }) { IsBackground = true }.Start();
    }
}

static class Program {
    public static bool Elevado;
    // So pede administrador quando a pasta do jogo realmente exige
    public static bool Elevar(string a, string g) { try { Process.Start(new ProcessStartInfo(Application.ExecutablePath, "--elevado " + a + " \"" + g + "\"") { Verb = "runas", UseShellExecute = true }); return true; } catch { return false; } }
    [STAThread] static int Main(string[] v) {
        try { return Iniciar(v); }
        catch (Exception x) { MessageBox.Show("O instalador não conseguiu abrir. Mande um print disto:\n\n" + x, "Ribeira 13", MessageBoxButtons.OK, MessageBoxIcon.Error); return 1; }
    }
    [System.Runtime.CompilerServices.MethodImpl(System.Runtime.CompilerServices.MethodImplOptions.NoInlining)] static int Iniciar(string[] v) {
        if (v.Length == 3 && v[0] == "--teste") {
            var g = Motor.Resolver(v[2]);
            try { if (v[1] == "instalar") Motor.Instalar(g, (p, tx) => { }); else Console.WriteLine("removeu: " + Motor.Remover(g)); if (Motor.Pulados.Count > 0) Console.WriteLine("pulados: " + string.Join(", ", Motor.Pulados)); var e = Motor.Ler(g); Console.WriteLine(e == null ? "sem mods" : e.codigo); return 0; }
            catch (Exception x) { Console.WriteLine("ERRO " + x.Message); return 1; }
        }
        Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false);
        string jogo = null, acao = null; bool checar = v.Length == 0;
        if (v.Length == 2 && v[0] == "--atualizado") { jogo = Motor.Resolver(v[1]); new Thread(Atualizador.Limpar) { IsBackground = true }.Start(); }
        if (v.Length == 3 && v[0] == "--elevado") { Elevado = true; acao = v[1] == "remover" ? "remover" : "instalar"; jogo = Motor.Resolver(v[2]); }
        Application.Run(new Janela(jogo, acao, checar)); return 0;
    }
}
