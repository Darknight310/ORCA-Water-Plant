import base64
import datetime as dt
import hmac
import importlib
import json
import os
import sys
import threading
import time

import streamlit as st
import streamlit.components.v1 as components

import db
import ui


def _module_signature(module):
    stat = os.stat(module.__file__)
    return (stat.st_mtime_ns, stat.st_size)


def _fresh_local_modules():
    """Reload this app's own helper modules after a live update.

    Streamlit re-reads page files on every run, but a long-running process can
    keep an already-imported helper module (db/ui) in memory. After an update
    that can make a new page call an old helper - for example, a page passing
    a new option to ui.entity_table() while the old ui.py is still loaded.
    Reloading in place updates the existing module objects, so every page
    sees the code that is actually on disk. The first run of this check in a
    process reloads once, which also repairs a process that is already stale.
    """
    state = sys.__dict__.setdefault(
        "_orca_local_module_freshness",
        {"lock": threading.RLock(), "signatures": {}, "checked": False},
    )
    with state["lock"]:
        first_check = not state["checked"]
        for module in (db, ui):  # db first: ui imports it
            signature = _module_signature(module)
            if first_check or state["signatures"].get(module.__name__) != signature:
                importlib.reload(module)
                signature = _module_signature(module)
            state["signatures"][module.__name__] = signature
        state["checked"] = True


_fresh_local_modules()

st.set_page_config(page_title="ORCA Water", layout="wide", initial_sidebar_state="expanded")
ui.inject_css()


def _supabase_key():
    try:
        return st.secrets.get("SUPABASE_SERVICE_KEY") or st.secrets.get("SUPABASE_KEY")
    except Exception:
        return None


def secrets_ok():
    try:
        return bool(st.secrets.get("SUPABASE_URL") and _supabase_key() and st.secrets.get("APP_PASSWORD"))
    except Exception:
        return False


def _key_is_public(key):
    """True if the configured key is a public (anon / publishable) key. This app runs
    entirely on the server behind the app password, and the database is deliberately
    locked so public keys can access nothing - so a public key here means the wrong
    key was pasted into the secrets."""
    if not key:
        return False
    k = str(key).strip()
    if k.startswith("sb_publishable_"):
        return True
    if k.startswith("sb_secret_"):
        return False
    parts = k.split(".")
    if len(parts) == 3:  # legacy JWT key: read (not verify) the role claim
        try:
            payload = parts[1] + "=" * (-len(parts[1]) % 4)
            role = json.loads(base64.urlsafe_b64decode(payload)).get("role")
            return role in ("anon", "authenticated")
        except Exception:
            return False
    return False


if not secrets_ok():
    st.error("The app's secrets are not set yet.")
    st.markdown("In Streamlit: **Manage App \u2192 Settings \u2192 Secrets**, then add "
                "`SUPABASE_URL`, `SUPABASE_SERVICE_KEY` (the service_role / secret key - "
                "the older name `SUPABASE_KEY` also works) and `APP_PASSWORD`.")
    st.stop()

if _key_is_public(_supabase_key()):
    st.error("Wrong Supabase key: a public (anon / publishable) key is set in the app secrets.")
    st.markdown("This database is locked so public keys can access **nothing**. In Streamlit "
                "**Settings \u2192 Secrets**, set `SUPABASE_SERVICE_KEY` to the **service_role / secret** "
                "key from Supabase (Project Settings \u2192 API). Keep that key only in these "
                "server-side secrets - never put it in code or share it.")
    st.stop()

@st.cache_resource
def _guard():
    return {"fails": [], "locked_until": 0.0}


def _stop_password_suggestion():
    """Tells the browser this password box is for SIGNING IN to an existing
    account, not creating a new one, so Chrome/Edge stop offering to
    generate and save a brand new password here."""
    components.html("""
    <script>
    (function() {
      function patch() {
        try {
          var doc = window.parent.document;
          var fields = doc.querySelectorAll('input[type="password"]');
          fields.forEach(function(el) {
            el.setAttribute('autocomplete', 'current-password');
          });
        } catch (e) {}
      }
      patch();
      var obs = new MutationObserver(patch);
      try {
        obs.observe(window.parent.document.body, {childList: true, subtree: true});
      } catch (e) {}
      setTimeout(function() { obs.disconnect(); }, 8000);
    })();
    </script>
    """, height=0, width=0)


if not st.session_state.get("auth"):
    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        st.markdown("<div style='height:12vh'></div>"
                    "<div class='pg-title'>ORCA Water</div>"
                    "<div class='pg-sub'>Plant Management · Sign In To Continue</div>",
                    unsafe_allow_html=True)
        guard = _guard()
        now = time.time()
        if now < guard["locked_until"]:
            st.error("Too many wrong attempts. Try again in " + str(int((guard["locked_until"] - now) // 60) + 1) + " minute(s).")
        else:
            with st.form("login"):
                pw = st.text_input("Password", type="password")
                go = st.form_submit_button("Sign In", type="primary")
            _stop_password_suggestion()
            if go:
                if hmac.compare_digest(pw.encode(), str(st.secrets["APP_PASSWORD"]).encode()):
                    guard["fails"] = []
                    st.session_state["auth"] = True
                    st.rerun()
                else:
                    time.sleep(1)
                    guard["fails"] = [t for t in guard["fails"] if now - t < 600] + [now]
                    if len(guard["fails"]) >= 5:
                        guard["locked_until"] = now + 600
                        guard["fails"] = []
                    st.markdown(
                        '<div style="background: rgba(248,113,113,.15); border: 1px solid #F87171; color: #FCA5A5; padding: .75rem 1rem; border-radius: 8px; font-weight: 600; margin-top: .5rem;">'
                        '\u26a0 Wrong password — please try again.</div>',
                        unsafe_allow_html=True,
                    )
    st.stop()

pages = [
    st.Page("views/dashboard.py", title="Dashboard", icon=":material/grid_view:", default=True),
    st.Page("views/customers.py", title="Customers", icon=":material/diversity_3:"),
    st.Page("views/sales.py", title="Sales & Invoices", icon=":material/point_of_sale:"),
    st.Page("views/stock.py", title="Stock & Production", icon=":material/warehouse:"),
    st.Page("views/suppliers_purchases.py", title="Suppliers & Purchases", icon=":material/local_mall:"),
    st.Page("views/expenses.py", title="Expenses & Draws", icon=":material/account_balance_wallet:"),
    st.Page("views/reports.py", title="Reports", icon=":material/monitoring:"),
]
# Keep Streamlit's own navigation hidden; render a persistent custom rail instead.
try:
    nav = st.navigation(pages, position="hidden")
except TypeError:
    nav = st.navigation(pages)

NAV_ITEMS = [
    ("views/dashboard.py", "Dashboard", ":material/grid_view:", "dashboard"),
    ("views/customers.py", "Customers", ":material/diversity_3:", "customers"),
    ("views/sales.py", "Sales & Invoices", ":material/point_of_sale:", "sales"),
    ("views/stock.py", "Stock & Production", ":material/warehouse:", "stock"),
    ("views/suppliers_purchases.py", "Suppliers & Purchases", ":material/local_mall:", "suppliers"),
    ("views/expenses.py", "Expenses & Draws", ":material/account_balance_wallet:", "expenses"),
    ("views/reports.py", "Reports", ":material/monitoring:", "reports"),
]
st.session_state.setdefault("orca_sidebar_expanded", False)
sidebar_expanded = st.session_state["orca_sidebar_expanded"]
current_page_title = getattr(nav, "title", "")

with st.sidebar:
    ui.sidebar_layout(sidebar_expanded)
    with st.container(key="orca_nav_header"):
        if sidebar_expanded:
            st.markdown("**ORCA**")
        if st.button(
            "Collapse menu" if sidebar_expanded else "",
            key="orca_sidebar_toggle",
            icon=":material/chevron_left:" if sidebar_expanded else ":material/chevron_right:",
            help="Collapse navigation" if sidebar_expanded else "Expand navigation",
            use_container_width=True,
        ):
            st.session_state["orca_sidebar_expanded"] = not sidebar_expanded
            st.rerun()

    with st.container(key="orca_nav_items"):
        for page_path, title, icon, slug in NAV_ITEMS:
            active = current_page_title == title
            item_key = f"orca_nav_item_active_{slug}" if active else f"orca_nav_item_{slug}"
            with st.container(key=item_key):
                st.button(
                    title if sidebar_expanded else "",
                    key=f"orca_nav_{slug}",
                    icon=icon,
                    help=title,
                    use_container_width=sidebar_expanded,
                    on_click=st.switch_page,
                    args=(page_path,),
                )

    if sidebar_expanded:
        st.divider()
        with st.container(key="orca_sidebar_actions"):
            st.caption("Backup")
            if st.button("Prepare Excel Backup", key="orca_prepare_backup", use_container_width=True):
                try:
                    st.session_state["backup"] = db.export_all()
                except Exception as e:
                    st.error("Backup failed: " + str(e))
            if "backup" in st.session_state:
                st.download_button("Download Backup", st.session_state["backup"],
                                   file_name="ORCA_backup_" + dt.date.today().isoformat() + ".xlsx",
                                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                   use_container_width=True)
            if st.button("Sign Out", key="orca_sign_out", use_container_width=True):
                st.session_state.clear()
                st.rerun()

nav.run()
