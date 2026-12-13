"""Visual system and RTL/LTR handling for Sanad Streamlit UI."""
import streamlit as st


def apply_styles(lang: str = "en"):
    direction = "rtl" if lang == "ar" else "ltr"
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Cairo:wght@400;500;600;700;800&display=swap');
    :root {{ --sanad-ink:#eaf0f8; --sanad-muted:#91a0b5; --sanad-bg:#0b1220; --sanad-panel:#111c2e; --sanad-panel2:#15243a; --sanad-line:rgba(148,163,184,.16); --sanad-teal:#35d0b2; --sanad-blue:#6aa9ff; }}
    html, body, [class*="css"] {{ font-family: {'Cairo' if lang == 'ar' else 'DM Sans'}, sans-serif; }}
    .stApp {{ background: radial-gradient(ellipse at 82% 0%, rgba(31,100,127,.18), transparent 36%), linear-gradient(135deg,#0a1220 0%,#0c1728 55%,#101c2e 100%); color:var(--sanad-ink); direction:{direction}; }}
    [data-testid="stHeader"] {{ background:rgba(10,18,32,.78); }}
    [data-testid="stSidebar"] {{ background:linear-gradient(180deg,#101c2d,#0c1726); border-right:1px solid var(--sanad-line); }}
    [data-testid="stSidebar"] * {{ direction:{direction}; text-align:{'right' if lang=='ar' else 'left'}; }}
    .block-container {{ max-width:1440px; padding-top:2rem; padding-bottom:3rem; }}
    h1,h2,h3,h4,p, label, .stMarkdown {{ direction:{direction}; text-align:{'right' if lang=='ar' else 'left'}; }}
    h1 {{ font-weight:800!important; letter-spacing:-.04em; }} h2,h3 {{ font-weight:700!important; }}
    [data-testid="stMetric"] {{ background:linear-gradient(145deg,rgba(24,42,65,.92),rgba(17,29,47,.88)); border:1px solid var(--sanad-line); border-radius:18px; padding:18px 20px; box-shadow:0 12px 35px rgba(0,0,0,.14); }}
    [data-testid="stMetricLabel"] {{ color:#9aabc0!important; }} [data-testid="stMetricValue"] {{ color:#f4f8ff!important; font-weight:800; }}
    [data-testid="stForm"] {{ background:rgba(19,32,51,.72); border:1px solid var(--sanad-line); border-radius:18px; padding:18px; }}
    div[data-testid="stExpander"] {{ background:rgba(19,32,51,.7); border:1px solid var(--sanad-line); border-radius:16px; }}
    .stTextInput input,.stTextArea textarea,.stSelectbox div[data-baseweb="select"],.stNumberInput input {{ background:#111f32!important; color:#edf4ff!important; border:1px solid rgba(148,163,184,.22)!important; border-radius:11px!important; }}
    .stButton>button,.stFormSubmitButton>button {{ border-radius:11px; border:1px solid rgba(53,208,178,.35); background:linear-gradient(110deg,#168c83,#2468a8); color:white; font-weight:700; min-height:2.55rem; transition:all .18s ease; }}
    .stButton>button:hover,.stFormSubmitButton>button:hover {{ border-color:#56e2c8; transform:translateY(-1px); box-shadow:0 8px 24px rgba(26,164,151,.2); color:white; }}
    button[kind="secondary"] {{ background:rgba(24,42,65,.75)!important; border:1px solid var(--sanad-line)!important; }}
    hr {{ border-color:var(--sanad-line)!important; }}
    [data-testid="stDataFrame"] {{ border:1px solid var(--sanad-line); border-radius:14px; overflow:hidden; }}
    .sanad-brand {{ display:flex; align-items:center; gap:12px; margin:4px 0 18px; }}
    .sanad-logo {{ width:44px;height:44px;border-radius:14px;display:flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#1ba997,#2867a6);font-size:23px;box-shadow:0 8px 24px rgba(28,174,157,.24); }}
    .sanad-brand-name {{ font-size:23px;font-weight:800;letter-spacing:-.04em;color:#f4f8ff;line-height:1.1; }}
    .sanad-brand-sub {{ font-size:11px;color:#8fa2bb;letter-spacing:.08em;text-transform:uppercase; }}
    .hero {{ padding:26px 30px; border-radius:22px; border:1px solid rgba(91,173,195,.2); background:radial-gradient(circle at 90% 0%,rgba(53,208,178,.19),transparent 35%),linear-gradient(120deg,rgba(23,47,68,.96),rgba(17,31,51,.96)); margin-bottom:22px; }}
    .hero-kicker {{ color:#55dbc2; font-size:12px; font-weight:800; letter-spacing:.13em; text-transform:uppercase; }}
    .hero-title {{ color:#f5f8ff; font-size:30px; font-weight:800; margin:7px 0 4px; }}
    .hero-sub {{ color:#a6b7ca; font-size:14px; }}
    .section-kicker {{ color:#54d9c1;font-size:11px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:5px; }}
    .muted {{ color:#91a0b5;font-size:13px; }}
    .pill {{ display:inline-block;padding:4px 10px;border-radius:999px;font-size:11px;font-weight:700;border:1px solid rgba(148,163,184,.2);background:rgba(148,163,184,.08);color:#c7d5e6; }}
    .pill-green {{ color:#67e8c5;background:rgba(16,185,129,.12);border-color:rgba(16,185,129,.28); }}
    .pill-amber {{ color:#f7c76a;background:rgba(245,158,11,.12);border-color:rgba(245,158,11,.28); }}
    .pill-red {{ color:#ff9292;background:rgba(239,68,68,.12);border-color:rgba(239,68,68,.28); }}
    .login-shell {{ max-width:520px;margin:5vh auto 0;padding:34px 38px;border:1px solid var(--sanad-line);border-radius:24px;background:linear-gradient(145deg,rgba(21,38,60,.97),rgba(13,26,43,.97));box-shadow:0 25px 80px rgba(0,0,0,.28); }}
    .source-card {{ padding:12px 14px;border:1px solid rgba(106,169,255,.2);border-radius:12px;background:rgba(41,82,128,.12);margin:8px 0; }}
    .source-name {{ font-size:13px;font-weight:700;color:#d8e8ff; }} .source-page {{ color:#8fa9c7;font-size:11px;margin-top:3px; }}
    .status-dot {{ display:inline-block;width:7px;height:7px;border-radius:50%;background:#43d9b4;margin-inline-end:7px; }}
    [data-testid="stAlert"] {{ border-radius:13px; }}
    .stTabs [data-baseweb="tab-list"] {{ gap:8px; }} .stTabs [data-baseweb="tab"] {{ border-radius:10px 10px 0 0; }}
    .stCaption {{ color:#8fa2bb!important; }}
    </style>
    """, unsafe_allow_html=True)
