using System; using System.Collections.Generic; using System.Diagnostics; using System.Drawing; using System.Drawing.Drawing2D; using System.IO; using System.IO.Compression;
using System.Linq; using System.Reflection; using System.Security.Cryptography; using System.Text; using System.Text.RegularExpressions;
using System.Net; using System.Threading; using System.Web.Script.Serialization; using System.Windows.Forms; using Microsoft.Win32;
[assembly: AssemblyTitle("Ribeira 13 - Instalador de mods")] [assembly: AssemblyProduct("Ribeira 13")] [assembly: AssemblyVersion(Versao.N)]

class Recado : Exception { public Recado(string m) : base(m) {} }
public class Arq { public string rel { get; set; } public bool novo { get; set; } public string mod { get; set; } }
public class Estado { public string codigo { get; set; } public bool pakRenomeado { get; set; } public List<Arq> arquivos { get; set; } }

// A pasta de backup continua "_F13Amigos" (nome antigo) para reconhecer quem ja tinha instalado.
// Mods embutidos no proprio .exe (recurso mods.zip): "Nome do mod/Content/caminho/arquivo"
class Item { public string Rel, Mod; public byte[] Dados; }

static class Motor {
    static readonly string[] Ok = { ".uasset", ".uexp", ".ubulk", ".umap", ".ufont", ".locres", ".bnk", ".wem", ".mp4" };
    public static List<Item> Itens = Carregar();
    static string J(string a, string b) { return Path.Combine(a, b.Replace('/', Path.DirectorySeparatorChar)); }
    public static string Cont(string g) { return J(g, "SummerCamp/Content"); }
    static string Dados(string g) { return Path.Combine(g, "_F13Amigos"); }

    static List<Item> Carregar() {
        var l = new List<Item>(); var visto = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream("mods.zip")) using (var z = new ZipArchive(s))
            foreach (var e in z.Entries) {
                if (e.FullName.EndsWith("/")) continue;
                var p = e.FullName.Split(new[] { '/' }, 3);
                if (p.Length < 3 || p[1] != "Content" || p[2].Split(new[] { '/' }).Contains("..")) throw new Exception("Pacote invalido: " + e.FullName);
                if (!Ok.Contains(Path.GetExtension(p[2]).ToLower())) throw new Exception("Arquivo nao permitido: " + e.FullName);
                if (!visto.Add(p[2])) throw new Exception("Dois mods mexem em " + p[2]);
                using (var i = e.Open()) using (var m = new MemoryStream()) { i.CopyTo(m); l.Add(new Item { Mod = p[0], Rel = p[2], Dados = m.ToArray() }); }
            }
        return l;
    }
    public static List<Ficha> Fichas() { using (var r = new StreamReader(Assembly.GetExecutingAssembly().GetManifestResourceStream("pacote.json"), Encoding.UTF8)) return new JavaScriptSerializer().Deserialize<List<Ficha>>(r.ReadToEnd()); }
    static string Hex(byte[] b) { return BitConverter.ToString(b).Replace("-", ""); }
    public static string Codigo() {
        using (var h = SHA256.Create()) {
            var t = Itens.OrderBy(i => i.Rel.ToLowerInvariant(), StringComparer.Ordinal).Select(i => i.Rel.ToLowerInvariant() + " " + Hex(h.ComputeHash(i.Dados))).ToArray();
            return Hex(h.ComputeHash(Encoding.UTF8.GetBytes(string.Join("\n", t)))).Substring(0, 8);
        }
    }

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
            var d = J(Cont(g), a.rel);
            if (a.novo) { if (File.Exists(d)) File.Delete(d); }
            else File.Copy(J(Path.Combine(Dados(g), "backup"), a.rel), d, true);
        }
        if (e.pakRenomeado) { var pak = J(Cont(g), "Paks/SummerCamp-WindowsNoEditor.pak"); var org = Path.ChangeExtension(pak, ".org"); if (File.Exists(org) && !File.Exists(pak)) File.Move(org, pak); }
        Directory.Delete(Dados(g), true); return true;
    }
    public static void Instalar(string g, Action<int> prog) {
        Fechado(); var falta = Falta(g);
        if (falta != null) throw new Recado("Achei o jogo, mas ele ainda não foi desempacotado neste PC, e os mods só funcionam assim.\n\nFalta: " + falta + "\n\nNada foi alterado.");
        TestarEscrita(g);
        var pak = J(Cont(g), "Paks/SummerCamp-WindowsNoEditor.pak"); var org = Path.ChangeExtension(pak, ".org");
        Remover(g);
        bool ren = File.Exists(pak); if (ren && File.Exists(org)) throw new Recado("A pasta Paks tem o arquivo .pak e o .org ao mesmo tempo. Deixe só o .pak e tente de novo.");
        var e = new Estado { codigo = Codigo(), pakRenomeado = ren, arquivos = new List<Arq>() };
        foreach (var i in Itens) {
            var d = J(Cont(g), i.Rel); bool novo = !File.Exists(d);
            if (!novo) { var b = J(Path.Combine(Dados(g), "backup"), i.Rel); Directory.CreateDirectory(Path.GetDirectoryName(b)); File.Copy(d, b, true); }
            e.arquivos.Add(new Arq { rel = i.Rel, novo = novo, mod = i.Mod });
        }
        // Estado gravado ANTES de mexer no jogo: uma falha no meio ainda pode ser desfeita
        Directory.CreateDirectory(Dados(g)); File.WriteAllText(Path.Combine(Dados(g), "estado.json"), new JavaScriptSerializer { MaxJsonLength = int.MaxValue }.Serialize(e), new UTF8Encoding(false));
        try {
            int n = 0; foreach (var i in Itens) { var d = J(Cont(g), i.Rel); Directory.CreateDirectory(Path.GetDirectoryName(d)); File.WriteAllBytes(d, i.Dados); prog(++n * 100 / Itens.Count); }
            if (ren) File.Move(pak, org);
        } catch { Remover(g); throw; }
    }
}

static class Atualizador {
#if TESTE
    const string Base = "http://127.0.0.1:8099/";
#else
    const string Base = "https://raw.githubusercontent.com/anthonyxnatan/f13-ribeira/main/";
#endif
    public class Info { public Version V; public string Arquivo, Sha; }
    class Web : WebClient { public int Ms; protected override WebRequest GetWebRequest(Uri u) { var q = base.GetWebRequest(u); q.Timeout = Ms; return q; } }
    static Web Novo(int ms) { ServicePointManager.SecurityProtocol |= (SecurityProtocolType)3072; /* TLS 1.2 */ return new Web { Ms = ms }; }
    // versao.txt: "1.2.0 F13-Amigos-1.2.0.exe SHA256". Devolve null se ja estiver na ultima
    public static Info Checar() {
        using (var w = Novo(8000)) {
            var p = w.DownloadString(Base + "versao.txt?t=" + DateTime.UtcNow.Ticks).Trim().Split(new[] { ' ' });
            if (p.Length != 3 || !Regex.IsMatch(p[1], @"^[\w.\-]+\.exe$") || !Regex.IsMatch(p[2], "^[0-9A-Fa-f]{64}$")) throw new Exception("versao.txt invalido");
            var v = new Version(p[0]); return v > new Version(Versao.N) ? new Info { V = v, Arquivo = p[1], Sha = p[2] } : null;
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
    public static void Limpar() { for (int n = 0; n < 20; n++) try { File.Delete(Application.ExecutablePath + ".velho"); return; } catch { Thread.Sleep(250); } }
}

public class Ficha { public string nome { get; set; } public string papel { get; set; } public string lugar { get; set; } public Dictionary<string, int> atributos { get; set; } }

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
class Carta : Control {
    readonly Ficha f; public Carta(Ficha x) { f = x; DoubleBuffered = true; Font = new Font("Segoe UI", 9f); AccessibleName = f.nome + ", no lugar de " + f.lugar; }
    protected override void OnPaint(PaintEventArgs e) {
        var g = e.Graphics; float k = Width / 148f; g.SmoothingMode = SmoothingMode.AntiAlias; g.Clear(Cor.Fundo);
        using (var p = Cor.Redondo(new RectangleF(0, 0, Width - 1, Height - 1), 8 * k)) using (var b = new SolidBrush(Cor.Carta)) g.FillPath(b, p);
        Action<string, Font, float, float, Color, TextFormatFlags> T = (s, ft, y, h, c, fl) => TextRenderer.DrawText(g, s, ft, new Rectangle((int)(10 * k), (int)(y * k), Width - (int)(20 * k), (int)(h * k)), c, fl | TextFormatFlags.EndEllipsis | TextFormatFlags.NoPadding | TextFormatFlags.SingleLine);
        using (var n = new Font("Segoe UI", 10.5f, FontStyle.Bold)) T(f.nome, n, 10, 20, Cor.Osso, TextFormatFlags.Left);
        T("no lugar de " + f.lugar, Font, 30, 17, Cor.Fraco, TextFormatFlags.Left);
        float yy = 56; foreach (var a in f.atributos.OrderByDescending(x => x.Value).Take(2)) {   // os dois pontos fortes
            T(a.Key, Font, yy, 16, Cor.Osso, TextFormatFlags.Left); T(a.Value.ToString(), Font, yy, 16, Cor.Lua, TextFormatFlags.Right);
            using (var b = new SolidBrush(Cor.Linha)) g.FillRectangle(b, 10 * k, (yy + 18) * k, 128 * k, 3 * k); using (var b = new SolidBrush(Cor.Lua)) g.FillRectangle(b, 10 * k, (yy + 18) * k, 12.8f * k * a.Value, 3 * k); yy += 28;
        }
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
        Text = "Ribeira 13"; ClientSize = new Size(820, 556); BackColor = Cor.Fundo; FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen;
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        var capa = new Capa(); capa.SetBounds(0, 0, 820, 230); Controls.Add(capa);
        var fichas = Motor.Fichas(); var cartas = new Panel { AutoScroll = fichas.Count > 5, BackColor = Cor.Fundo }; cartas.SetBounds(20, 232, 780, fichas.Count > 5 ? 136 : 118);
        for (int i = 0; i < fichas.Count; i++) { var c = new Carta(fichas[i]); c.SetBounds(i * 158, 0, 148, 116); cartas.Controls.Add(c); } Controls.Add(cartas);
        pasta = L("", 20, 372, 640, 24, 9.5f, Cor.Fraco); pasta.AutoEllipsis = true; pasta.TextAlign = ContentAlignment.MiddleLeft;
        bProc = B("Trocar pasta", 680, 370, 120, 28, 9.5f, false, (s, e) => Procurar());
        st = L("", 18, 414, 500, 34, 15, Cor.Osso, FontStyle.Bold); sub = L("", 20, 450, 490, 46, 10, Cor.Fraco);
        bIns = B("Instalar", 540, 414, 260, 56, 14, true, (s, e) => Rodar("instalar")); bRem = B("Desfazer mods", 540, 478, 260, 32, 9.5f, false, (s, e) => Rodar("remover"));
        bar.SetBounds(20, 506, 490, 4); bar.Visible = false; Controls.Add(bar);
        lv = L("Versão " + Versao.N, 20, 526, 780, 20, 8.5f, Cor.Fraco); AcceptButton = bIns; ResumeLayout(false);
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
        if (e == null) { var f = Motor.Falta(g); st.Text = f == null ? "Pronto para instalar" : "O jogo precisa ser desempacotado antes"; sub.Text = f == null ? "Os arquivos originais ficam guardados." : "Os mods só funcionam com o jogo desempacotado. Falta: " + f; bIns.Enabled = f == null && !ocupado; return; }
        bRem.Enabled = !ocupado; bool igual = e.codigo == Motor.Codigo();
        st.Text = igual ? "Tudo pronto, pode abrir o jogo" : "Tem mods de outra versão instalados";
        sub.Text = igual ? "Código do pacote: " + e.codigo + "\nConfira se é igual no PC dos seus amigos." : "Clique em Atualizar para usar os deste pacote.";
        bIns.Text = igual ? "Instalar de novo" : "Atualizar";
    }
    void Rodar(string a) {
        if (ocupado || Jogo == "") return; var g = Jogo; ocupado = true; Atualizar(); bar.Value = 0; bar.Visible = true; st.Text = a == "instalar" ? "Instalando..." : "Desfazendo..."; sub.Text = "";
        new Thread(() => {
            Exception erro = null;
            try { if (a == "instalar") { Motor.Lembrar(g); Motor.Instalar(g, p => BeginInvoke((Action)(() => bar.Value = p))); } else Motor.Remover(g); } catch (Exception x) { erro = x; }
            BeginInvoke((Action)(() => {
                ocupado = false; bar.Visible = false; Atualizar(); if (erro == null) return;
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
            try { if (v[1] == "instalar") Motor.Instalar(g, p => { }); else Console.WriteLine("removeu: " + Motor.Remover(g)); var e = Motor.Ler(g); Console.WriteLine(e == null ? "sem mods" : e.codigo); return 0; }
            catch (Exception x) { Console.WriteLine("ERRO " + x.Message); return 1; }
        }
        Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false);
        string jogo = null, acao = null; bool checar = v.Length == 0;
        if (v.Length == 2 && v[0] == "--atualizado") { jogo = Motor.Resolver(v[1]); new Thread(Atualizador.Limpar) { IsBackground = true }.Start(); }
        if (v.Length == 3 && v[0] == "--elevado") { Elevado = true; acao = v[1] == "remover" ? "remover" : "instalar"; jogo = Motor.Resolver(v[2]); }
        Application.Run(new Janela(jogo, acao, checar)); return 0;
    }
}
