"""
Giao diện chung cho cả dashboard (BTC + NEAR + LINK) — phong cách tối giản kiểu Glassnode.

Dùng:  import ui_theme as ui
       ui.inject(accent="btc")          # gọi 1 lần đầu mỗi trang
       ui.page_header("Bitcoin", "Bảng theo dõi hằng ngày", chips=[("Cập nhật 05/12 17:18", "muted")])
       ui.section("Dòng tiền ETF", "Mô tả ngắn")
       ui.kpis([{"label": "Giá", "value": "$44,619", "delta": "-11.4%", "tone": "neg"}, ...])
       ui.verdict("Tiêu cực", "Áp lực bán còn nếu…", tone="neg", score=31)
       fig.update_layout(template="terminal")   # hoặc ui.style_fig(fig, 420)
"""
import re
import html

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# ----------------------------------------------------------------------------- Bảng màu
BG = "#0a0d13"          # nền trang
SURFACE = "#10151f"     # nền thẻ / biểu đồ
SURFACE_2 = "#161d2a"   # nền nổi (hover, chip)
BORDER = "#1f2836"
GRID = "#1a2230"
TEXT = "#e6e9ef"
MUTED = "#8a93a6"
FAINT = "#5c667a"
POS, NEG, WARN, INFO = "#16c784", "#ea3943", "#f5a524", "#3b82f6"
CYAN, VIOLET = "#22d3ee", "#a78bfa"
ACCENTS = {"btc": "#f7931a", "near": "#00ec97", "link": "#4f7cff"}
TONE_COLOR = {"pos": POS, "neg": NEG, "warn": WARN, "info": INFO, "neutral": MUTED, "muted": MUTED}
FONT = "Inter, ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"

# ----------------------------------------------------------------------------- Mẫu biểu đồ Plotly
pio.templates["terminal"] = go.layout.Template(layout=dict(
    font=dict(family=FONT, size=12, color="#c3cad8"),
    paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
    colorway=["#f7931a", INFO, POS, NEG, VIOLET, CYAN, WARN, "#e879f9"],
    xaxis=dict(gridcolor=GRID, zerolinecolor="#2a3444", linecolor=BORDER, tickcolor=BORDER, showline=False,
               tickfont=dict(color=MUTED, size=11), title=dict(font=dict(color=MUTED, size=11))),
    yaxis=dict(gridcolor=GRID, zerolinecolor="#2a3444", linecolor=BORDER, tickcolor=BORDER, showline=False,
               tickfont=dict(color=MUTED, size=11), title=dict(font=dict(color=MUTED, size=11))),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, bgcolor="rgba(0,0,0,0)",
                font=dict(size=11, color="#aab2c3")),
    hoverlabel=dict(bgcolor="#0d121b", bordercolor="#2a3444", font=dict(family=FONT, size=12, color=TEXT)),
    margin=dict(l=52, r=28, t=40, b=36),
    title=dict(font=dict(size=13, color=TEXT), x=0, xanchor="left"),
    bargap=0.18,
))
pio.templates.default = "plotly_dark+terminal"


def style_fig(fig, height=440, hovermode="x unified"):
    """Áp mẫu chung cho mọi biểu đồ (thay cho template plotly_dark cũ)."""
    fig.update_layout(template="plotly_dark+terminal", height=height, hovermode=hovermode,
                      paper_bgcolor=SURFACE, plot_bgcolor=SURFACE)
    return fig


# ----------------------------------------------------------------------------- CSS
_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root { --acc: %(acc)s; }
html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea, select {
  font-family: %(font)s !important; font-feature-settings: "tnum" 1, "cv11" 1; }
.stApp { background: %(bg)s; }
header[data-testid="stHeader"] { background: transparent; }
.block-container, [data-testid="stMainBlockContainer"] { padding-top: 1.6rem !important; padding-bottom: 3rem; max-width: 1380px; }

/* chữ */
h1, h2, h3, h4 { color: %(text)s; font-weight: 700 !important; letter-spacing: -.02em; }
h1 { font-size: 1.85rem !important; } h2 { font-size: 1.35rem !important; }
h3 { font-size: 1.12rem !important; } h4 { font-size: 1rem !important; }
p, li { color: #cfd5e1; }
[data-testid="stCaptionContainer"], .stCaption, small { color: %(muted)s !important; font-size: .80rem !important; line-height: 1.45; }
a { color: var(--acc) !important; text-decoration: none; }
hr { border-color: %(border)s !important; margin: 1.2rem 0 !important; }

/* thanh bên */
section[data-testid="stSidebar"] { background: #0c1018 !important; border-right: 1px solid %(border)s; }
section[data-testid="stSidebar"] * { color: #c9d0dc; }
[data-testid="stSidebarNav"] a, [data-testid="stSidebarNavLink"] { border-radius: 8px !important; }
[data-testid="stSidebarNavLink"][aria-current="page"], [data-testid="stSidebarNav"] a[aria-current="page"] {
  background: %(surface2)s !important; box-shadow: inset 2px 0 0 var(--acc); }
[data-testid="stSidebarNavSeparator"] { border-color: %(border)s; }
section[data-testid="stSidebar"] [data-baseweb="input"] > div, section[data-testid="stSidebar"] input { background: %(surface)s !important; }

/* thẻ số liệu (st.metric) */
[data-testid="stMetric"] { background: %(surface)s; border: 1px solid %(border)s; border-radius: 12px;
  padding: 14px 16px 12px 16px; height: 100%%; }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * { color: %(muted)s !important; font-size: .74rem !important;
  font-weight: 600 !important; text-transform: uppercase; letter-spacing: .04em; white-space: normal !important;
  overflow: visible !important; text-overflow: clip !important; line-height: 1.3; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * { color: %(text)s !important; font-size: 1.42rem !important;
  font-weight: 700 !important; letter-spacing: -.02em; }
[data-testid="stMetricDelta"] { font-size: .78rem !important; font-weight: 600; }
[data-testid="stMetricDelta"] > div { white-space: normal !important; }

/* khung viền (st.container(border=True)) */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) { border-radius: 14px; }
div[data-testid="stVerticalBlockBorderWrapper"][style*="border"] , .st-key-card, [class*="st-key-card"] {
  background: %(surface)s; border-color: %(border)s !important; }

/* tab */
.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid %(border)s; }
.stTabs [data-baseweb="tab"] { height: 40px; padding: 0 14px; background: transparent; color: %(muted)s;
  font-weight: 600; font-size: .9rem; border-radius: 8px 8px 0 0; }
.stTabs [aria-selected="true"] { color: %(text)s !important; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--acc) !important; height: 2px; }
.stTabs [data-baseweb="tab-border"] { display: none; }

/* expander, bảng, cảnh báo */
[data-testid="stExpander"] details { background: %(surface)s; border: 1px solid %(border)s !important; border-radius: 12px; }
[data-testid="stExpander"] summary { font-weight: 600; color: #cfd5e1; }
div[data-testid="stDataFrame"] { border: 1px solid %(border)s; border-radius: 12px; overflow: hidden; }
[data-testid="stAlert"] { border-radius: 12px; border: 1px solid %(border)s; }
.stPlotlyChart, [data-testid="stPlotlyChart"] { background: %(surface)s; border: 1px solid %(border)s; border-radius: 14px;
  padding: 6px 6px 2px 6px; overflow: hidden; }

/* nút, radio dạng nút chọn */
.stButton button, .stDownloadButton button { border-radius: 10px; border: 1px solid %(border)s; background: %(surface)s;
  font-weight: 600; }
.stButton button:hover { border-color: var(--acc); color: var(--acc); }
div[role="radiogroup"][aria-orientation="horizontal"], .stRadio div[role="radiogroup"] { gap: 6px; flex-wrap: wrap; }
.stRadio div[role="radiogroup"] > label { background: %(surface)s; border: 1px solid %(border)s; border-radius: 999px;
  padding: 3px 12px 3px 8px; margin: 0 !important; }
.stRadio div[role="radiogroup"] > label:has(input:checked) { border-color: var(--acc); background: %(surface2)s; }
.stRadio [data-testid="stWidgetLabel"] p { color: %(muted)s; font-size: .78rem; text-transform: uppercase;
  letter-spacing: .04em; font-weight: 600; }

/* thành phần riêng */
.ui-head { margin: 0 0 18px 0; }
.ui-over { color: var(--acc); font-size: .74rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; }
.ui-title { color: %(text)s; font-size: 1.9rem; font-weight: 800; letter-spacing: -.03em; line-height: 1.15; margin: 2px 0 4px 0; }
.ui-sub { color: %(muted)s; font-size: .92rem; }
.ui-chips { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 10px; }
.ui-chip { display: inline-flex; align-items: center; gap: 6px; background: %(surface)s; border: 1px solid %(border)s;
  color: #b8c0cf; border-radius: 999px; padding: 3px 10px; font-size: .76rem; font-weight: 500; white-space: nowrap; }
.ui-dot { width: 7px; height: 7px; border-radius: 50%%; display: inline-block; }
.ui-sec { margin: 26px 0 10px 0; }
.ui-sec h3 { margin: 0 !important; padding: 0 !important; font-size: 1.08rem !important; }
.ui-sec .d { color: %(muted)s; font-size: .82rem; margin-top: 2px; }
.ui-kpis { display: grid; gap: 10px; margin: 4px 0 6px 0; }
@media (max-width: 1000px) { .ui-kpis { grid-template-columns: repeat(2, minmax(0,1fr)) !important; } }
@media (max-width: 560px) { .ui-kpis { grid-template-columns: minmax(0,1fr) !important; } }
.ui-kpi { background: %(surface)s; border: 1px solid %(border)s; border-radius: 12px; padding: 13px 15px 12px 15px; min-width: 0; }
.ui-kpi .l { color: %(muted)s; font-size: .72rem; font-weight: 600; text-transform: uppercase; letter-spacing: .05em;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ui-kpi .v { color: %(text)s; font-size: 1.38rem; font-weight: 700; letter-spacing: -.02em; margin-top: 4px; line-height: 1.2;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ui-kpi .s { color: %(faint)s; font-size: .76rem; margin-top: 4px; }
.ui-pill { display: inline-block; border-radius: 6px; padding: 1px 7px; font-size: .74rem; font-weight: 700; margin-top: 6px; }
.ui-verdict { background: %(surface)s; border: 1px solid %(border)s; border-left: 3px solid var(--vc); border-radius: 12px;
  padding: 14px 18px; display: flex; gap: 18px; align-items: center; }
.ui-verdict .t { font-size: 1.08rem; font-weight: 700; color: %(text)s; }
.ui-verdict .b { color: #b8c0cf; font-size: .9rem; margin-top: 3px; line-height: 1.5; }
.ui-score { min-width: 78px; text-align: center; }
.ui-score .n { font-size: 2rem; font-weight: 800; color: var(--vc); line-height: 1; }
.ui-score .u { color: %(faint)s; font-size: .72rem; }
.ui-bar { height: 6px; background: %(surface2)s; border-radius: 99px; overflow: hidden; margin-top: 8px; }
.ui-bar > i { display: block; height: 100%%; border-radius: 99px; }
.ui-list { background: %(surface)s; border: 1px solid %(border)s; border-radius: 12px; padding: 4px 16px; }
.ui-list .r { display: flex; gap: 10px; padding: 9px 0; border-bottom: 1px solid %(border)s; font-size: .88rem; color: #cfd5e1; }
.ui-list .r:last-child { border-bottom: none; }
.ui-list .k { color: %(muted)s; min-width: 130px; max-width: 130px; font-size: .8rem; padding-top: 1px; }
.ui-list.wide .k { min-width: 46%%; max-width: 46%%; color: #cfd5e1; font-size: .84rem; }
.ui-cat { background: %(surface)s; border: 1px solid %(border)s; border-radius: 12px; padding: 12px 14px; height: 100%%; }
.ui-cat .h { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
.ui-cat .n { color: %(text)s; font-weight: 600; font-size: .86rem; }
.ui-cat .w { color: %(faint)s; font-size: .72rem; white-space: nowrap; }
.ui-cat .sg { color: #aab2c3; font-size: .78rem; margin-top: 8px; line-height: 1.45; }
.ui-ladder { background: %(surface)s; border: 1px solid %(border)s; border-radius: 12px; padding: 6px 14px; }
.ui-ladder .row { display: grid; grid-template-columns: minmax(118px, 1.1fr) minmax(40px, 1fr) 66px 54px; gap: 10px;
  align-items: center; padding: 8px 0; font-size: .82rem; border-bottom: 1px solid %(border)s; }
.ui-ladder .row:last-child { border-bottom: none; }
.ui-ladder .now { color: %(text)s; font-weight: 700; }
.ui-ladder .bar { height: 8px; border-radius: 99px; }
.ui-ladder .m { color: %(muted)s; text-align: right; }
.ui-list .r .ic { width: 16px; }
</style>
"""


def inject(accent="btc"):
    acc = ACCENTS.get(accent, accent)
    st.markdown(_CSS % {"acc": acc, "font": FONT, "bg": BG, "text": TEXT, "muted": MUTED, "faint": FAINT,
                        "border": BORDER, "surface": SURFACE, "surface2": SURFACE_2}, unsafe_allow_html=True)


# ----------------------------------------------------------------------------- Thành phần
_LEAD = re.compile(r"^[^\w(\[“\"$+\-−]+", re.UNICODE)


def clean(text):
    """Bỏ emoji/ký hiệu ở đầu tiêu đề cho gọn."""
    return _LEAD.sub("", str(text or "")).strip()


def _md(text):
    """**đậm** → <b>, escape HTML."""
    t = html.escape(str(text or ""))
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return t


def chip(text, tone="muted"):
    c = TONE_COLOR.get(tone, tone)
    return f'<span class="ui-chip"><span class="ui-dot" style="background:{c}"></span>{_md(text)}</span>'


def page_header(title, subtitle=None, chips=(), overline=None):
    ch = "".join(chip(t, tone) for t, tone in chips if t)
    st.markdown(
        f'<div class="ui-head">' + (f'<div class="ui-over">{_md(overline)}</div>' if overline else "")
        + f'<div class="ui-title">{_md(clean(title))}</div>'
        + (f'<div class="ui-sub">{_md(subtitle)}</div>' if subtitle else "")
        + (f'<div class="ui-chips">{ch}</div>' if ch else "") + "</div>", unsafe_allow_html=True)


def section(title, desc=None):
    st.markdown(f'<div class="ui-sec"><h3>{_md(clean(title))}</h3>'
                + (f'<div class="d">{_md(desc)}</div>' if desc else "") + "</div>", unsafe_allow_html=True)


def tone_of(x, inverse=False):
    if x is None:
        return "neutral"
    try:
        v = float(x)
    except Exception:
        return "neutral"
    if v == 0:
        return "neutral"
    good = v > 0
    return ("neg" if good else "pos") if inverse else ("pos" if good else "neg")


def kpis(items, cols=4):
    """Hàng thẻ số liệu. items: [{label, value, delta?, tone?, sub?}] — tone: pos/neg/warn/neutral."""
    cells = []
    for it in items:
        if not it:
            continue
        tone = it.get("tone") or "neutral"
        c = TONE_COLOR.get(tone, MUTED)
        pill = (f'<span class="ui-pill" style="color:{c};background:{c}1f">{_md(it["delta"])}</span>'
                if it.get("delta") else "")
        sub = f'<div class="s">{_md(it["sub"])}</div>' if it.get("sub") else ""
        title = f' title="{html.escape(str(it.get("help")))}"' if it.get("help") else ""
        cells.append(f'<div class="ui-kpi"{title}><div class="l">{_md(it["label"])}</div>'
                     f'<div class="v">{_md(it["value"])}</div>{pill}{sub}</div>')
    st.markdown(f'<div class="ui-kpis" style="grid-template-columns:repeat({cols},minmax(0,1fr))">'
                + "".join(cells) + "</div>", unsafe_allow_html=True)


def verdict(title, body=None, tone="neutral", score=None, score_label="/100"):
    c = TONE_COLOR.get(tone, tone)
    sc = (f'<div class="ui-score"><div class="n">{score:.0f}</div><div class="u">{_md(score_label)}</div>'
          f'<div class="ui-bar"><i style="width:{max(0, min(100, score)):.0f}%;background:{c}"></i></div></div>'
          if score is not None else "")
    st.markdown(f'<div class="ui-verdict" style="--vc:{c}">{sc}<div><div class="t">{_md(clean(title))}</div>'
                + (f'<div class="b">{_md(body)}</div>' if body else "") + "</div></div>", unsafe_allow_html=True)


def tone_from_icon(text):
    t = str(text or "")
    if t.startswith(("🟢", "✅")):
        return "pos"
    if t.startswith(("🔴", "🚨", "❌")):
        return "neg"
    if t.startswith(("🟠", "⚠")):
        return "warn"
    return "neutral"


def key_list(rows, wide=False):
    """Danh sách 2 cột gọn: rows = [(nhãn, nội dung)]. wide=True: cột nhãn rộng (dạng bảng tín hiệu)."""
    st.markdown(f'<div class="ui-list{" wide" if wide else ""}">' + "".join(
        f'<div class="r"><div class="k">{_md(k)}</div><div>{_md(v)}</div></div>' for k, v in rows) + "</div>",
        unsafe_allow_html=True)


def category_cards(cats):
    """Thẻ nhóm chỉ số: cats = [{name, weight, score(-1..1|None), signals:[(icon,label,detail)]}]."""
    cols = st.columns(len(cats))
    for col, c in zip(cols, cats):
        sc = c.get("score")
        tone = "neutral" if sc is None else ("pos" if sc > 0.2 else ("neg" if sc < -0.2 else "warn"))
        color = TONE_COLOR[tone]
        width = 50 if sc is None else (sc + 1) * 50
        sigs = "".join(f'<div>{icon} {_md(lbl)}</div>' for icon, lbl, _ in (c.get("signals") or [])[:3])
        with col:
            st.markdown(
                f'<div class="ui-cat"><div class="h"><span class="n">{_md(c["name"])}</span>'
                f'<span class="w">{int(c.get("weight", 0) * 100)}%</span></div>'
                f'<div style="color:{color};font-weight:700;font-size:1.05rem;margin-top:6px">'
                f'{"—" if sc is None else f"{sc:+.2f}"}</div>'
                f'<div class="ui-bar"><i style="width:{width:.0f}%;background:{color}"></i></div>'
                f'<div class="sg">{sigs}</div></div>', unsafe_allow_html=True)


def ladder(rows, price_label):
    """Thang giá hỗ trợ/kháng cự: rows = [{range, btc_txt, share(0..1), dist, side('res'|'sup'|'now')}] (trên → dưới)."""
    out = []
    for r in rows:
        if r["side"] == "now":
            out.append(f'<div class="row"><div class="now">▶ {_md(price_label)}</div>'
                       f'<div style="height:1px;background:#e6e9ef55"></div><div class="m now">Giá hiện tại</div><div class="m"></div></div>')
            continue
        c = NEG if r["side"] == "res" else POS
        out.append(f'<div class="row"><div>{_md(r["range"])}</div>'
                   f'<div><div class="bar" style="width:{max(4, r["share"] * 100):.0f}%;background:{c}aa"></div></div>'
                   f'<div class="m">{_md(r["btc_txt"])}</div><div class="m" style="color:{c}">{r["dist"]:+.1f}%</div></div>')
    st.markdown('<div class="ui-ladder">' + "".join(out) + "</div>", unsafe_allow_html=True)
