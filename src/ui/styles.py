"""
EnergyBae -- Premium Enterprise Dashboard CSS (v2).
Solar Intelligence Platform: glassmorphism, animated solar bg, polished design.
"""

from __future__ import annotations

import base64
from pathlib import Path

# -- Logo (base64) -------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_LOGO_CANDIDATES = [
    _PROJECT_ROOT / "logo.png",
    _PROJECT_ROOT.parent / "logo.png",
]


def _logo_b64() -> str:
    """Return the EnergyBae logo as a base64 data-URI, or empty string."""
    for _p in _LOGO_CANDIDATES:
        try:
            if _p.exists():
                return "data:image/png;base64," + base64.b64encode(_p.read_bytes()).decode()
        except Exception:
            continue
    return ""


# ==============================================================================
def get_premium_css() -> str:
    """Return the complete premium CSS for EnergyBae v2."""
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700;800&display=swap');

/* =============================================================
   DESIGN TOKENS
============================================================= */
:root {
    --bg-950:  #020A14;
    --bg-900:  #050F1E;
    --bg-800:  #081626;
    --bg-700:  #0C1E38;

    --glass:        rgba(5,12,24,0.78);
    --glass-lite:   rgba(255,255,255,0.032);
    --glass-bd:     rgba(0,180,255,0.10);
    --glass-bd-h:   rgba(0,180,255,0.32);
    --glass-bd-a:   rgba(255,170,0,0.18);

    --cyan:    #00C8FF;
    --teal:    #00A8D8;
    --purple:  #A855F7;
    --gold:    #FFAA00;
    --green:   #00E676;
    --coral:   #FF4D6D;
    --solar:   #FF8C00;

    --t1: #F0F4FF;
    --t2: #8892B0;
    --t3: #4A5578;
    --t4: #2A3550;

    --r-xs:  6px;
    --r-sm:  12px;
    --r-md:  18px;
    --r-lg:  24px;
    --r-xl:  32px;

    --ease:        all 0.28s cubic-bezier(0.4,0,0.2,1);
    --ease-spring: all 0.42s cubic-bezier(0.34,1.56,0.64,1);
    --ease-out:    all 0.35s cubic-bezier(0,0,0.2,1);
}

/* =============================================================
   KEYFRAMES
============================================================= */
@keyframes solarDrift {
    0%,100% { background-position: 0% 50%; }
    33%      { background-position: 60% 30%; }
    66%      { background-position: 40% 80%; }
}
@keyframes orbFloat1 {
    0%,100% { transform: translate(0,0) scale(1); opacity:.65; }
    30%      { transform: translate(55px,-45px) scale(1.1); opacity:.85; }
    65%      { transform: translate(-38px,32px) scale(0.92); opacity:.55; }
}
@keyframes orbFloat2 {
    0%,100% { transform: translate(0,0) scale(1); opacity:.55; }
    38%      { transform: translate(-60px,65px) scale(1.08); opacity:.78; }
    72%      { transform: translate(45px,-30px) scale(0.94); opacity:.45; }
}
@keyframes orbFloat3 {
    0%,100% { transform: translate(0,0) scale(1); opacity:.45; }
    50%      { transform: translate(30px,50px) scale(1.07); opacity:.62; }
}
@keyframes fadeInUp {
    from { opacity:0; transform:translateY(24px); }
    to   { opacity:1; transform:translateY(0); }
}
@keyframes fadeIn {
    from { opacity:0; } to { opacity:1; }
}
@keyframes slideInLeft {
    from { opacity:0; transform:translateX(-20px); }
    to   { opacity:1; transform:translateX(0); }
}
@keyframes pulseRing {
    0%   { box-shadow:0 0 0 0 rgba(0,200,255,.5); }
    70%  { box-shadow:0 0 0 9px rgba(0,200,255,0); }
    100% { box-shadow:0 0 0 0 rgba(0,200,255,0); }
}
@keyframes pulseSolar {
    0%   { box-shadow:0 0 0 0 rgba(255,140,0,.45); }
    70%  { box-shadow:0 0 0 9px rgba(255,140,0,0); }
    100% { box-shadow:0 0 0 0 rgba(255,140,0,0); }
}
@keyframes blink {
    0%,100% { opacity:1; } 50% { opacity:.2; }
}
@keyframes floatY {
    0%,100% { transform:translateY(0); }
    50%      { transform:translateY(-12px); }
}
@keyframes barGrow {
    from { transform:scaleY(0); transform-origin:bottom; }
    to   { transform:scaleY(1); transform-origin:bottom; }
}
@keyframes shimmer {
    0%   { background-position:-400% center; }
    100% { background-position:400% center; }
}
@keyframes glowPulse {
    0%,100% { box-shadow:0 0 20px rgba(0,200,255,.12), 0 8px 32px rgba(0,0,0,.4); }
    50%      { box-shadow:0 0 40px rgba(0,200,255,.22), 0 12px 44px rgba(0,0,0,.45); }
}
@keyframes spinSlow {
    from { transform: rotate(0deg); }
    to   { transform: rotate(360deg); }
}
@keyframes stepReveal {
    from { opacity:0; transform:translateY(14px) scale(.96); }
    to   { opacity:1; transform:translateY(0) scale(1); }
}

/* =============================================================
   GLOBAL BASE
============================================================= */
*, *::before, *::after { box-sizing:border-box; margin:0; padding:0; }

html, body, .stApp,
[data-testid="stAppViewContainer"] {
    font-family: 'Inter', system-ui, sans-serif;
    color: var(--t1);
    background: var(--bg-950) !important;
}

/* =============================================================
   ANIMATED SOLAR BACKGROUND
============================================================= */
[data-testid="stAppViewContainer"] {
    position: relative;
    overflow-x: hidden;
    min-height: 100vh;
}

/* Layer 1: Gradient nebula background */
[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background:
        radial-gradient(ellipse 900px 600px at 8% 15%,
            rgba(0,160,255,.07) 0%, transparent 62%),
        radial-gradient(ellipse 700px 500px at 92% 10%,
            rgba(168,85,247,.06) 0%, transparent 60%),
        radial-gradient(ellipse 600px 450px at 50% 95%,
            rgba(255,140,0,.055) 0%, transparent 58%),
        radial-gradient(ellipse 500px 350px at 95% 85%,
            rgba(0,230,118,.04) 0%, transparent 55%),
        radial-gradient(ellipse 400px 320px at 2% 72%,
            rgba(168,85,247,.038) 0%, transparent 52%),
        radial-gradient(ellipse 300px 250px at 70% 50%,
            rgba(255,140,0,.025) 0%, transparent 50%),
        var(--bg-950);
    background-size: 300% 300%;
    animation: solarDrift 22s ease-in-out infinite;
}

/* Layer 2: Floating cyan orb (top-left) */
[data-testid="stAppViewContainer"]::after {
    content: '';
    position: fixed;
    width: 800px; height: 800px;
    top: -220px; left: -220px;
    border-radius: 50%;
    background: radial-gradient(circle,
        rgba(0,180,255,.048) 0%, transparent 65%);
    z-index: 0;
    pointer-events: none;
    animation: orbFloat1 28s ease-in-out infinite;
    filter: blur(55px);
}

/* Content above background */
.block-container {
    position: relative;
    z-index: 1;
    max-width: 1320px !important;
    padding: 0.5rem 2.2rem 6rem !important;
    margin-top: 68px !important;
}

/* stMarkdown display fix */
[data-testid="stMarkdown"] > div { display:contents !important; }
[data-testid="stMarkdown"] { display:block; }

/* Scrollbar */
::-webkit-scrollbar { width:4px; height:4px; }
::-webkit-scrollbar-track { background: var(--bg-800); }
::-webkit-scrollbar-thumb { background:rgba(0,180,255,.2); border-radius:3px; }
::-webkit-scrollbar-thumb:hover { background:rgba(0,180,255,.42); }

/* =============================================================
   NAVBAR
============================================================= */
.eb-nav {
    position: fixed;
    top:0; left:0; right:0;
    height: 62px;
    z-index: 9999;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 2.2rem;
    background: rgba(2,10,20,.92);
    backdrop-filter: blur(36px) saturate(200%);
    -webkit-backdrop-filter: blur(36px) saturate(200%);
    border-bottom: 1px solid rgba(0,180,255,.08);
    box-shadow:
        0 1px 0 rgba(0,200,255,.05),
        0 4px 48px rgba(0,0,0,.6);
}
.eb-nav-brand { display:flex; align-items:center; gap:11px; }
.eb-nav-logo {
    height:40px; width:40px;
    border-radius: 10px;
    object-fit: contain;
    background: #fff;
    padding: 3px;
    box-shadow: 0 0 24px rgba(0,200,255,.25), 0 4px 12px rgba(0,0,0,.4);
    transition: var(--ease);
}
.eb-nav-logo:hover { box-shadow:0 0 36px rgba(0,200,255,.48), 0 4px 18px rgba(0,0,0,.45); transform:scale(1.04); }
.eb-nav-logo-fb {
    width:40px; height:40px;
    border-radius:10px;
    background:linear-gradient(135deg,#00C8FF,#A855F7);
    display:flex; align-items:center; justify-content:center;
    font-size:20px;
    box-shadow:0 0 24px rgba(0,200,255,.28);
}
.eb-nav-wordmark {
    font-family:'Space Grotesk',sans-serif;
    font-size:1.18rem; font-weight:800;
    letter-spacing:-.025em;
    background:linear-gradient(90deg, #F0F4FF 0%, #00C8FF 50%, #A855F7 100%);
    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent;
    background-clip:text;
}
.eb-nav-links { display:flex; gap:2px; }
.eb-nav-link {
    padding:5px 15px; border-radius:8px;
    font-size:.8rem; font-weight:500;
    color:var(--t3);
    border:1px solid transparent;
    cursor:default; transition:var(--ease);
    letter-spacing:.01em;
}
.eb-nav-link.active,
.eb-nav-link:hover {
    color:var(--cyan);
    background:rgba(0,200,255,.06);
    border-color:rgba(0,200,255,.15);
}
.eb-nav-right { display:flex; align-items:center; gap:10px; }
.eb-status-pill {
    display:flex; align-items:center; gap:6px;
    padding:5px 13px;
    background:rgba(0,230,118,.07);
    border:1px solid rgba(0,230,118,.22);
    border-radius:20px;
    font-size:.72rem; font-weight:600; color:var(--green);
    letter-spacing:.03em;
}
.eb-status-dot {
    width:6px; height:6px; border-radius:50%;
    background:var(--green);
    animation:blink 2.8s ease-in-out infinite;
}

/* =============================================================
   HERO SECTION
============================================================= */
.eb-hero {
    text-align:center;
    padding: 2.5rem 1rem 1.8rem;
    animation: fadeInUp .65s ease both;
    position: relative;
}

/* Solar icon ring */
.eb-hero-icon {
    display:inline-flex; align-items:center; justify-content:center;
    width:72px; height:72px;
    border-radius:50%;
    background:radial-gradient(circle, rgba(255,140,0,.15) 0%, rgba(0,200,255,.06) 60%, transparent 75%);
    border:1px solid rgba(255,140,0,.22);
    font-size:2rem;
    margin-bottom:1.2rem;
    animation:pulseSolar 3s ease-in-out infinite, floatY 5s ease-in-out infinite;
    box-shadow:
        0 0 0 12px rgba(255,140,0,.04),
        0 0 0 24px rgba(255,140,0,.02),
        0 8px 32px rgba(0,0,0,.3);
}

.eb-hero-badge {
    display:inline-flex; align-items:center; gap:7px;
    padding:6px 18px;
    background:rgba(0,200,255,.06);
    border:1px solid rgba(0,200,255,.2);
    border-radius:30px;
    font-size:.72rem; font-weight:700;
    color:var(--cyan); letter-spacing:.05em;
    margin-bottom:1.2rem;
    animation:fadeIn .9s ease .1s both;
    text-transform:uppercase;
}
.eb-badge-dot {
    width:5px; height:5px; border-radius:50%;
    background:var(--cyan);
    animation:pulseRing 2.4s ease-in-out infinite;
}
.eb-hero-title {
    font-family:'Space Grotesk',sans-serif;
    font-size:clamp(2rem,4.2vw,3.2rem);
    font-weight:900;
    line-height:1.06;
    letter-spacing:-.045em;
    margin-bottom:.85rem;
    background:linear-gradient(135deg,#FFFFFF 0%,#EEF4FF 15%,#00C8FF 45%,#A855F7 75%,#FFAA00 100%);
    background-size:280% 280%;
    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent;
    background-clip:text;
    animation:solarDrift 10s ease-in-out infinite;
}
.eb-hero-sub {
    font-size:.93rem; color:var(--t2);
    max-width:440px; margin:0 auto 2.2rem;
    line-height:1.68;
    animation:fadeIn .9s ease .25s both;
    font-weight:400;
}

/* -- Workflow Steps -- */
.eb-steps {
    display:flex !important; align-items:center !important; justify-content:center !important;
    flex-wrap:nowrap !important; gap:0 !important;
    max-width:820px !important; margin:0 auto !important;
    animation:fadeInUp .9s ease .35s both !important;
}
.eb-step {
    display:flex; flex-direction:column; align-items:center; gap:5px;
    padding:13px 16px;
    background:rgba(255,255,255,.025);
    border:1px solid rgba(0,200,255,.09);
    border-radius:var(--r-md);
    min-width:100px;
    transition:var(--ease-spring);
    cursor:default;
    animation: stepReveal .55s ease both;
    position:relative;
}
.eb-step:hover {
    background:rgba(0,200,255,.065);
    border-color:rgba(0,200,255,.28);
    transform:translateY(-5px);
    box-shadow:0 12px 36px rgba(0,0,0,.3), 0 0 24px rgba(0,200,255,.1);
}
.eb-step-num {
    width:24px; height:24px; border-radius:50%;
    background:linear-gradient(135deg,rgba(0,200,255,.2),rgba(168,85,247,.2));
    border:1px solid rgba(0,200,255,.25);
    display:flex; align-items:center; justify-content:center;
    font-size:.63rem; font-weight:800; color:var(--cyan);
    font-family:'Space Grotesk',sans-serif;
}
.eb-step-icon { font-size:1.3rem; line-height:1; margin:1px 0; }
.eb-step-label {
    font-size:.64rem; font-weight:700;
    color:var(--t2);
    text-transform:uppercase; letter-spacing:.07em;
    white-space:nowrap;
}
.eb-step-arrow {
    font-size:.82rem;
    color:rgba(0,200,255,.22);
    padding:0 2px;
    flex-shrink:0;
    margin-bottom:16px;
}

/* =============================================================
   DIVIDER
============================================================= */
.eb-divider {
    border:none;
    height:1px;
    background:linear-gradient(90deg,transparent,rgba(0,180,255,.12),transparent);
    margin:0 0 1.5rem 0;
}

/* =============================================================
   GLASS CARD
============================================================= */
.eb-card {
    background:var(--glass);
    backdrop-filter:blur(24px) saturate(165%);
    -webkit-backdrop-filter:blur(24px) saturate(165%);
    border:1px solid var(--glass-bd);
    border-radius:var(--r-lg);
    padding:1.35rem 1.45rem;
    margin-bottom:.85rem;
    box-shadow:
        0 8px 44px rgba(0,0,0,.4),
        inset 0 1px 0 rgba(255,255,255,.05),
        inset 0 0 80px rgba(0,200,255,.015);
    transition:var(--ease);
    animation:fadeInUp .5s ease both;
}
.eb-card:hover {
    border-color:var(--glass-bd-h);
    box-shadow:
        0 16px 58px rgba(0,0,0,.5),
        inset 0 1px 0 rgba(255,255,255,.07),
        0 0 36px rgba(0,200,255,.07);
    transform:translateY(-2px);
}
.eb-card-hdr {
    display:flex; align-items:center; gap:11px;
    margin-bottom:.85rem;
    padding-bottom:.7rem;
    border-bottom:1px solid rgba(255,255,255,.045);
}
.eb-card-icon {
    width:34px; height:34px; border-radius:9px;
    background:linear-gradient(135deg,rgba(0,200,255,.16),rgba(168,85,247,.16));
    display:flex; align-items:center; justify-content:center;
    font-size:16px; flex-shrink:0;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.09);
}
.eb-card-label {
    font-size:.72rem; font-weight:700;
    color:var(--t2);
    letter-spacing:.09em; text-transform:uppercase;
}

/* =============================================================
   UPLOAD ZONE
============================================================= */
.eb-upload-wrap {
    border:2px dashed rgba(0,200,255,.18);
    border-radius:var(--r-md);
    padding:1.1rem;
    background:rgba(0,200,255,.018);
    transition:var(--ease);
    margin-bottom:.7rem;
}
.eb-upload-wrap:hover {
    border-color:rgba(0,200,255,.4);
    background:rgba(0,200,255,.04);
    box-shadow:0 0 28px rgba(0,200,255,.06);
}
.eb-upload-hdr { display:flex; align-items:center; gap:11px; margin-bottom:.5rem; }
.eb-upload-icon {
    width:44px; height:44px; border-radius:11px;
    background:linear-gradient(135deg,rgba(0,200,255,.16),rgba(168,85,247,.13));
    display:flex; align-items:center; justify-content:center;
    font-size:20px;
    box-shadow:0 4px 18px rgba(0,200,255,.14);
    flex-shrink:0;
}
.eb-upload-title { font-size:.94rem; font-weight:700; color:var(--t1); }
.eb-upload-sub { font-size:.77rem; color:var(--t2); line-height:1.55; margin-bottom:.65rem; }
.eb-fmt-pills { display:flex; gap:5px; flex-wrap:wrap; }
.eb-fmt-pill {
    padding:3px 9px;
    background:rgba(0,200,255,.07);
    border:1px solid rgba(0,200,255,.18);
    border-radius:7px;
    font-size:.65rem; font-weight:700;
    color:var(--cyan); letter-spacing:.06em;
    font-family:'Space Grotesk',monospace;
}

/* =============================================================
   SECTION COLUMN HEADER
============================================================= */
.eb-col-hdr {
    display:flex; align-items:center; gap:9px;
    margin-bottom:1rem;
}
.eb-col-hdr-line {
    flex:1; height:1px;
    background:linear-gradient(90deg,rgba(0,200,255,.15),transparent);
}
.eb-col-hdr-text {
    font-size:.65rem; font-weight:800;
    color:var(--t3); letter-spacing:.1em;
    text-transform:uppercase;
    white-space:nowrap;
}

/* =============================================================
   METRICS ROW
============================================================= */
.eb-metrics {
    display:grid;
    grid-template-columns:repeat(3,1fr);
    gap:.65rem; margin-bottom:.85rem;
}
.eb-metric {
    background:var(--glass);
    border:1px solid var(--glass-bd);
    border-radius:var(--r-md);
    padding:1rem .85rem;
    text-align:center;
    position:relative; overflow:hidden;
    transition:var(--ease);
}
.eb-metric::before {
    content:'';
    position:absolute; top:0; left:0; right:0;
    height:2px;
    background:var(--mc, var(--cyan));
    opacity:.8;
}
.eb-metric::after {
    content:'';
    position:absolute; inset:0;
    background:radial-gradient(ellipse 80% 60% at 50% 0%,
        rgba(var(--mc-rgb,0,200,255),.06) 0%, transparent 65%);
    pointer-events:none;
}
.eb-metric:hover {
    transform:translateY(-3px);
    border-color:var(--glass-bd-h);
    box-shadow:0 10px 36px rgba(0,0,0,.34), 0 0 24px rgba(0,200,255,.08);
}
.eb-metric-icon { font-size:1.05rem; margin-bottom:.28rem; display:block; position:relative; z-index:1; }
.eb-metric-val {
    font-family:'Space Grotesk',sans-serif;
    font-size:1.38rem; font-weight:800;
    color:var(--t1); line-height:1;
    margin-bottom:.18rem; position:relative; z-index:1;
}
.eb-metric-lbl {
    font-size:.62rem; color:var(--t2);
    text-transform:uppercase; letter-spacing:.08em;
    font-weight:600; position:relative; z-index:1;
}

/* =============================================================
   CONFIDENCE BAR
============================================================= */
.eb-conf-box {
    display:flex; align-items:center; gap:1rem;
    padding:.9rem 1.1rem;
    background:rgba(0,200,255,.04);
    border:1px solid rgba(0,200,255,.13);
    border-radius:var(--r-md); margin-bottom:.85rem;
}
.eb-conf-pct {
    font-family:'Space Grotesk',sans-serif;
    font-size:2rem; font-weight:900;
    color:var(--cyan); line-height:1; min-width:68px;
}
.eb-conf-detail { flex:1; min-width:0; }
.eb-conf-lbl {
    font-size:.68rem; color:var(--t2); font-weight:700;
    text-transform:uppercase; letter-spacing:.06em; margin-bottom:5px;
}
.eb-conf-track {
    height:4px; background:rgba(255,255,255,.07);
    border-radius:3px; overflow:hidden; margin-bottom:5px;
}
.eb-conf-fill { height:100%; border-radius:3px; transition:width .8s ease; }
.eb-conf-method { font-size:.67rem; color:var(--t3); }

/* =============================================================
   FIELD ROWS
============================================================= */
.eb-field {
    display:flex; justify-content:space-between; align-items:center;
    padding:.5rem 0;
    border-bottom:1px solid rgba(255,255,255,.035);
    gap:.7rem;
}
.eb-field:last-child { border-bottom:none; }
.eb-field-lbl { font-size:.75rem; color:var(--t2); font-weight:500; flex-shrink:0; }
.eb-field-val-wrap { display:flex; align-items:center; gap:6px; justify-content:flex-end; }
.eb-field-val { font-size:.82rem; color:var(--t1); font-weight:600; text-align:right; word-break:break-word; }
.eb-field-empty { font-size:.76rem; color:var(--t4); font-style:italic; }

/* Confidence chips */
.eb-chip { display:inline-flex; align-items:center; gap:3px; padding:2px 7px; border-radius:6px; font-size:.64rem; font-weight:700; white-space:nowrap; flex-shrink:0; }
.eb-chip-h { background:rgba(0,230,118,.1); color:#00E676; border:1px solid rgba(0,230,118,.24); }
.eb-chip-m { background:rgba(255,170,0,.1); color:#FFAA00; border:1px solid rgba(255,170,0,.24); }
.eb-chip-l { background:rgba(255,77,109,.1); color:#FF4D6D; border:1px solid rgba(255,77,109,.24); }

/* =============================================================
   EMPTY STATE
============================================================= */
.eb-empty {
    display:flex; flex-direction:column; align-items:center;
    justify-content:center;
    padding:4rem 2rem; text-align:center;
    animation:fadeIn .8s ease both;
}
.eb-empty-orb {
    width:90px; height:90px; border-radius:50%;
    background:radial-gradient(circle,
        rgba(255,140,0,.12) 0%,rgba(0,200,255,.07) 50%, transparent 70%);
    display:flex; align-items:center; justify-content:center;
    font-size:2.6rem;
    animation:floatY 4.5s ease-in-out infinite;
    margin-bottom:1.3rem;
    box-shadow:0 0 55px rgba(255,140,0,.1), 0 0 90px rgba(0,200,255,.06);
    border:1px solid rgba(255,140,0,.14);
}
.eb-empty-title { font-size:.95rem; font-weight:700; color:var(--t2); margin-bottom:.4rem; }
.eb-empty-sub { font-size:.78rem; color:var(--t3); max-width:205px; line-height:1.58; margin-bottom:1.3rem; }
.eb-empty-steps { display:flex; flex-direction:column; gap:.35rem; width:100%; max-width:220px; }
.eb-empty-step {
    display:flex; align-items:center; gap:8px;
    padding:7px 12px;
    background:rgba(255,255,255,.018);
    border:1px solid rgba(255,255,255,.045);
    border-radius:22px;
    font-size:.74rem; color:var(--t3); font-weight:500;
}

/* =============================================================
   DOWNLOAD CTA
============================================================= */
.eb-dl-box {
    background:linear-gradient(135deg,rgba(0,200,255,.055) 0%,rgba(168,85,247,.055) 100%);
    border:1px solid rgba(0,200,255,.15);
    border-radius:var(--r-lg);
    padding:1.3rem; text-align:center;
    margin-top:.45rem;
    animation:fadeInUp .5s ease .25s both;
}
.eb-dl-badge {
    display:inline-flex; align-items:center; gap:6px;
    padding:4px 12px;
    background:rgba(0,230,118,.07);
    border:1px solid rgba(0,230,118,.2);
    border-radius:16px;
    font-size:.72rem; color:var(--green); font-weight:600;
    margin-bottom:.65rem;
}
.eb-dl-title { font-size:.88rem; font-weight:700; color:var(--t1); margin-bottom:.2rem; }
.eb-dl-sub { font-size:.75rem; color:var(--t2); margin-bottom:.85rem; }

/* =============================================================
   VALIDATION WARNINGS
============================================================= */
.eb-warn-box {
    padding:.7rem .95rem;
    background:rgba(255,170,0,.05);
    border:1px solid rgba(255,170,0,.18);
    border-radius:var(--r-sm); margin-bottom:.8rem;
    border-left:3px solid rgba(255,170,0,.45);
}
.eb-warn-item {
    display:flex; align-items:flex-start; gap:7px;
    font-size:.75rem; color:var(--gold);
    padding:2px 0; line-height:1.4;
}

/* =============================================================
   BILL PREVIEW
============================================================= */
.eb-preview {
    border:1px solid var(--glass-bd);
    border-radius:var(--r-md);
    overflow:hidden;
    box-shadow:0 8px 36px rgba(0,0,0,.44), 0 0 24px rgba(0,200,255,.06);
    background:var(--bg-800);
    animation:fadeIn .4s ease both;
}
.eb-preview-hdr {
    display:flex; align-items:center; gap:6px;
    padding:.42rem .65rem;
    border-bottom:1px solid rgba(255,255,255,.045);
    background:rgba(0,0,0,.35);
}
.eb-dot { width:7px; height:7px; border-radius:50%; }

/* =============================================================
   TIME / STATUS BADGES
============================================================= */
.eb-time-badge {
    display:inline-flex; align-items:center; gap:5px;
    padding:4px 10px;
    background:rgba(255,255,255,.035);
    border:1px solid rgba(255,255,255,.065);
    border-radius:10px;
    font-size:.68rem; color:var(--t3); margin-top:.5rem;
}

/* =============================================================
   HISTORY CHART
============================================================= */
.eb-bars { display:flex; align-items:flex-end; gap:4px; height:96px; min-width:200px; }
.eb-bar-col { display:flex; flex-direction:column; align-items:center; justify-content:flex-end; flex:1; height:100%; gap:3px; }
.eb-bar {
    width:100%; border-radius:4px 4px 0 0;
    background:linear-gradient(180deg,rgba(0,200,255,.7),rgba(0,168,216,.38));
    min-height:3px;
    animation:barGrow .75s cubic-bezier(.4,0,.2,1) both;
    transition:var(--ease);
}
.eb-bar.latest { background:linear-gradient(180deg,#00E676,#00A879); box-shadow:0 0 12px rgba(0,230,118,.3); }
.eb-bar-val { font-size:.58rem; color:var(--t2); font-weight:600; text-align:center; }
.eb-bar-lbl { font-size:.54rem; color:var(--t3); text-align:center; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:100%; }

/* =============================================================
   SECTION LABEL
============================================================= */
.eb-sec-lbl {
    font-size:.66rem; font-weight:800; color:var(--t3);
    text-transform:uppercase; letter-spacing:.1em;
    margin-bottom:.48rem; padding-left:2px;
}

/* =============================================================
   ERROR CARD
============================================================= */
.eb-error-card {
    background:rgba(255,77,109,.05);
    border:1px solid rgba(255,77,109,.2);
    border-left:3px solid rgba(255,77,109,.55);
    border-radius:var(--r-md);
    padding:1rem 1.2rem;
    margin-bottom:.8rem;
}
.eb-error-title {
    display:flex; align-items:center; gap:8px;
    font-size:.85rem; font-weight:700;
    color:#FF4D6D; margin-bottom:.35rem;
}
.eb-error-msg {
    font-size:.78rem; color:var(--t2);
    line-height:1.5; font-family:'Space Grotesk',monospace;
    word-break:break-all;
}

/* =============================================================
   SIDEBAR - PREMIUM BRANDED PANEL
============================================================= */
[data-testid="stSidebar"] {
    background:rgba(2,10,20,.96) !important;
    backdrop-filter:blur(32px) !important;
    border-right:1px solid rgba(0,180,255,.08) !important;
    box-shadow:4px 0 40px rgba(0,0,0,.5) !important;
}
[data-testid="stSidebar"] > div { padding:0 !important; }
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] p {
    color:var(--t2) !important;
    font-size:.8rem !important;
    line-height:1.62 !important;
}
[data-testid="stSidebar"] hr { border-color:rgba(0,200,255,.07) !important; margin:.5rem 0 !important; }

/* Sidebar logo block */
.eb-sb-top {
    padding:1.6rem 1.2rem 1.2rem;
    text-align:center;
    border-bottom:1px solid rgba(0,200,255,.07);
    background:linear-gradient(180deg, rgba(0,200,255,.025) 0%, transparent 100%);
}
.eb-sb-logo {
    height:72px; width:auto;
    border-radius:16px;
    background:#fff;
    padding:4px;
    box-shadow:0 0 36px rgba(0,200,255,.2), 0 8px 24px rgba(0,0,0,.4);
    transition:var(--ease);
}
.eb-sb-logo:hover { box-shadow:0 0 52px rgba(0,200,255,.38), 0 8px 28px rgba(0,0,0,.45); transform:scale(1.03); }
.eb-sb-wordmark {
    font-family:'Space Grotesk',sans-serif;
    font-size:1.08rem; font-weight:800;
    color:var(--t1); margin-top:.65rem;
    letter-spacing:-.022em;
}
.eb-sb-tagline {
    font-size:.65rem; color:var(--t3);
    margin-top:3px; letter-spacing:.025em;
}
.eb-sb-badge {
    display:inline-flex; align-items:center; gap:5px;
    padding:4px 11px;
    background:rgba(255,140,0,.08);
    border:1px solid rgba(255,140,0,.2);
    border-radius:14px;
    font-size:.62rem; font-weight:700;
    color:var(--solar); letter-spacing:.03em;
    margin-top:.7rem;
}

/* Sidebar section block */
.eb-sb-sec { padding:.8rem 1.2rem; }
.eb-sb-sec-title {
    display:flex; align-items:center; gap:7px;
    font-size:.62rem; font-weight:800; color:var(--t3);
    text-transform:uppercase; letter-spacing:.11em;
    margin-bottom:.65rem;
}
.eb-sb-sec-title::after { content:''; flex:1; height:1px; background:rgba(255,255,255,.04); }

/* About text */
.eb-sb-about {
    font-size:.77rem; color:var(--t2);
    line-height:1.65;
    padding:.3rem 0;
}

/* Contact items */
.eb-contact {
    display:flex; align-items:center; gap:10px;
    padding:7px 0;
    border-bottom:1px solid rgba(255,255,255,.03);
    transition:var(--ease);
}
.eb-contact:last-child { border-bottom:none; }
.eb-contact:hover .eb-contact-icon { border-color:rgba(0,200,255,.28); background:rgba(0,200,255,.12); }
.eb-contact-icon {
    width:30px; height:30px; border-radius:8px;
    background:rgba(0,200,255,.07);
    border:1px solid rgba(0,200,255,.11);
    display:flex; align-items:center; justify-content:center;
    font-size:13px; flex-shrink:0;
    transition:var(--ease);
}
.eb-contact-lbl { font-size:.61rem; color:var(--t3); font-weight:500; line-height:1.2; }
.eb-contact-val { font-size:.75rem; color:var(--t2); font-weight:600; line-height:1.2; }

/* Sidebar footer */
.eb-sb-footer {
    padding:.85rem 1.2rem 1.4rem;
    text-align:center;
    border-top:1px solid rgba(255,255,255,.035);
    margin-top:.2rem;
}
.eb-sb-footer-text {
    font-size:.6rem; color:var(--t3);
    line-height:1.75;
    letter-spacing:.01em;
}
.eb-sb-footer-dot { color:rgba(0,200,255,.3); }

/* =============================================================
   BUTTONS
============================================================= */
.stButton > button {
    background:linear-gradient(135deg,#006E96,#004E7A) !important;
    color:#fff !important; border:none !important;
    border-radius:var(--r-sm) !important;
    font-weight:600 !important;
    font-family:'Inter',sans-serif !important;
    font-size:.84rem !important;
    transition:var(--ease) !important;
    box-shadow:0 4px 18px rgba(0,110,150,.24) !important;
    letter-spacing:.01em !important;
    padding:.55rem 1.2rem !important;
}
.stButton > button:hover {
    transform:translateY(-2px) !important;
    box-shadow:0 8px 30px rgba(0,200,255,.36) !important;
    background:linear-gradient(135deg,#009ACC,#0068B0) !important;
}
.stButton > button:active {
    transform:translateY(0) !important;
}
.stButton > button[kind="primary"] {
    background:linear-gradient(135deg,#00C0F8 0%,#9B4FEE 100%) !important;
    box-shadow:0 4px 24px rgba(0,200,255,.3), 0 0 0 0 rgba(0,200,255,.4) !important;
    font-size:.9rem !important;
    padding:.62rem 1.4rem !important;
    letter-spacing:.015em !important;
    font-weight:700 !important;
}
.stButton > button[kind="primary"]:hover {
    box-shadow:0 8px 40px rgba(0,200,255,.5) !important;
    transform:translateY(-2px) !important;
    background:linear-gradient(135deg,#10CEFF 0%,#AA5FF8 100%) !important;
}

.stDownloadButton > button {
    background:linear-gradient(135deg,#00C0F8 0%,#9B4FEE 100%) !important;
    color:#fff !important; border:none !important;
    border-radius:var(--r-sm) !important;
    font-weight:700 !important; font-size:.88rem !important;
    box-shadow:0 4px 24px rgba(0,200,255,.3) !important;
    transition:var(--ease) !important;
    padding:.58rem 1.3rem !important;
    letter-spacing:.01em !important;
}
.stDownloadButton > button:hover {
    transform:translateY(-2px) !important;
    box-shadow:0 8px 40px rgba(0,200,255,.5) !important;
}

/* =============================================================
   FILE UPLOADER OVERRIDE
============================================================= */
[data-testid="stFileUploader"] {
    background:rgba(0,200,255,.018) !important;
    border:2px dashed rgba(0,200,255,.22) !important;
    border-radius:var(--r-md) !important;
    transition:var(--ease) !important;
}
[data-testid="stFileUploader"]:hover {
    border-color:rgba(0,200,255,.48) !important;
    background:rgba(0,200,255,.038) !important;
}
[data-testid="stFileUploaderDropzone"] { background:transparent !important; }
[data-testid="stFileUploaderDropzoneInstructions"] p,
[data-testid="stFileUploaderDropzoneInstructions"] span { color:var(--t2) !important; }

/* =============================================================
   MISC STREAMLIT OVERRIDES
============================================================= */
hr { border-color:rgba(255,255,255,.045) !important; }

[data-testid="stExpander"] {
    background:var(--glass) !important;
    border:1px solid var(--glass-bd) !important;
    border-radius:var(--r-md) !important;
}
[data-testid="stExpander"] > summary { color:var(--t2) !important; font-size:.81rem !important; }

[data-testid="stAlert"] { border-radius:var(--r-sm) !important; }
.stCodeBlock, code { background:rgba(255,255,255,.035) !important; border-radius:var(--r-sm) !important; }
.stCaption, [data-testid="stCaption"] { color:var(--t3) !important; }
[data-testid="stSpinner"] svg { stroke:var(--cyan) !important; }

[data-testid="stStatusWidget"] {
    background:var(--glass) !important;
    border:1px solid var(--glass-bd) !important;
    border-radius:var(--r-md) !important;
}

h1,h2,h3,h4 { font-family:'Space Grotesk',sans-serif !important; color:var(--t1) !important; }
[data-testid="stHorizontalBlock"] > div { padding:0 .3rem !important; }
.stRadio label { color:var(--t2) !important; transition:var(--ease) !important; }

/* Dataframe */
[data-testid="stDataFrame"] { border-radius:var(--r-md) !important; overflow:hidden !important; }
[data-testid="stDataFrame"] th { background:rgba(0,200,255,.06) !important; color:var(--t2) !important; font-size:.72rem !important; text-transform:uppercase !important; letter-spacing:.04em !important; }
[data-testid="stDataFrame"] td { color:var(--t1) !important; font-size:.79rem !important; }

/* Info/warning/error alerts */
[data-testid="stAlert"][data-baseweb="notification"] {
    border-radius:var(--r-sm) !important;
    font-size:.82rem !important;
}

/* Radio button styling */
.stRadio > label { font-size:.82rem !important; color:var(--t2) !important; }
[data-testid="stRadio"] { margin-top:.15rem !important; }

/* Spacing utility */
.eb-spacer-sm { height:.5rem; }
.eb-spacer-md { height:1rem; }

</style>
"""


# ==============================================================================
def get_navbar_html(ai_status: str = "AI Ready") -> str:
    """Return the sticky glass navbar HTML with the EnergyBae logo."""
    logo_src = _logo_b64()
    if logo_src:
        logo_html = f'<img src="{logo_src}" alt="EnergyBae" class="eb-nav-logo"/>'
    else:
        logo_html = '<div class="eb-nav-logo-fb">&#9889;</div>'

    return (
        '<div class="eb-nav">'
        f'<div class="eb-nav-brand">{logo_html}'
        '<span class="eb-nav-wordmark">EnergyBae</span>'
        '</div>'
        '<div class="eb-nav-links">'
        '<span class="eb-nav-link active">Dashboard</span>'
        '<span class="eb-nav-link">Upload</span>'
        '<span class="eb-nav-link">Analytics</span>'
        '</div>'
        '<div class="eb-nav-right">'
        '<div class="eb-status-pill">'
        f'<div class="eb-status-dot"></div>{ai_status}'
        '</div>'
        '</div>'
        '</div>'
    )


def get_logo_b64() -> str:
    """Public accessor for the base64 logo URI."""
    return _logo_b64()
