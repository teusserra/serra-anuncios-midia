#!/usr/bin/env python3
"""Motor v5 dos anúncios únicos (desde 07/12/2026) — linha "alto padrão" aprovada pelo Mateus.
Uso: python3 render_v5.py versoes.json pasta_saida [ids...]
Gera <id>-feed.jpg (1080x1350) e <id>-stories.jpg (1080x1920) por versão.
Regras embutidas: termos vedados (lista do render_anuncio.py) + bloqueio de chamamento; stories com área de
segurança Meta 9:16 (topo 270, base 672, laterais 65); nunca a foto da Rita; foto do Mateus em kit-serra."""
import html, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_anuncio as m

KIT = Path("/home/claude/kit-serra")
FOTO = (KIT / "fotos/mateus/010A3196-anuncio.jpg").as_uri()
W, H = 1080, 1350

def _fontes():
    out = []
    for nome, alvo in [("Newsreader", "Newsreader["), ("NewsreaderI", "Newsreader-Italic"), ("Inter", "Inter")]:
        for p in (KIT / "fontes").glob("*.ttf"):
            if p.name.startswith(alvo):
                out.append(f"@font-face{{font-family:'{nome}';src:url('{p.as_uri()}');font-weight:100 900}}")
    return "\n".join(out)

def _shot(doc, saida):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    tmp = Path("/tmp/v5.html"); tmp.write_text(doc, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(400); pg.screenshot(path="/tmp/v5.png"); b.close()
    Image.open("/tmp/v5.png").convert("RGB").resize((W, H), Image.LANCZOS).save(saida, "JPEG", quality=90, optimize=True, progressive=True)
    print("gerado:", saida)

class _V2:  # compatibilidade com o código de estilos
    fontes = staticmethod(_fontes); shot = staticmethod(_shot); m = m
v2 = _V2()
C = {"verde": "#829173", "musgo": "#5f694e", "dourado": "#c2a066", "carvao": "#333236", "creme": "#f3ebe4",
     "noite": "#1f2420", "musgo_escuro": "#2c3428"}
FORMATOS = {"feed": dict(W=1080, H=1350, top=84, base=58, lado=84),
            "stories": dict(W=1080, H=1920, top=290, base=690, lado=84)}
CHAMAMENTO = ["envie", "mande", "manda ", "fale com", "fala com", "chame", "chama no", "converse", "a gente analisa",
              "a gente faz", "a gente explica", "analisamos", "clique", "me chama", "entre em contato", "agende"]

def e(s): return html.escape(str(s or ""))
def rich(s): return re.sub(r"\*(.+?)\*", r'<em>\1</em>', e(s)).replace("\n", "<br>")

def css(F, fundo, txt, acento):
    return f"""{v2.fontes()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{F['W']}px;height:{F['H']}px;overflow:hidden;background:{fundo};color:{txt};-webkit-font-smoothing:antialiased}}
.h{{font-family:'Newsreader';font-weight:500;letter-spacing:-.022em;line-height:1.04}}
.h em{{font-family:'NewsreaderI';font-style:italic;font-weight:500;color:{acento}}}
.kick{{font-family:Inter;font-weight:600;font-size:18px;letter-spacing:.32em;text-transform:uppercase;color:{acento}}}
.sub{{font-family:Inter;font-weight:400;font-size:30px;line-height:1.38;opacity:.86}}
.sub em{{font-style:normal;font-weight:600;color:{acento}}}
"""

def coluna(F, v, txt, acento, fs):
    """Kicker + título + sub + assinatura, ancorados na base segura."""
    return f"""
    <div style="position:absolute;left:{F['lado']}px;right:{F['lado']}px;bottom:{F['base']}px;color:{txt};display:flex;flex-direction:column">
      <div class="kick" style="margin-bottom:24px">{e(v['kicker'])}</div>
      <div class="h" style="font-size:{fs if F['H']==1350 else fs-6}px">{rich(v['titulo'])}</div>
      <div class="sub" style="margin-top:22px">{rich(v.get('sub',''))}</div>
      <div style="width:64px;height:2px;background:{acento};margin:{44 if F['H']==1350 else 36}px 0 22px"></div>
      <div style="display:flex;justify-content:space-between;align-items:flex-end">
        <div><div style="font-family:Newsreader;font-weight:500;font-size:32px">Mateus Serra</div>
          <div style="font-family:Inter;font-weight:500;font-size:16px;letter-spacing:.22em;text-transform:uppercase;opacity:.75;margin-top:6px">Advogado · OAB/AP 6612</div></div>
        <div style="font-family:Inter;font-weight:600;font-size:15px;letter-spacing:.28em;text-transform:uppercase;opacity:.7;text-align:right">
          Serra Montenegro<br><span style="opacity:.75;font-weight:500">Advocacia</span></div>
      </div>
      <div style="font-family:Inter;font-size:14px;opacity:.5;margin-top:16px">Conteúdo informativo. Cada contrato exige análise própria.</div>
    </div>"""

def doc(F, fundo, txt, acento, corpo):
    grao = (f'<svg style="position:absolute;inset:0;pointer-events:none;mix-blend-mode:overlay;opacity:.16;z-index:60" width="{F["W"]}" height="{F["H"]}">'
            f'<filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="9"/></filter>'
            f'<rect width="100%" height="100%" filter="url(#gr)"/></svg>')
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css(F, fundo, txt, acento)}</style></head><body>{corpo}{grao}</body></html>'

def pal(v, padrao):
    return v.get("paleta", padrao)

# ---------- Retrato escuro (com rosto) ----------
def retrato(v, F, fmt):
    p = pal(v, {"fundo": C["noite"], "txt": C["creme"], "acento": C["dourado"]})
    st = fmt == "stories"
    alt, img_h, img_top = (1240, 1300, 40) if st else (860, 960, -30)
    return doc(F, p["fundo"], p["txt"], p["acento"], f"""
    <div style="position:absolute;top:0;left:0;width:1080px;height:{alt}px;overflow:hidden">
      <img src="{FOTO}" style="position:absolute;height:{img_h}px;left:{-150 if not st else -435}px;top:{img_top}px;filter:contrast(1.08) saturate(.9) brightness(.92)">
      <div style="position:absolute;inset:0;background:linear-gradient(to bottom, {p['fundo']} 0%, rgba(0,0,0,0) {14 if st else 0}%, rgba(0,0,0,0) {38 if st else 45}%, {p['fundo']} {60 if st else 98}%)"></div>
      <div style="position:absolute;inset:0;background:linear-gradient(to right, {p['fundo']} 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 78%, {p['fundo']}cc 100%)"></div>
      <div style="position:absolute;inset:0;background:{p['fundo']};mix-blend-mode:color;opacity:.35"></div>
    </div>
    {coluna(F, v, p['txt'], p['acento'], v.get('fs', 78))}""")

# ---------- Editorial claro (com rosto) ----------
def editorial(v, F, fmt):
    st = fmt == "stories"
    t0 = F["top"] if not st else 150
    fh = 600 if not st else 520
    return doc(F, C["creme"], C["carvao"], C["musgo"], f"""
    <div style="position:absolute;left:84px;top:{t0}px;width:500px;height:{fh}px;overflow:hidden;z-index:1">
      <img src="{FOTO}" style="position:absolute;height:{fh+60}px;left:-{int((fh+60)*1.5*.5-250)}px;top:-10px;filter:contrast(1.06) saturate(.95)">
    </div>
    <div style="position:absolute;left:106px;top:{t0+22}px;width:500px;height:{fh}px;border:2px solid {C['dourado']};z-index:0"></div>
    <div style="position:absolute;left:640px;top:{t0+20}px;right:84px">
      <div class="kick" style="color:{C['dourado']};line-height:1.7">{e(v.get('kicker_num', v['kicker']))}</div>
      <div style="font-family:Newsreader;font-weight:500;font-size:{v.get('fs_num',210)}px;line-height:.9;color:{C['musgo']};margin-top:26px;letter-spacing:-.04em">{e(v.get('num',''))}</div>
      <div style="font-family:Inter;font-size:22px;line-height:1.4;color:{C['carvao']};opacity:.75;margin-top:16px">{e(v.get('legenda_num',''))}</div>
    </div>
    {coluna(F, v, C['carvao'], C['musgo'], v.get('fs', 80))}""").replace(f".kick{{font-family:Inter;font-weight:600;font-size:18px;letter-spacing:.32em;text-transform:uppercase;color:{C['musgo']}}}",
        f".kick{{font-family:Inter;font-weight:600;font-size:18px;letter-spacing:.32em;text-transform:uppercase;color:{C['dourado']}}}")

# ---------- Cláusula (sem rosto) ----------
def clausula(v, F, fmt):
    p = pal(v, {"fundo": C["musgo_escuro"], "txt": C["creme"], "acento": C["dourado"]})
    linha = lambda w, o=.16: f'<div style="height:14px;width:{w}%;background:rgba(51,50,54,{o});border-radius:3px;margin-top:16px"></div>'
    top = 90 if fmt == "feed" else 120
    return doc(F, p["fundo"], p["txt"], p["acento"], f"""
    <div style="position:absolute;left:150px;top:{top}px;width:780px;height:560px;background:#f7f2ea;transform:rotate(-2deg);
         box-shadow:0 40px 80px rgba(0,0,0,.45);padding:52px 64px;overflow:hidden">
      <div style="font-family:Inter;font-weight:700;font-size:15px;letter-spacing:.3em;color:rgba(51,50,54,.5)">CONTRATO · PLANO DE SAÚDE</div>
      <div style="font-family:Newsreader;font-weight:600;font-size:34px;color:{C['carvao']};margin-top:24px">{e(v['clausula'])}</div>
      {linha(96)}{linha(88)}{linha(92)}
      <div style="position:relative;margin-top:16px;height:14px;width:80%;background:rgba(51,50,54,.25);border-radius:3px">
        <div style="position:absolute;left:-12px;right:-12px;top:-11px;bottom:-11px;background:rgba(194,160,102,.42)"></div></div>
      {linha(90)}{linha(70)}{linha(94)}{linha(60)}
      <div style="position:absolute;right:56px;bottom:46px;width:150px;height:150px;border-radius:50%;border:3px solid {C['dourado']};
           display:flex;align-items:center;justify-content:center;transform:rotate(-12deg)">
        <div style="width:126px;height:126px;border-radius:50%;border:1.5px solid {C['dourado']};display:flex;align-items:center;justify-content:center;
             font-family:Inter;font-weight:700;font-size:15px;letter-spacing:.14em;color:{C['musgo']};text-align:center;line-height:1.3">{e(v['selo']).replace(chr(10),'<br>')}</div></div>
    </div>
    {coluna(F, v, p['txt'], p['acento'], v.get('fs', 78))}""")

# ---------- Tipográfico (sem rosto) ----------
def tipografico(v, F, fmt):
    p = pal(v, {"fundo": C["musgo_escuro"], "txt": C["creme"], "acento": C["dourado"]})
    top = v.get("y_num", 140) if fmt == "feed" else 160
    return doc(F, p["fundo"], p["txt"], p["acento"], f"""
    <div style="position:absolute;right:{v.get('x_num',40)}px;top:{top}px;font-family:Newsreader;font-weight:400;font-size:{v.get('fs_num',560)}px;
         line-height:.85;letter-spacing:-.05em;color:transparent;-webkit-text-stroke:2.5px {p['acento']}">{e(v['num'])}</div>
    {coluna(F, v, p['txt'], p['acento'], v.get('fs', 86))}""")

# ---------- Linha do tempo (sem rosto) ----------
def linha_tempo(v, F, fmt):
    p = pal(v, {"fundo": C["noite"], "txt": C["creme"], "acento": C["dourado"]})
    top = 130 if fmt == "feed" else 160
    anos = v["anos"]
    barras = ""
    for i, a in enumerate(anos):
        h = 90 + i * 85
        ult = i == len(anos) - 1
        barras += (f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:14px;width:140px">'
                   f'<div style="width:140px;height:{h}px;border:2px solid {p["acento"]};{"background:"+p["acento"] if ult else ""};'
                   f'opacity:{1 if ult else .45 + i*.12}"></div>'
                   f'<div style="font-family:Inter;font-weight:600;font-size:20px;letter-spacing:.12em;color:{p["txt"]};opacity:{1 if ult else .6}">{e(a)}</div></div>')
    return doc(F, p["fundo"], p["txt"], p["acento"], f"""
    <div style="position:absolute;left:84px;right:84px;top:{top}px;height:520px;display:flex;align-items:flex-end;justify-content:space-between">{barras}</div>
    {coluna(F, v, p['txt'], p['acento'], v.get('fs', 82))}""")

ESTILOS = {"retrato": retrato, "editorial": editorial, "clausula": clausula, "tipografico": tipografico, "linha_tempo": linha_tempo}

def checar(vs):
    textos = []
    for v in vs:
        textos += [v.get(k, "") for k in ("titulo", "sub", "kicker", "num", "legenda_num", "clausula", "selo", "texto_principal")]
        assert len(v["texto_principal"]) <= 125, v["id"]
    falhas = v2.m.checar_compliance(textos)
    for t in textos:
        n = v2.m._norm(t.replace("*", ""))
        falhas += [(t, c) for c in CHAMAMENTO if c in n]
    return falhas

def main(cfg, out, so):
    vs = json.loads(Path(cfg).read_text(encoding="utf-8"))["versoes"]
    f = checar(vs)
    if f:
        for t, termo in f: print("BLOQUEADO", termo, "|", t, file=sys.stderr)
        sys.exit(2)
    Path(out).mkdir(parents=True, exist_ok=True)
    global W, H
    for v in vs:
        if so and v["id"] not in so: continue
        for fmt, F in FORMATOS.items():
            W, H = F["W"], F["H"]
            v2.shot(ESTILOS[v["estilo"]](v, F, fmt), f"{out}/{v['id']}-{fmt}.jpg")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
