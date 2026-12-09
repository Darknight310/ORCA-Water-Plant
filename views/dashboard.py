import pandas as pd
import streamlit as st

import db
import ui

ui.header("Dashboard", "Profit, cash, receivables and stock at a glance. Click any tile to open its page.")

pnl = db.get("v_pnl")
if pnl.empty:
    st.warning("No data found yet.")
    st.stop()
p = {k: float(v) for k, v in pnl.iloc[0].items()}

summ = db.get("v_invoice_summary", order="id")
raw = db.get("v_raw_stock", order="id")
fg = db.get("v_product_stock", order="id")
cash = db.cash_in_hand()
reinv = db.reinvest()

SALES, STOCK, EXPENSES, SUPPLIERS, REPORTS = (
    "views/sales.py", "views/stock.py", "views/expenses.py",
    "views/suppliers_purchases.py", "views/reports.py")
net = p["net_sales"]


def pct(x):
    return (x / net * 100) if net else 0.0


owed, open_count = 0.0, 0
if not summ.empty:
    owed = float(summ.loc[summ["balance_due"] > 0, "balance_due"].sum())
    open_count = int((summ["balance_due"] > 0).sum())
total_sold = float(fg["sold"].sum()) if not fg.empty else 0.0
low = []
if not raw.empty:
    low += raw.loc[raw["status"] == "LOW", "name"].tolist()
if not fg.empty:
    low += fg.loc[fg["status"] == "LOW", "name"].tolist()
levels_set = False
if not raw.empty and (raw["status"] != "Set level").any():
    levels_set = True
if not fg.empty and (fg["status"] != "Set level").any():
    levels_set = True

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    ui.tile("net", "Net Sales", "PKR " + ui.money(net), "Gross Sales PKR " + ui.money(p["gross_sales"]), SALES, important=True)
with c2:
    ui.tile("disc", "Discounts", "PKR " + ui.money(p["discounts"]), f"{pct(p['discounts']):.1f}% Of Net Sales", SALES)
with c3:
    ui.tile("gp", "Gross Profit", "PKR " + ui.money(p["gross_margin"]), f"{pct(p['gross_margin']):.1f}% Of Net Sales", STOCK)
with c4:
    ui.tile("op", "Overall Profit", "PKR " + ui.money(p["operating_net_profit"]), f"{pct(p['operating_net_profit']):.1f}% Of Net Sales", EXPENSES)
with c5:
    ui.tile("cp", "Current Profit", "PKR " + ui.money(p["net_retained_profit"]), "After Owner Draws", EXPENSES, important=True)

st.write("")
d1, d2, d3, d4, d5 = st.columns(5)
with d1:
    ui.tile("recv", "Balance Receivable", "PKR " + ui.money(owed), str(open_count) + " Open Invoices", SALES)
with d2:
    ui.tile("cogs", "Cost Of Goods Sold (COGS)", "PKR " + ui.money(p["cogs"]),
            f"{pct(p['cogs']):.1f}% Of Net Sales", REPORTS)
with d3:
    ui.tile("exp", "Expenses", "PKR " + ui.money(p["operating_expenses"]),
            f"{pct(p['operating_expenses']):.1f}% Of Net Sales", EXPENSES)
with d4:
    sub = "Needs Attention" if low else ("All Stock Healthy" if levels_set else "Set Alert Levels In Stock")
    ui.tile("low", "Items Running Low", str(len(low)), sub, STOCK, compact=True)
with d5:
    ui.tile("gsold", "Total Goods Sold", ui.money(total_sold) + " Bundles", str(len(fg)) + " Products", STOCK, compact=True)

st.write("")
st.markdown("#### Cash In Hand")
st.caption("This is different from Profit above. Profit only drops when you sell something. Cash In Hand drops "
          "the moment money actually leaves your hand — for example, the instant you pay a supplier for raw "
          "materials, even before you've sold anything made from them.")
e1, e2, e3, e4 = st.columns(4)
with e1:
    ui.tile("cashrec", "Received From Customers", "PKR " + ui.money(cash["received"]), "All Payments To Date", SALES)
with e2:
    ui.tile("cashpaid", "Paid To Suppliers", "PKR " + ui.money(cash["paid_suppliers"]), "Actual Cash Paid Out", SUPPLIERS)
with e3:
    out = cash["operating_expenses"] + cash["owner_draws"]
    ui.tile("cashout", "Expenses + Owner Draws", "PKR " + ui.money(out), "Cash Paid Out", EXPENSES)
with e4:
    ui.tile("cashhand", "Cash In Hand", "PKR " + ui.money(cash["cash_in_hand"]),
           "Received − Paid To Suppliers − Expenses − Draws", EXPENSES, important=True)

if reinv["from_profit"] > 0 or reinv["from_sales"] > 0:
    st.caption("Of the money you've put into raw materials and paid suppliers so far, PKR " +
              ui.money(reinv["from_sales"]) + " came from sales money and PKR " + ui.money(reinv["from_profit"]) +
              " came from your own pocket / profit money. This is just for your own insight — it never changes "
              "your Profit & Loss above.")

st.write("")
left, right = st.columns([3, 2], gap="large")

with left:
    st.markdown("#### Profit & Loss")
    ui.pnl_table([
        ("Gross Sales", p["gross_sales"], pct(p["gross_sales"]), "ink", "ink", "muted", False),
        ("Discounts", -p["discounts"], pct(-p["discounts"]), "amber", "amber", "amber", False),
        ("Net Sales", p["net_sales"], pct(p["net_sales"]), "green", "green", "green", True),
        ("Cost Of Goods Sold (COGS)", -p["cogs"], pct(-p["cogs"]), "rose", "rose", "rose", False),
        ("Gross Profit", p["gross_margin"], pct(p["gross_margin"]), "ink", "cyan", "ink", True),
        ("Damage & Wastage", -p["damage_loss"], pct(-p["damage_loss"]), "amber", "amber", "amber", False),
        ("Operating Expenses", -p["operating_expenses"], pct(-p["operating_expenses"]), "amber", "amber", "amber", False),
        ("Overall Profit", p["operating_net_profit"], pct(p["operating_net_profit"]), "ink", "green", "ink", True),
        ("Owner Draws", -p["owner_draws"], pct(-p["owner_draws"]), "purple", "purple", "purple", False),
        ("Current Profit", p["net_retained_profit"], pct(p["net_retained_profit"]), "blue", "blue", "blue", True),
    ])

with right:
    st.markdown("#### Where Net Sales Go")
    st.caption("A clear breakdown of the money generated from sales.")

    # These four components reconcile to Net Sales. Owner Draws are excluded
    # because they are withdrawals of profit, not a cost of generating sales.
    parts = {
        "Cost Of Goods Sold": max(p["cogs"], 0),
        "Damage & Wastage": max(p["damage_loss"], 0),
        "Operating Expenses": max(p["operating_expenses"], 0),
        "Operating Profit": max(p["operating_net_profit"], 0),
    }
    breakdown_total = sum(parts.values())
    reconciles = abs(breakdown_total - net) <= 0.01
    has_negative_component = p["operating_net_profit"] < -0.01

    if net > 0 and reconciles and not has_negative_component:
        ui.donut(parts, center_label="Net Sales", center_value=net, height=220)
    elif net <= 0:
        st.info("The Net Sales breakdown will appear once you have sales.")
    else:
        st.info(
            "The donut is hidden because the current figures cannot be represented "
            "as a positive breakdown that reconciles to Net Sales."
        )

    # Compact custom cards keep both values inside the narrower dashboard column.
    is_loss = p["net_retained_profit"] < 0
    status_class = "status-loss" if is_loss else "status-profit"
    status_label = "Loss" if is_loss else "Profit"
    st.markdown(
        """
        <style>
        .after-draw-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 12px;
            margin-top: 8px;
        }
        .after-draw-card {
            min-width: 0;
            box-sizing: border-box;
            padding: 14px 15px;
            border: 1px solid #23343C;
            border-radius: 18px;
            background: #111C25;
            box-shadow: 0 8px 22px rgba(0,0,0,.16);
        }
        .after-draw-label {
            color: #94A3B8;
            font-size: .68rem;
            font-weight: 700;
            letter-spacing: .055em;
            text-transform: uppercase;
            margin-bottom: 7px;
        }
        .after-draw-value {
            color: #F8FAFC;
            font-size: clamp(.95rem, 1.35vw, 1.2rem);
            line-height: 1.25;
            font-weight: 800;
            letter-spacing: -.035em;
            font-variant-numeric: tabular-nums;
            white-space: nowrap;
        }
        .after-draw-status {
            display: inline-block;
            margin-top: 8px;
            padding: 3px 9px;
            border-radius: 999px;
            font-size: .7rem;
            font-weight: 700;
        }
        .after-draw-status.status-loss {
            color: #F87171;
            background: rgba(248,113,113,.12);
        }
        .after-draw-status.status-profit {
            color: #34D399;
            background: rgba(52,211,153,.12);
        }
        @media (max-width: 900px) {
            .after-draw-value { font-size: clamp(.9rem, 2.7vw, 1.1rem); }
        }
        @media (max-width: 520px) {
            .after-draw-grid { gap: 8px; }
            .after-draw-card { padding: 12px 10px; border-radius: 14px; }
            .after-draw-value { font-size: .9rem; }
        }
        </style>
        <div class="after-draw-grid">
          <div class="after-draw-card">
            <div class="after-draw-label">Owner Draws</div>
            <div class="after-draw-value">PKR __OWNER__</div>
          </div>
          <div class="after-draw-card">
            <div class="after-draw-label">Current Profit</div>
            <div class="after-draw-value">PKR __PROFIT__</div>
            <span class="after-draw-status __STATUS_CLASS__">__STATUS_LABEL__</span>
          </div>
        </div>
        """.replace("__OWNER__", ui.money(p["owner_draws"]))
          .replace("__PROFIT__", ui.money(p["net_retained_profit"]))
          .replace("__STATUS_CLASS__", status_class)
          .replace("__STATUS_LABEL__", status_label),
        unsafe_allow_html=True,
    )

st.write("")
a, b = st.columns(2, gap="large")
with a:
    st.markdown("#### Net Sales By Month")
    if summ.empty:
        st.info("No invoices yet.")
    else:
        m = summ.assign(month=pd.to_datetime(summ["invoice_date"]).dt.strftime("%Y-%m"))
        m = m.groupby("month")["net_amount"].sum().reset_index().sort_values("month")
        m["Month"] = pd.to_datetime(m["month"] + "-01").dt.strftime("%b %Y")
        m = m.rename(columns={"net_amount": "Net Sales"})[["Month", "Net Sales"]]
        ui.bar_chart(m, "Month", "Net Sales")
with b:
    st.markdown("#### Balance Receivable By Customers")
    if summ.empty or owed == 0:
        st.success("Nobody owes you anything.")
    else:
        top = summ[summ["balance_due"] > 0].groupby("customer_name")["balance_due"].sum()
        top = top.sort_values(ascending=False).head(8).reset_index()
        top.columns = ["Customer", "Balance Receivable (PKR)"]
        ui.table(ui.fmt(top, ["Balance Receivable (PKR)"]))

st.write("")
if low:
    st.warning("Running low: " + ", ".join(low))
negative = []
if not raw.empty:
    negative += raw.loc[raw["balance"] < 0, "name"].tolist()
if not fg.empty:
    negative += fg.loc[fg["balance"] < 0, "name"].tolist()
if negative:
    st.error("Negative stock for: " + ", ".join(negative) +
             ". Check opening stock (Stock & Production, Physical Count).")
