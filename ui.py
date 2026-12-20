import base64
import io
import math

import pandas as pd
from pathlib import Path

import streamlit as st

import db

ACCENT = "#32CFC0"
PALETTE = ["#32CFC0", "#FBBF24", "#F87171", "#A78BFA", "#20AA91"]
GRID = "rgba(148,163,184,.18)"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.stApp, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label,
.stApp input, .stApp textarea, .stApp button { font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif; }
html, body, [data-testid="stAppViewContainer"] {
  background: #070D12 !important;
}
.stApp {
  background-color: #070D12 !important;
  background-image:
    linear-gradient(rgba(7,13,18,.78), rgba(7,13,18,.78)),
    url("data:image/webp;base64,__ORCA_LIQUID_BG__"),
    radial-gradient(ellipse at 12% 8%, rgba(32,170,145,.105) 0%, rgba(32,170,145,0) 38%),
    radial-gradient(ellipse at 88% 24%, rgba(50,207,192,.075) 0%, rgba(50,207,192,0) 34%),
    radial-gradient(ellipse at 52% 100%, rgba(20,109,101,.075) 0%, rgba(20,109,101,0) 42%) !important;
  background-position: center center, center center, center, center, center !important;
  background-size: cover, cover, auto, auto, auto !important;
  background-repeat: no-repeat, no-repeat, no-repeat, no-repeat, no-repeat !important;
  background-attachment: fixed !important;
}
[data-testid="stMain"], [data-testid="stMainBlockContainer"] { background: transparent !important; }
[data-testid="stMain"], [data-testid="stMainBlockContainer"] { background: transparent !important; }
[data-testid="stHeader"] { background: rgba(7,13,18,.78) !important; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 5rem; padding-bottom: 3rem; max-width: 1280px; }

/* smooth transitions between pages and sections */
@keyframes ofade { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
[data-testid="stMainBlockContainer"] { animation: ofade .35s ease-out; }
[data-testid="stElementContainer"] { animation: ofade .3s ease-out; }

.pg-title { font-size: 1.9rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.1; }
.pg-sub { opacity: .6; margin: .3rem 0 1.4rem 0; font-size: .95rem; }
h4 { font-weight: 700; letter-spacing: -0.01em; }

/* dark cards: each one sets its own background AND text colour, so it is readable on any theme */
.card, .tile, [data-testid="stMetric"] {
  background: #111C25; color: #F8FAFC; border: 1px solid #23343C; border-radius: 20px;
  box-shadow: 0 10px 30px rgba(0,0,0,.22); }
.card { padding: 20px 22px; }
[data-testid="stMetric"] { padding: 18px 20px; min-height: 112px; }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p { color: #94A3B8 !important; font-size: .74rem; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] div { color: #FFFFFF !important; font-weight: 800; letter-spacing: -0.02em; overflow-wrap: break-word !important; word-wrap: break-word !important; white-space: normal !important; overflow: visible !important; }
[data-testid="stMetric"] { overflow: visible !important; }
[data-testid="stMetricDelta"], [data-testid="stMetricDelta"] div { color: #94A3B8 !important; }
[data-testid="stExpander"] { border-radius: 16px; overflow: hidden; }
[data-testid="stDataFrame"] { border-radius: 16px; overflow: hidden; border: 1px solid rgba(148,163,184,.25); }
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button { border-radius: 12px; font-weight: 600; padding: .5rem 1.15rem; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] { background: #32CFC0 !important; color: #070D12 !important; border: 1px solid #32CFC0 !important; }
.stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover { background: #5BE0D2 !important; color: #070D12 !important; border-color: #5BE0D2 !important; }
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] { border-radius: 12px !important; }


.stFormSubmitButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] button,
button[kind="primary"] {
  background: #32CFC0 !important;
  color: #071216 !important;
  border: 1px solid #32CFC0 !important;
  box-shadow: 0 0 0 1px rgba(50,207,192,.12) !important;
}
.stFormSubmitButton > button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] button:hover,
button[kind="primary"]:hover {
  background: #5BE0D2 !important;
  border-color: #5BE0D2 !important;
  color: #071216 !important;
}

/* dashboard tiles (the whole tile is a link to its page) */
[class*="st-key-tile_"] { position: relative; gap: 0 !important; }
[class*="st-key-tile_"] [data-testid="stElementContainer"] { animation: none; }
[class*="st-key-tile_"] > [data-testid="stElementContainer"]:last-child { position: static !important; height: 0; margin: 0 !important; padding: 0 !important; overflow: visible; }
[class*="st-key-tile_"] [data-testid="stPageLink"] { position: static !important; height: 0; overflow: visible; }
[class*="st-key-tile_"] a { position: absolute; inset: 0; opacity: 0; z-index: 5; border-radius: 20px; }
.tile { padding: 18px 20px; min-height: 124px; transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease; }
[class*="st-key-tile_"]:hover .tile { transform: translateY(-3px); border-color: #32CFC0; box-shadow: 0 16px 34px rgba(50,207,192,.16); }
.tl { color: #94A3B8; font-size: .74rem; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; }
.tv { color: #FFFFFF; font-size: 1.65rem; font-weight: 800; letter-spacing: -0.02em; margin-top: .35rem; line-height: 1.15;
  overflow-wrap: break-word; word-wrap: break-word; white-space: normal !important; overflow: visible !important; }
.ts { color: #94A3B8; font-size: .82rem; margin-top: .45rem; overflow-wrap: break-word; word-wrap: break-word; white-space: normal !important; overflow: visible !important; }

/* primary tile: dark text on a restrained premium turquoise gradient */
.tile-important { background: linear-gradient(135deg, #32CFC0 0%, #20AA91 100%) !important; border-color: rgba(91,224,210,.72) !important; }
.tile-important .tl { color: #070D12 !important; }
.tile-important .tv { color: #070D12 !important; }
.tile-important .ts { color: #070D12 !important; }
[class*="st-key-tile_"]:hover .tile-important { border-color: #A1E8D8 !important; box-shadow: 0 16px 34px rgba(50,207,192,.18); }

/* compact tiles: smaller for count values that don't need much space */
.tile-compact { padding: 12px 14px !important; min-height: 96px !important; }
.tile-compact .tl { font-size: .68rem !important; }
.tile-compact .tv { font-size: 1.35rem !important; }
.tile-compact .ts { font-size: .72rem !important; margin-top: .3rem !important; }

/* Mobile layout: full-width content; navigation opens only when requested. */
@media (max-width: 768px) {
  html, body, [data-testid="stAppViewContainer"], .stApp { overflow-x: hidden !important; }
  [data-testid="stMain"] {
    width: 100% !important;
    max-width: 100% !important;
    min-width: 0 !important;
    margin-left: 0 !important;
    box-sizing: border-box !important;
    overflow-x: hidden !important;
  }
  [data-testid="stMainBlockContainer"], .block-container {
    width: 100% !important;
    max-width: none !important;
    min-width: 0 !important;
    box-sizing: border-box !important;
    padding: 4.25rem .85rem 2rem !important;
  }
  .pg-title { font-size: clamp(1.35rem, 5vw, 1.8rem) !important; overflow-wrap: anywhere !important; }
  .pg-sub { font-size: .88rem !important; overflow-wrap: anywhere !important; }
  [class*="st-key-tile_"], .tile, .card, [data-testid="stMetric"] {
    width: 100% !important;
    max-width: 100% !important;
    min-width: 0 !important;
    box-sizing: border-box !important;
  }
  .tv, [data-testid="stMetricValue"], [data-testid="stMetricValue"] div {
    font-size: clamp(1.25rem, 5vw, 1.65rem) !important;
    overflow-wrap: anywhere !important;
  }
  div[role="radiogroup"][aria-label="Section"] {
    flex-wrap: nowrap !important;
    justify-content: flex-start !important;
    max-width: 100% !important;
    overflow-x: auto !important;
    overflow-y: hidden !important;
    border-radius: 16px !important;
    scrollbar-width: none !important;
    -webkit-overflow-scrolling: touch;
  }
  div[role="radiogroup"][aria-label="Section"]::-webkit-scrollbar { display: none !important; }
  div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"] {
    flex: 0 0 auto !important;
    white-space: nowrap !important;
  }
  [data-testid="stDataFrame"], [data-testid="stTable"] {
    max-width: 100% !important;
    overflow-x: auto !important;
  }
  .pnl-card { max-width: 100% !important; overflow-x: auto !important; }
  .pnl-cols, .pnl-row { min-width: 430px !important; }
  input, textarea, [data-baseweb="select"], [data-baseweb="input"] {
    max-width: 100% !important;
    box-sizing: border-box !important;
  }
  [data-testid="stHorizontalBlock"] {
    flex-wrap: wrap !important;
    gap: .65rem !important;
  }
  [data-testid="stColumn"] {
    min-width: 100% !important;
    flex: 1 1 100% !important;
    width: 100% !important;
  }
}
 
/* profit & loss card */
.pnl-card { padding: 22px 24px 8px; }
.pnl-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }
.pnl-title { font-size: 1.05rem; font-weight: 800; color: #F8FAFC; letter-spacing: -0.01em; }
.pnl-badge { background: rgba(50,207,192,.14); color: #A1E8D8; font-size: .68rem; font-weight: 700;
  text-transform: uppercase; letter-spacing: .05em; padding: .32rem .75rem; border-radius: 999px; white-space: nowrap; }
.pnl-cols, .pnl-row { display: grid; grid-template-columns: 1fr 150px 86px; align-items: center; column-gap: .6rem; }
.pnl-cols { padding: 0 .5rem .6rem; }
.pnl-cols span { color: #64748B; font-size: .67rem; font-weight: 700; text-transform: uppercase; letter-spacing: .07em; }
.pnl-cols .pnl-amt, .pnl-cols .pnl-pct { text-align: right; }
.pnl-row { padding: .9rem .5rem; border-bottom: 1px solid rgba(148,163,184,.09); font-weight: 600; font-size: .93rem; border-radius: 10px; }
.pnl-rows .pnl-row:last-child { border-bottom: none; }
.pnl-row.hl { background: rgba(22,32,50,.75); font-weight: 700; margin: 3px 0; }
.pnl-row.hl.hb { background: rgba(30,38,64,.6); }
.pnl-row .pnl-amt, .pnl-row .pnl-pct { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.t-ink { color: #FFFFFF; } .t-muted { color: #94A3B8; } .t-amber { color: #FBBF24; } .t-green { color: #34D399; }
.t-rose { color: #F87171; } .t-cyan { color: #32CFC0; } .t-purple { color: #C084FC; } .t-blue { color: #60A5FA; }

/* donut chart legend */
.dchip-row { display: flex; align-items: center; justify-content: space-between; padding: .6rem .3rem;
  border-bottom: 1px solid rgba(148,163,184,.09); font-size: .86rem; }
.dchip-row:last-child { border-bottom: none; }
.dchip-left { display: flex; align-items: center; gap: .6rem; color: #E2E8F0; font-weight: 600; }
.dchip-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.dchip-val { color: #F8FAFC; font-weight: 700; font-variant-numeric: tabular-nums; }
.dchip-pct { color: #64748B; font-size: .76rem; margin-left: .45rem; }

/* Main page tabs — restrained turquoise active state with dark inactive tabs. */
[data-testid="stTopNav"] {
  align-items: center !important;
  padding: .1rem .25rem !important;
  background: rgba(17,24,39,.55) !important;
  border: 1px solid rgba(148,163,184,.14) !important;
  border-radius: 999px !important;
  box-shadow: 0 6px 18px rgba(2,6,23,.16), inset 0 1px 0 rgba(255,255,255,.04) !important;
  gap: 0 !important;
}
[data-testid="stTopNavLink"],
[data-testid="stTopNavDropdownLink"] {
  --chip: #32CFC0; --chip-rgb: 50,207,192;
  align-items: center !important;
  gap: 0 !important;
  min-height: 1.6rem !important;
  margin: 0 !important;
  padding: .12rem .45rem !important;
  border: none !important;
  border-radius: 0 !important;
  background: transparent !important;
  box-shadow: none !important;
  color: #94A3B8 !important;
  text-decoration: none !important;
  font-weight: 600 !important;
  transition: all .18s ease !important;
  white-space: nowrap !important;
  overflow: hidden !important;
  text-overflow: ellipsis !important;
  font-size: .78rem !important;
}
[data-testid="stTopNavLink"]:first-child,
[data-testid="stTopNavDropdownLink"]:first-child {
  border-radius: 999px 0 0 999px !important;
}
[data-testid="stTopNavLink"]:last-child,
[data-testid="stTopNavDropdownLink"]:last-child {
  border-radius: 0 999px 999px 0 !important;
}
[data-testid="stTopNavLink"]:hover,
[data-testid="stTopNavDropdownLink"]:hover {
  background: rgba(50,207,192,.08) !important;
  color: #F8FAFC !important;
}
[data-testid="stTopNavLink"][aria-current="page"],
[data-testid="stTopNavDropdownLink"][aria-current="page"] {
  border-radius: 999px !important;
  background: #32CFC0 !important;
  color: #070D12 !important;
  box-shadow: 0 0 0 1px rgba(50,207,192,.25), inset 0 1px 0 rgba(255,255,255,.2) !important;
}
[data-testid="stTopNavLink"]:focus-visible,
[data-testid="stTopNavDropdownLink"]:focus-visible {
  outline: 2px solid #32CFC0 !important;
  outline-offset: 2px !important;
}
[data-testid="stTopNavLink"] *,
[data-testid="stTopNavDropdownLink"] * { color: inherit !important; }
[data-testid="stTopNavLink"][aria-current="page"] *,
[data-testid="stTopNavDropdownLink"][aria-current="page"] * { color: #070D12 !important; }
[data-testid="stTopNavLink"] p,
[data-testid="stTopNavDropdownLink"] p {
  margin: 0 !important; font-size: .85rem !important; font-weight: 700 !important;
  letter-spacing: -.01em !important; line-height: 1.15 !important;
}
[data-testid="stTopNavLink"] [data-testid="stIconMaterial"],
[data-testid="stTopNavDropdownLink"] [data-testid="stIconMaterial"] {
  display: none !important;
}
[data-testid="stTopNavSection"] {
  min-height: 2.2rem !important; margin: 0 !important;
  padding: .32rem 1rem !important; border: none !important;
  border-radius: 0 !important; background: transparent !important; color: #94A3B8 !important;
  box-shadow: none !important;
  font-weight: 600 !important;
}
[data-testid="stTopNavSection"]:first-child {
  border-radius: 999px 0 0 999px !important;
}
[data-testid="stTopNavSection"]:last-child {
  border-radius: 0 999px 999px 0 !important;
}
[data-testid="stTopNavSection"]:hover {
  background: rgba(50,207,192,.08) !important;
  color: #F8FAFC !important;
}
[data-testid="stTopNavPopoverBody"] {
  padding: .35rem !important; border: 1px solid #23343C !important; border-radius: 16px !important;
  background: #101B24 !important; box-shadow: 0 22px 48px rgba(2,6,23,.45) !important;
}
[data-testid="stTopNavDropdownLink"] { width: 100% !important; margin-left: 0 !important; margin-right: 0 !important; }

/* Sub-tab switcher — single capsule with a premium turquoise active state. */
div[role="radiogroup"][aria-label="Section"] {
  display: flex !important; flex-wrap: wrap !important; gap: 0 !important;
  padding: 2px !important; background: rgba(17,24,39,.6) !important;
  border: 1px solid rgba(148,163,184,.14) !important; border-radius: 999px !important;
  box-shadow: 0 6px 18px rgba(2,6,23,.16), inset 0 1px 0 rgba(255,255,255,.04) !important;
  overflow: visible !important;
}
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"] {
  --chip: #32CFC0; --chip-rgb: 50,207,192;
  flex: 0 1 auto !important; height: auto !important; min-height: 2.2rem !important;
  border-radius: 0 !important; margin: 0 !important;
  border: none !important;
  background: transparent !important;
  color: #94A3B8 !important; font-weight: 650 !important;
  padding: .32rem 1rem !important;
  box-shadow: none !important;
  transition: all .18s ease !important;
}
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"]:first-child {
  border-radius: 999px 0 0 999px !important;
}
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"]:last-child {
  border-radius: 0 999px 999px 0 !important;
}
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"] p {
  color: inherit !important; margin: 0 !important; font-weight: 650 !important; font-size: .85rem !important;
}
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"] [data-testid="stIconMaterial"] {
  display: none !important;
}
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"]:hover,
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"][data-hovered] {
  background: rgba(50,207,192,.08) !important;
  color: #F8FAFC !important;
}
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"][aria-checked="true"],
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"][data-selected] {
  border-radius: 999px !important;
  background: #32CFC0 !important;
  color: #070D12 !important;
  box-shadow: 0 0 0 1px rgba(50,207,192,.25), inset 0 1px 0 rgba(255,255,255,.2) !important;
  padding: .32rem .55rem !important;
}
div[role="radiogroup"][aria-label="Section"] button[data-variant="segmented_control"][data-focus-visible] {
  outline: 2px solid #32CFC0 !important; outline-offset: 2px !important;
}

/* ORCA custom sidebar base. Width and navigation states are set by sidebar_layout(). */
[data-testid="stSidebar"] {
  background: #070D12 !important;
  border-right: 1px solid #23343C !important;
}
[data-testid="stSidebarNav"],
[data-testid="stSidebarCollapseButton"] {
  display: none !important;
}
/* Sidebar content must scroll so lower controls remain reachable on desktop and mobile. */
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"] {
  height: 100% !important;
  max-height: 100% !important;
  overflow-y: auto !important;
  overflow-x: hidden !important;
  box-sizing: border-box !important;
  padding-bottom: 1.5rem !important;
}
.st-key-orca_sidebar_actions {
  display: block !important;
  width: 100% !important;
  padding: .25rem 0 .75rem 0 !important;
  margin-top: .25rem !important;
  visibility: visible !important;
}
.st-key-orca_sidebar_actions [data-testid="stButton"],
.st-key-orca_sidebar_actions [data-testid="stDownloadButton"],
.st-key-orca_sidebar_actions [data-testid="stButton"] button,
.st-key-orca_sidebar_actions [data-testid="stDownloadButton"] button {
  width: 100% !important;
  visibility: visible !important;
}
</style>
"""


def inject_css():
    """Inject the theme and the supplied, softened liquid-wave backdrop."""
    asset = Path(__file__).resolve().parent / "assets" / "orca_liquid_bg.webp.b64"
    try:
        bg_b64 = asset.read_text(encoding="ascii").strip()
    except OSError:
        bg_b64 = ""
    css = CSS.replace("__ORCA_LIQUID_BG__", bg_b64)
    st.markdown(css, unsafe_allow_html=True)


def sidebar_layout(expanded=False):
    """Show only a floating expander while collapsed; reveal the full menu on demand."""
    width = "260px" if expanded else "0px"
    compact_rules = "" if expanded else """
      [data-testid="stSidebar"] .st-key-orca_nav_items,
      [data-testid="stSidebar"] .st-key-orca_nav_header [data-testid="stMarkdownContainer"] {
        display: none !important;
      }
      [data-testid="stSidebar"] .st-key-orca_nav_header {
        position: fixed !important;
        left: 0 !important;
        top: 42% !important;
        width: 3.25rem !important;
        z-index: 1100 !important;
        margin: 0 !important;
      }
      [data-testid="stSidebar"] .st-key-orca_nav_header [data-testid="stButton"] {
        width: 3.25rem !important;
      }
      [data-testid="stSidebar"] .st-key-orca_nav_header [data-testid="stButton"] button {
        width: 3.1rem !important;
        min-width: 3.1rem !important;
        min-height: 3.5rem !important;
        margin: 0 !important;
        padding: .5rem !important;
        justify-content: center !important;
        border: 1px solid #263B43 !important;
        border-radius: 0 16px 16px 0 !important;
        background: #111C25 !important;
        color: #CBD5E1 !important;
        box-shadow: 0 8px 24px rgba(0,0,0,.28) !important;
      }
    """
    st.markdown(f"""
    <style>
      [data-testid="stSidebar"] {{
        width: {width} !important;
        min-width: {width} !important;
        max-width: {width} !important;
        flex: 0 0 {width} !important;
        visibility: visible !important;
        transform: none !important;
        overflow: visible !important;
        background: #070D12 !important;
        border-right: {("1px solid #23343C" if expanded else "0")} !important;
        transition: width .2s ease, min-width .2s ease, max-width .2s ease !important;
        z-index: 1050 !important;
      }}
      [data-testid="stSidebar"] > div:first-child {{
        width: {width} !important;
        min-width: {width} !important;
        overflow: visible !important;
      }}
      [data-testid="stSidebarNav"],
      [data-testid="stSidebarCollapseButton"] {{
        display: none !important;
      }}
      .st-key-orca_nav_header {{
        margin: .15rem 0 .85rem 0;
      }}
      .st-key-orca_nav_header [data-testid="stMarkdownContainer"] p {{
        color: #F8FAFC !important;
        font-size: 1.05rem !important;
        font-weight: 800 !important;
        letter-spacing: .08em !important;
        margin: .3rem 0 .8rem .25rem !important;
      }}
      .st-key-orca_nav_header [data-testid="stButton"] {{
        width: 100% !important;
      }}
      .st-key-orca_nav_header [data-testid="stButton"] button {{
        width: 100% !important;
        min-height: 2.75rem !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: .5rem !important;
        padding: .55rem .75rem !important;
        border: 1px solid #263B43 !important;
        border-radius: 12px !important;
        background: #111C25 !important;
        color: #CBD5E1 !important;
        box-shadow: none !important;
        font-family: inherit !important;
        font-size: .88rem !important;
        font-weight: 600 !important;
        letter-spacing: normal !important;
        line-height: 1.2 !important;
        text-align: center !important;
      }}
      .st-key-orca_nav_header [data-testid="stButton"] button p {{
        margin: 0 !important;
        padding: 0 !important;
        color: inherit !important;
        font-family: inherit !important;
        font-size: .88rem !important;
        font-weight: 600 !important;
        letter-spacing: normal !important;
        line-height: 1.2 !important;
        text-align: center !important;
      }}
      .st-key-orca_nav_header [data-testid="stButton"] button [data-testid="stIconMaterial"] {{
        color: inherit !important;
        font-size: 1.1rem !important;
        font-variation-settings: "FILL" 0, "wght" 450, "GRAD" 0, "opsz" 24 !important;
        margin: 0 !important;
      }}
      .st-key-orca_nav_header [data-testid="stButton"] button:hover {{
        border-color: rgba(50,207,192,.5) !important;
        color: #32CFC0 !important;
        background: rgba(50,207,192,.07) !important;
      }}
      .st-key-orca_nav_items {{
        display: flex;
        flex-direction: column;
        gap: .35rem;
      }}
      .st-key-orca_nav_items [data-testid="stButton"] {{
        width: 100%;
      }}
      .st-key-orca_nav_items [data-testid="stButton"] button {{
        width: 100% !important;
        min-height: 2.85rem !important;
        justify-content: flex-start !important;
        border: 1px solid transparent !important;
        border-radius: 11px !important;
        background: transparent !important;
        color: #94A3B8 !important;
        box-shadow: none !important;
        padding: .55rem .75rem !important;
        font-weight: 600 !important;
        transition: background .16s ease, color .16s ease, border-color .16s ease !important;
      }}
      .st-key-orca_nav_items [data-testid="stButton"] button:hover {{
        background: rgba(148,163,184,.09) !important;
        color: #F8FAFC !important;
        border-color: rgba(148,163,184,.12) !important;
      }}
      [class*="st-key-orca_nav_item_active_"] [data-testid="stButton"] button {{
        background: rgba(50,207,192,.12) !important;
        color: #32CFC0 !important;
        border-color: rgba(50,207,192,.22) !important;
        box-shadow: inset 3px 0 0 #32CFC0 !important;
      }}
      [class*="st-key-orca_nav_item_active_"] [data-testid="stButton"] button:hover {{
        background: rgba(50,207,192,.16) !important;
        color: #32CFC0 !important;
      }}
      .st-key-orca_nav_items [data-testid="stButton"] button [data-testid="stIconMaterial"] {{
        color: inherit !important;
        font-size: 1.3rem !important;
        font-variation-settings: "FILL" 0, "wght" 450, "GRAD" 0, "opsz" 24 !important;
      }}
      .st-key-orca_nav_items [data-testid="stButton"] button p {{
        color: inherit !important;
        font-size: .88rem !important;
        font-weight: 600 !important;
      }}
      .st-key-orca_nav_items [class*="st-key-orca_nav_item_"] {{
        margin: 0 !important;
        padding: 0 !important;
        background: transparent !important;
        border: 0 !important;
        box-shadow: none !important;
      }}
      {compact_rules}
      @media (max-width: 768px) {{
        [data-testid="stSidebar"] {{
          position: fixed !important;
          left: 0 !important;
          top: 0 !important;
          height: 100dvh !important;
          width: {("min(260px, 86vw)" if expanded else "0px")} !important;
          min-width: {("min(260px, 86vw)" if expanded else "0px")} !important;
          max-width: {("min(260px, 86vw)" if expanded else "0px")} !important;
          flex: 0 0 {("min(260px, 86vw)" if expanded else "0px")} !important;
          z-index: 1050 !important;
        }}
        [data-testid="stSidebar"] > div:first-child {{
          width: {("min(260px, 86vw)" if expanded else "0px")} !important;
          min-width: {("min(260px, 86vw)" if expanded else "0px")} !important;
          height: 100% !important;
        }}
      }}
    </style>
    """, unsafe_allow_html=True)


def header(title, subtitle=""):
    st.markdown('<div class="pg-title">' + title + '</div><div class="pg-sub">' + subtitle + '</div>',
                unsafe_allow_html=True)
    msg = st.session_state.pop("flash", None)
    if msg:
        st.success(msg, icon="✅")


def money(x, d=0):
    try:
        return f"{float(x):,.{d}f}"
    except (TypeError, ValueError):
        return "-"


def fmt(df, cols, d=0):
    out = df.copy()
    for c in cols:
        if c in out.columns:
            out[c] = out[c].map(lambda v: "" if pd.isna(v) else f"{float(v):,.{d}f}")
    return out


# ------------------------------------------------------------------ navigation
SECTION_ICONS = {
    "New Invoice": "post_add",
    "Invoices": "receipt_long",
    "Sale Orders": "assignment",
    "Payments": "payments",
    "Finished Goods": "inventory_2",
    "Raw Materials": "layers",
    "Batches": "inventory",
    "Recipe": "menu_book",
    "Production": "factory",
    "Damages": "warning",
    "Suppliers": "local_shipping",
    "Purchases": "shopping_bag",
    "Supplier Payments": "account_balance_wallet",
    "Plant Expenses": "payments",
    "Owner Draws": "person",
    "By Category": "bar_chart",
    "Sales By Products": "bar_chart",
    "Profit and Loss Using Cost of Goods Sold": "account_balance",
}


def _section_label(option):
    """Display-only label: plain option text, no icons on tabs."""
    return option


def sections(options, key, default=None):
    """Tab-like switcher that remembers its choice, and can be switched from code."""
    gk = "goto_" + key
    if gk in st.session_state:
        target = st.session_state.pop(gk)
        if target in options:
            st.session_state[key] = target
    if st.session_state.get(key) not in options:
        st.session_state[key] = default or options[0]
    try:
        sel = st.segmented_control("Section", options, key=key, format_func=_section_label,
                                   label_visibility="collapsed")
    except AttributeError:
        sel = st.radio("Section", options, key=key, format_func=_section_label,
                       horizontal=True, label_visibility="collapsed")
    return sel if sel in options else (default or options[0])


def goto(key, option):
    st.session_state["goto_" + key] = option


# ---------------------------------------------------------------------- tiles
def tile(key, label, value, sub, target, important=False, compact=False):
    cls = "tile"
    if important:
        cls += " tile-important"
    if compact:
        cls += " tile-compact"
    with st.container(key="tile_" + key):
        st.markdown('<div class="' + cls + '"><div class="tl">' + label + '</div><div class="tv">' + value +
                    '</div><div class="ts">' + sub + '</div></div>', unsafe_allow_html=True)
        st.page_link(target, label="Open")


# ------------------------------------------------------------------ invoice PDF
COMPANY = {
    "name": "Orca Water Business",
    "address": "Mohalla Ahmad Nagar, Near Sabzi Mandi, Narowal",
    "phone": "03088949658",
    "email": "orcawatercompany@gmail.com",
}


def _s(val, default=""):
    """Safe string extraction from possibly-NaN pandas values."""
    if val is None:
        return default
    try:
        if pd.isna(val):
            return default
    except (TypeError, ValueError):
        pass
    return str(val)


def _n(val, default=0.0):
    """Safe numeric extraction from possibly-NaN pandas values."""
    if val is None:
        return default
    try:
        v = float(val)
        if pd.isna(v):
            return default
        return v
    except (TypeError, ValueError, OverflowError):
        return default


def invoice_pdf_bytes(inv_row, lines_df, cust_row):
    """Generate a professional invoice PDF (reportlab) matching the printed
    invoice layout: company header, INVOICE title, Bill To, invoice meta,
    line-item table, totals, payment status and signature.

    Uses Poppins font. Properly aligned layout.
    Returns PDF bytes ready for st.download_button.
    """
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable)
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    # ---------- register Poppins fonts ----------
    FONT_DIR = "/home/user/fonts"
    pdfmetrics.registerFont(TTFont("Poppins", FONT_DIR + "/Poppins-Regular.ttf"))
    pdfmetrics.registerFont(TTFont("Poppins-Bold", FONT_DIR + "/Poppins-Bold.ttf"))

    buf = io.BytesIO()
    # Square 1:1 ratio page size
    doc = SimpleDocTemplate(buf, pagesize=(792, 792),
                            leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=15 * mm, bottomMargin=18 * mm,
                            title="Invoice " + str(inv_row.get("invoice_no")),
                            author=COMPANY["name"])

    # ---------- custom styles (all Poppins) ----------
    title_style = ParagraphStyle(
        "InvoiceTitle", fontName="Poppins-Bold", fontSize=24, leading=28,
        alignment=TA_CENTER, textColor=colors.black)
    h_style = ParagraphStyle(
        "InvoiceHead", fontName="Poppins-Bold", fontSize=9.5, leading=12,
        textColor=colors.white)
    cell_style = ParagraphStyle(
        "InvoiceCell", fontName="Poppins", fontSize=9, leading=12,
        textColor=colors.black)
    cell_bold = ParagraphStyle(
        "InvoiceCellBold", fontName="Poppins-Bold", fontSize=9, leading=12,
        textColor=colors.black)
    right_style = ParagraphStyle(
        "InvoiceRight", parent=cell_style, alignment=TA_RIGHT)
    right_bold = ParagraphStyle(
        "InvoiceRightBold", parent=cell_bold, alignment=TA_RIGHT)
    bill_label_style = ParagraphStyle(
        "BillLabel", fontName="Poppins-Bold", fontSize=10, leading=13,
        textColor=colors.HexColor("#1f3864"))
    bill_val_style = ParagraphStyle(
        "BillVal", fontName="Poppins", fontSize=9.5, leading=13,
        textColor=colors.black)
    meta_label_style = ParagraphStyle(
        "MetaLabel", fontName="Poppins-Bold", fontSize=9, leading=12,
        textColor=colors.white)
    meta_val_style = ParagraphStyle(
        "MetaVal", fontName="Poppins-Bold", fontSize=9.5, leading=12,
        textColor=colors.black)
    pay_status_style = ParagraphStyle(
        "PayStatus", fontName="Poppins-Bold", fontSize=10, leading=13,
        alignment=TA_LEFT, textColor=colors.HexColor("#c62828"))
    sig_style = ParagraphStyle(
        "InvoiceSig", fontName="Poppins", fontSize=9, leading=12,
        textColor=colors.black)
    comp_name_style = ParagraphStyle(
        "CompName", fontName="Poppins-Bold", fontSize=15, leading=18,
        textColor=colors.HexColor("#1f3864"))
    comp_addr_style = ParagraphStyle(
        "CompAddr", fontName="Poppins", fontSize=8.5, leading=11,
        textColor=colors.HexColor("#333333"))

    elements = []

    # ---------- company header ----------
    comp = [
        Paragraph(COMPANY["name"], comp_name_style),
        Paragraph(COMPANY["address"], comp_addr_style),
        Paragraph("Ph: " + COMPANY["phone"] + "  ·  " + COMPANY["email"], comp_addr_style),
    ]
    elements.extend(comp)
    elements.append(Spacer(1, 8))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.black))
    elements.append(Spacer(1, 10))

    # ---------- INVOICE title ----------
    elements.append(Paragraph("INVOICE", title_style))
    elements.append(Spacer(1, 12))

    # ---------- Bill To + Invoice meta side by side ----------
    inv_no = _s(inv_row.get("invoice_no"))
    inv_date = _s(inv_row.get("invoice_date"))
    ref_no = "#" + _s(inv_row.get("id"))

    bill_to = [
        Paragraph("Bill To", bill_label_style),
        Spacer(1, 2),
        Paragraph(_s(cust_row.get("name")), bill_val_style),
        Paragraph(_s(cust_row.get("address")), bill_val_style),
        Paragraph(_s(cust_row.get("phone")), bill_val_style),
    ]

    meta_data = [
        [Paragraph("Invoice #", meta_label_style), Paragraph("Date", meta_label_style), Paragraph("Ref:", meta_label_style)],
        [Paragraph(inv_no, meta_val_style), Paragraph(inv_date, bill_val_style), Paragraph(ref_no, bill_val_style)],
    ]
    meta = Table(meta_data, colWidths=[35 * mm, 35 * mm, 30 * mm])
    meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3864")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#999999")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))

    side = Table([[bill_to, meta]], colWidths=[130 * mm, 40 * mm])
    side.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    elements.append(side)
    elements.append(Spacer(1, 12))

    # ---------- line items table ----------
    header = [Paragraph("Sr No.", h_style), Paragraph("Product", h_style),
              Paragraph("Quantity", h_style), Paragraph("Rate", h_style),
              Paragraph("Amount", h_style)]
    rows = [header]
    for i, (_, l) in enumerate(lines_df.iterrows(), start=1):
        qty = _s(l.get("Bundles")) + " Pcs"
        rate = "PKR " + money(_n(l.get("Rate (PKR)")), 2)
        amt = "PKR " + money(_n(l.get("Bundles")) * _n(l.get("Rate (PKR)")) -
                             _n(l.get("Discount (PKR)")), 2)
        rows.append([
            Paragraph(str(i), cell_style),
            Paragraph(_s(l.get("Product")), cell_style),
            Paragraph(qty, cell_style),
            Paragraph(rate, cell_style),
            Paragraph(amt, right_style),
        ])
    # totals
    subtotal = sum(_n(l.get("Bundles")) * _n(l.get("Rate (PKR)")) -
                   _n(l.get("Discount (PKR)")) for _, l in lines_df.iterrows())
    disc = _n(inv_row.get("invoice_discount"), 0.0)
    grand = subtotal - disc

    rows.append([Paragraph("", cell_style), Paragraph("", cell_style),
                 Paragraph("", cell_style), Paragraph("Subtotal", cell_bold),
                 Paragraph("PKR " + money(subtotal, 2), right_bold)])
    if disc > 0:
        rows.append([Paragraph("", cell_style), Paragraph("", cell_style),
                     Paragraph("", cell_style), Paragraph("Discount", cell_bold),
                     Paragraph("- PKR " + money(disc, 2), right_bold)])
    rows.append([Paragraph("", cell_style), Paragraph("", cell_style),
                 Paragraph("", cell_style), Paragraph("Grand Total", cell_bold),
                 Paragraph("PKR " + money(grand, 2), right_bold)])

    tbl = Table(rows, colWidths=[15 * mm, 60 * mm, 30 * mm, 35 * mm, 35 * mm],
                repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3864")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#999999")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (2, 0), (4, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(tbl)
    elements.append(Spacer(1, 16))

    # ---------- payment status ----------
    received = _n(inv_row.get("received"), 0.0)
    balance = _n(inv_row.get("balance_due"), grand - received)
    if balance <= 0.01:
        status_text = "Paid"
        status_fill = "#2e7d32"
    elif received > 0:
        status_text = "Partially Paid · Due PKR " + money(balance, 2)
        status_fill = "#f57c00"
    else:
        status_text = "Unpaid · Due PKR " + money(balance, 2)
        status_fill = "#c62828"
    elements.append(Paragraph(status_text, pay_status_style))
    elements.append(Spacer(1, 20))

    # ---------- notes ----------
    if inv_row.get("notes"):
        elements.append(Paragraph("Notes: " + str(inv_row["notes"]), cell_style))
        elements.append(Spacer(1, 12))

    # ---------- signature ----------
    sig = Table([["", ""]], colWidths=[100 * mm, 70 * mm])
    sig.setStyle(TableStyle([
        ("LINEABOVE", (1, 0), (1, 0), 0.5, colors.black),
    ]))
    elements.append(sig)
    elements.append(Spacer(1, 2))
    sig_text = Table([[Paragraph("Umer Farooq", sig_style),
                       Paragraph("Signature", sig_style)]],
                     colWidths=[100 * mm, 70 * mm])
    sig_text.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    elements.append(sig_text)

    doc.build(elements)
    return buf.getvalue()


def invoice_jpg_bytes(inv_row, lines_df, cust_row):
    """Generate a simple invoice JPG (Pillow) for quick sharing on WhatsApp etc.

    Uses Poppins font. Properly aligned layout matching the PDF.
    Returns JPG bytes ready for st.download_button.
    """
    from PIL import Image, ImageDraw, ImageFont

    W, H = 900, 900
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    FONT_DIR = "/home/user/fonts"
    def font(sz, bold=False):
        try:
            path = FONT_DIR + "/Poppins-Bold.ttf" if bold else FONT_DIR + "/Poppins-Regular.ttf"
            return ImageFont.truetype(path, sz)
        except Exception:
            return ImageFont.load_default()

    f_title = font(30, True)
    f_h = font(15, True)
    f_c = font(13)
    f_cb = font(13, True)
    f_s = font(11)
    f_sb = font(11, True)

    def text(x, y, s, fnt=f_c, fill="black", anchor=None):
        if anchor == "ra":
            d.text((x, y), s, font=fnt, fill=fill, anchor="ra")
        else:
            d.text((x, y), s, font=fnt, fill=fill)

    # ---------- company header ----------
    text(40, 35, COMPANY["name"], f_cb, "#1f3864")
    text(40, 62, COMPANY["address"], f_s)
    text(40, 82, "Ph: " + COMPANY["phone"] + "  ·  " + COMPANY["email"], f_s)

    # ---------- INVOICE title ----------
    d.text((W // 2, 120), "INVOICE", font=f_title, fill="black", anchor="ma")

    # Horizontal line below INVOICE
    d.line([30, 155, W - 30, 155], fill="black", width=1)

    # ---------- Bill To + Invoice meta side by side ----------
    y = 175
    text(40, y, "Bill To", f_cb)
    text(40, y + 24, _s(cust_row.get("name")), f_cb)
    text(40, y + 46, _s(cust_row.get("address")), f_s)
    text(40, y + 66, _s(cust_row.get("phone")), f_s)

    inv_no = _s(inv_row.get("invoice_no"))
    inv_date = _s(inv_row.get("invoice_date"))
    ref_no = "#" + _s(inv_row.get("id"))

    # Right column - Invoice meta (aligned to right side)
    meta_x = W - 200
    text(meta_x, y, "Invoice #", f_cb)
    text(meta_x, y + 24, inv_no, f_cb)
    text(meta_x + 100, y, "Date", f_cb)
    text(meta_x + 100, y + 24, inv_date, f_s)
    text(meta_x + 200, y, "Ref:", f_cb)
    text(meta_x + 200, y + 24, ref_no, f_s)

    # ---------- line items table ----------
    y += 120
    col_x = [40, 160, 560, 640, 720, 820]
    headers = ["Sr No.", "Product", "Quantity", "Rate", "Amount"]
    col_widths = [40, 120, 100, 100, 100]

    # Header row
    d.rectangle([30, y - 8, W - 30, y + 24], fill="#1f3864")
    for i, h in enumerate(headers):
        if i == len(headers) - 1:
            text(col_x[i] + col_widths[i], y, h, f_h, "white", anchor="ra")
        else:
            text(col_x[i], y, h, f_h, "white")

    y += 34
    for i, (_, l) in enumerate(lines_df.iterrows(), start=1):
        d.rectangle([30, y - 4, W - 30, y + 24], fill="#f7f8fa" if i % 2 == 0 else "white")
        text(col_x[0], y, str(i), f_s)
        text(col_x[1], y, _s(l.get("Product")), f_s)
        text(col_x[2], y, _s(l.get("Bundles")) + " Pcs", f_s)
        text(col_x[3], y, "PKR " + money(_n(l.get("Rate (PKR)")), 2), f_s)
        amt = _n(l.get("Bundles")) * _n(l.get("Rate (PKR)")) - _n(l.get("Discount (PKR)"))
        text(col_x[4] + col_widths[4], y, "PKR " + money(amt, 2), f_s, anchor="ra")
        y += 28

    # ---------- totals ----------
    subtotal = sum(_n(l.get("Bundles")) * _n(l.get("Rate (PKR)")) -
                   _n(l.get("Discount (PKR)")) for _, l in lines_df.iterrows())
    disc = _n(inv_row.get("invoice_discount"), 0.0)
    grand = subtotal - disc

    y += 12
    # Totals box on right side
    total_box_w = 180
    total_box_x = W - 30 - total_box_w
    d.rectangle([total_box_x, y - 5, W - 30, y + 75 if disc > 0 else y + 55], fill="#f2f2f2")

    text(total_box_x + 10, y + 5, "Subtotal", f_sb)
    text(W - 40, y + 5, "PKR " + money(subtotal, 2), f_sb, anchor="ra")
    if disc > 0:
        text(total_box_x + 10, y + 27, "Discount", f_sb)
        text(W - 40, y + 27, "- PKR " + money(disc, 2), f_sb, anchor="ra")
    text(total_box_x + 10, y + 47 if disc > 0 else y + 27, "Grand Total", f_cb)
    text(W - 40, y + 47 if disc > 0 else y + 27, "PKR " + money(grand, 2), f_cb, anchor="ra")

    # ---------- payment status ----------
    received = _n(inv_row.get("received"), 0.0)
    balance = _n(inv_row.get("balance_due"), grand - received)
    y2 = y + 90 if disc > 0 else y + 70
    if balance <= 0.01:
        status_text = "Paid"
        status_fill = "#2e7d32"
    elif received > 0:
        status_text = "Partially Paid · Due PKR " + money(balance, 2)
        status_fill = "#f57c00"
    else:
        status_text = "Unpaid · Due PKR " + money(balance, 2)
        status_fill = "#c62828"
    text(40, y2, status_text, f_cb, status_fill)

    # ---------- signature ----------
    y_sig = y2 + 45
    d.line([400, y_sig, W - 40, y_sig], fill="black", width=1)
    text(400, y_sig + 8, "Umer Farooq", f_s)
    text(W - 120, y_sig + 8, "Signature", f_s)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


# --------------------------------------------------------------------- tables
def pnl_table(rows, title="Profit & Loss", badge="Live P&L"):
    """rows: (label, amount, percent, label colour, amount colour, percent colour, highlighted)

    Renders a borderless, card-style breakdown: a dark rounded card with a
    title + small pill badge up top, then plain-text Category / Amount /
    % Of Net Sales rows with subtle dividers and highlighted total bands.
    """
    body = ""
    for label, amount, pct, lt, at, pt, hl in rows:
        shown = money(amount, 2) if amount >= 0 else "-" + money(-amount, 2)
        cls = "pnl-row" + (" hl" + (" hb" if lt == "blue" else "") if hl else "")
        body += ("<div class='" + cls + "'><span class='t-" + lt + "'>" + label + "</span>"
                 "<span class='pnl-amt t-" + at + "'>" + shown + "</span>"
                 "<span class='pnl-pct t-" + pt + "'>" + f"{pct:.1f}%" + "</span></div>")
    html = ("<div class='card pnl-card'>"
            "<div class='pnl-head'><div class='pnl-title'>" + title + "</div>"
            "<div class='pnl-badge'>" + badge + "</div></div>"
            "<div class='pnl-cols'><span>Financial Category</span>"
            "<span class='pnl-amt'>Amount (PKR)</span>"
            "<span class='pnl-pct'>% Of Net Sales</span></div>"
            "<div class='pnl-rows'>" + body + "</div></div>")
    st.markdown(html, unsafe_allow_html=True)


# --------------------------------------------------------------------- charts
def chart(fig, height=320):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(t=10, b=10, l=10, r=10), height=height,
                      legend=dict(orientation="h", y=-0.1))
    cfg = {"displayModeBar": False, "scrollZoom": False, "doubleClick": False}
    try:
        st.plotly_chart(fig, width="stretch", config=cfg)
    except Exception:
        st.plotly_chart(fig, use_container_width=True, config=cfg)


def donut(parts, center_label="", center_value=0, height=240):
    """A clean, borderless donut chart with the total in the middle and a
    custom card-style legend underneath (dot + label + amount + %)."""
    import plotly.graph_objects as go

    labels = list(parts.keys())
    values = list(parts.values())
    total = sum(values) or 1
    colors = (PALETTE * (len(labels) // len(PALETTE) + 1))[:len(labels)]

    fig = go.Figure(data=[go.Pie(
        labels=labels, values=values, hole=0.72, sort=False,
        marker=dict(colors=colors, line=dict(width=0)),
        textinfo="none",
        hovertemplate="%{label}: PKR %{value:,.0f} (%{percent})<extra></extra>")])
    fig.update_layout(showlegend=False, annotations=[dict(
        text=(center_label + "<br>" if center_label else "") + "<b>" + money(center_value) + "</b>",
        x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="#F8FAFC"))])
    chart(fig, height=height)

    rows = ""
    for lbl, val, col in zip(labels, values, colors):
        p = (val / total * 100) if total else 0
        rows += ("<div class='dchip-row'><div class='dchip-left'>"
                 "<span class='dchip-dot' style='background:" + col + ";'></span>" + lbl + "</div>"
                 "<div><span class='dchip-val'>PKR " + money(val) + "</span>"
                 "<span class='dchip-pct'>" + f"{p:.0f}%" + "</span></div></div>")
    st.markdown("<div class='card' style='padding:4px 16px;'>" + rows + "</div>", unsafe_allow_html=True)


def altair(ch):
    try:
        st.altair_chart(ch, width="stretch")
    except Exception:
        st.altair_chart(ch, use_container_width=True)


def bar_chart(df, x, y, horizontal=False, height=300):
    """Soft, rounded bars. Not interactive, so scrolling the page never moves the chart."""
    import altair as alt
    base = alt.Chart(df)
    if horizontal:
        ch = base.mark_bar(cornerRadiusEnd=10, size=22, color=ACCENT, opacity=0.92).encode(
            y=alt.Y(x + ":N", sort="-x", axis=alt.Axis(title=None, domain=False, ticks=False, labelLimit=240)),
            x=alt.X(y + ":Q", axis=alt.Axis(title=None, domain=False, ticks=False, gridColor=GRID, format="~s")),
            tooltip=[x, alt.Tooltip(y + ":Q", format=",.0f")])
    else:
        ch = base.mark_bar(cornerRadiusTopLeft=12, cornerRadiusTopRight=12, size=38, color=ACCENT, opacity=0.92).encode(
            x=alt.X(x + ":N", sort=None, axis=alt.Axis(title=None, labelAngle=0, domain=False, ticks=False)),
            y=alt.Y(y + ":Q", axis=alt.Axis(title=None, domain=False, ticks=False, gridColor=GRID, format="~s")),
            tooltip=[x, alt.Tooltip(y + ":Q", format=",.0f")])
    altair(ch.properties(height=height).configure_view(strokeWidth=0))


# --------------------------------------------------------------------- tables
def _height(n):
    return 35 * (n + 1) + 3


def table(df, **kw):
    """Plain table that grows to show every row (no scrolling inside the table)."""
    h = _height(min(len(df), 60))
    try:
        st.dataframe(df, width="stretch", hide_index=True, height=h, **kw)
    except Exception:
        st.dataframe(df, use_container_width=True, hide_index=True, height=h, **kw)


def _grid(disp, key):
    h = _height(len(disp))
    kw = dict(hide_index=True, key=key, on_select="rerun", selection_mode="single-row", height=h)
    try:
        return st.dataframe(disp, width="stretch", **kw)
    except Exception:
        try:
            return st.dataframe(disp, use_container_width=True, **kw)
        except Exception:
            st.dataframe(disp, hide_index=True, height=h)
            return None


def _isnull(v):
    if v is None:
        return True
    try:
        return bool(pd.isna(v))
    except (TypeError, ValueError):
        return False


def _same_id(a, b):
    """ID comparison that copes with Pandas turning 3 into 3.0 when a column has blanks."""
    if _isnull(a) or _isnull(b):
        return False
    try:
        return int(float(a)) == int(float(b))
    except (TypeError, ValueError, OverflowError):
        return a == b


def _cell(rec, getter, dec):
    v = getter(rec) if callable(getter) else rec.get(getter)
    if _isnull(v):
        return ""
    if dec is None:
        return str(v)
    try:
        return f"{float(v):,.{dec}f}"
    except (TypeError, ValueError):
        return str(v)


def _edit_form(key, table_name, rec, fields, validate, on_save=None, prepare=None):
    st.markdown("**Edit Full Line**")
    st.caption("Change any entered detail on this saved line. Totals, stock and costs that depend on it "
               "are recalculated or adjusted when you save.")
    values = {}
    cols = st.columns(2)
    for i, f in enumerate(fields):
        c = cols[i % 2]
        col = f["col"]
        wk = "ef_%s_%s_%s" % (key, rec["id"], col)
        cur = rec.get(col)
        kind = f.get("kind", "text")
        help_text = f.get("help")
        if kind == "text":
            values[col] = c.text_input(f["label"], value="" if _isnull(cur) else str(cur),
                                       key=wk, help=help_text)
        elif kind == "area":
            values[col] = c.text_area(f["label"], value="" if _isnull(cur) else str(cur),
                                      key=wk, help=help_text)
        elif kind == "num":
            kwargs = {"min_value": float(f.get("min", 0.0)),
                      "value": (None if f.get("nullable") else 0.0) if _isnull(cur) else float(cur),
                      "step": float(f.get("step", 1.0)), "key": wk, "help": help_text}
            if f.get("max") is not None:
                kwargs["max_value"] = float(f["max"])
            if f.get("format"):
                kwargs["format"] = f["format"]
            values[col] = c.number_input(f["label"], **kwargs)
        elif kind == "date":
            cur_date = None if _isnull(cur) else pd.to_datetime(cur).date()
            values[col] = c.date_input(f["label"], value=cur_date, key=wk, help=help_text)
        elif kind == "choice":
            opts = list(f["options"])
            if not _isnull(cur) and cur not in opts:
                opts.insert(0, cur)
            values[col] = c.selectbox(f["label"], opts,
                                      index=opts.index(cur) if not _isnull(cur) and cur in opts else None,
                                      key=wk, help=help_text, placeholder="Choose")
        elif kind == "select":
            options = dict(f["options"])
            ids = list(options.keys())
            idx = next((j for j, x in enumerate(ids) if _same_id(x, cur)), None)
            if idx is None and not _isnull(cur):
                options[cur] = str(cur)
                ids.insert(0, cur)
                idx = 0
            values[col] = c.selectbox(f["label"], ids, index=idx,
                                      format_func=lambda x, opts=options: str(opts.get(x, x)),
                                      key=wk, help=help_text, placeholder="Choose")
    b1, b2 = st.columns(2)
    if b1.button("Save Changes", type="primary", key="es_%s_%s" % (key, rec["id"])):
        payload = {}
        problem = None
        for f in fields:
            col, v, kind = f["col"], values[f["col"]], f.get("kind", "text")
            if kind in ("text", "area"):
                v = (v or "").strip() or None
            elif kind == "num":
                v = None if v is None else float(v)
            elif kind == "date":
                v = v.isoformat() if v else None
            elif kind == "select" and v is not None:
                # Select fields are ID fields in this app. Keep them as plain ints
                # even when Pandas had turned the saved ID into 3.0.
                try:
                    v = int(float(v))
                except (TypeError, ValueError, OverflowError):
                    pass
            if f.get("required") and (v is None or v == ""):
                problem = f["label"] + " is required."
            payload[col] = v
        if not problem and prepare:
            try:
                prepared = prepare(payload, rec)
                if prepared is not None:
                    payload = prepared
            except Exception as e:
                problem = str(e)
        if not problem and validate:
            problem = validate(payload, rec)
        if problem:
            st.error(problem)
        else:
            try:
                if on_save:
                    on_save(payload, rec)
                elif table_name:
                    db.update(table_name, rec["id"], payload)
                else:
                    raise ValueError("This edit form has nowhere to save.")
                st.session_state["tv_" + key] = st.session_state.get("tv_" + key, 0) + 1
                st.session_state.pop("edit_" + key, None)
                st.session_state["flash"] = "Changes saved."
                st.rerun()
            except Exception as e:
                st.error("Could not save: " + str(e))
    if b2.button("Cancel", key="ec_%s_%s" % (key, rec["id"])):
        st.session_state.pop("edit_" + key, None)
        st.rerun()


def entity_table(key, df, columns, table=None, fields=None, label=None, on_edit=None, on_delete=None,
                 extras=None, detail=None, size=200, validate=None, can_edit=None, can_delete=None,
                 on_save=None, prepare=None, edit_label="Edit Full Line"):
    """A table you click a row in. Action buttons appear ABOVE the table for the selected row.

    columns: list of (header, column name or function(record), decimals or None)
    fields : edit-form spec for the generic Edit button (needs `table` or `on_save`)
    on_save: function(payload, record) for edits that must also adjust linked records
    prepare: function(payload, record) that may add/correct derived fields before validation
    extras : list of (button label, function(record)[, show_if(record)])
    detail : (button label, function(record)) shows extra content above the table
    """
    if df is None or df.empty:
        st.info("Nothing here yet.")
        return
    label = label or (lambda r: "#" + str(r["id"]))
    df = df.reset_index(drop=True)
    total = len(df)
    pages = max(1, math.ceil(total / size))
    pk = "pg_" + key
    page = min(max(int(st.session_state.get(pk, 1)), 1), pages)
    part = df.iloc[(page - 1) * size: page * size].reset_index(drop=True)
    recs = part.to_dict("records")
    disp = pd.DataFrame({hdr: [_cell(r, g, d) for r in recs] for hdr, g, d in columns})
    ver = st.session_state.get("tv_" + key, 0)

    bar = st.container()
    ev = _grid(disp, "tbl_%s_%d_%d" % (key, ver, page))
    try:
        sel = list(ev.selection.rows)
    except Exception:
        sel = []

    if pages > 1:
        p1, p2, p3 = st.columns([1, 1, 4])
        if p1.button("Previous", key="pv_" + key, disabled=page <= 1):
            st.session_state[pk] = page - 1
            st.rerun()
        if p2.button("Next", key="nx_" + key, disabled=page >= pages):
            st.session_state[pk] = page + 1
            st.rerun()
        p3.caption("Page %d Of %d  ·  %d Rows" % (page, pages, total))

    with bar:
        if not sel or sel[0] >= len(recs):
            if table or fields or on_edit or on_delete or extras or detail:
                st.caption("Click A Row In The Table To Edit The Full Line, Delete It Or Use More Actions.")
            return
        rec = recs[sel[0]]
        ek, dk, vk = "edit_" + key, "del_" + key, "view_" + key
        st.markdown("**Selected:** " + label(rec))
        buttons = []
        if (fields or on_edit) and (can_edit is None or can_edit(rec)):
            buttons.append("edit")
        if detail:
            buttons.append("detail")
        for x in (extras or []):
            if len(x) < 3 or x[2](rec):
                buttons.append(x)
        if (table or on_delete) and (can_delete is None or can_delete(rec)):
            buttons.append("delete")
        cols = st.columns(max(len(buttons), 1) + 1)
        for i, b in enumerate(buttons):
            c = cols[i]
            if b == "edit":
                if c.button(edit_label, key=key + "_edit"):
                    if on_edit:
                        on_edit(rec)
                    else:
                        st.session_state[ek] = rec["id"]
                        st.session_state.pop(dk, None)
            elif b == "detail":
                if c.button(detail[0], key=key + "_detail"):
                    st.session_state[vk] = None if st.session_state.get(vk) == rec["id"] else rec["id"]
            elif b == "delete":
                if c.button("Delete", key=key + "_delete"):
                    st.session_state[dk] = rec["id"]
                    st.session_state.pop(ek, None)
            else:
                if c.button(b[0], key=key + "_x_" + b[0]):
                    b[1](rec)
        if st.session_state.get(vk) == rec["id"] and detail:
            detail[1](rec)
        if st.session_state.get(ek) == rec["id"] and fields:
            _edit_form(key, table, rec, fields, validate, on_save=on_save, prepare=prepare)
        if st.session_state.get(dk) == rec["id"]:
            st.warning("Delete " + label(rec) + "? This cannot be undone.")
            d1, d2, _ = st.columns([1, 1, 3])
            if d1.button("Yes, Delete", type="primary", key=key + "_yes"):
                try:
                    if on_delete:
                        on_delete(rec)
                    else:
                        db.delete(table, rec["id"])
                    st.session_state["tv_" + key] = ver + 1
                    st.session_state.pop(dk, None)
                    st.session_state["flash"] = "Entry deleted."
                    st.rerun()
                except Exception as e:
                    msg = str(e)
                    if "foreign key" in msg.lower() or "violates" in msg.lower():
                        st.error("This entry is used by other records, so it cannot be deleted.")
                    else:
                        st.error("Could not delete: " + msg)
            if d2.button("Cancel", key=key + "_no"):
                st.session_state.pop(dk, None)
                st.rerun()
