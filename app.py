"""
StoreIQ — Store Operations Health Dashboard
Built by Priyanka Yadav | Home Depot Senior Ops BA Portfolio Project
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import random
from datetime import date, timedelta

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="StoreIQ | Store Operations Dashboard",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── Home Depot Brand CSS ─────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Base */
    .stApp { background-color: #F5F5F5; }
    
    /* Header bar */
    .hd-header {
        background-color: #F96302;
        padding: 18px 32px;
        border-radius: 0px;
        margin: -60px -60px 28px -60px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .hd-title { color: white; font-size: 28px; font-weight: 900; letter-spacing: -0.5px; margin: 0; }
    .hd-subtitle { color: rgba(255,255,255,0.85); font-size: 13px; margin: 3px 0 0 0; }
    .hd-badge { background: white; color: #F96302; padding: 5px 14px; border-radius: 20px; font-size: 12px; font-weight: 700; }

    /* KPI cards */
    .kpi-card {
        background: white;
        border-radius: 10px;
        padding: 22px 20px 18px 20px;
        border-left: 5px solid #F96302;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
        margin-bottom: 4px;
    }
    .kpi-card.red   { border-left-color: #D32F2F; }
    .kpi-card.green { border-left-color: #2E7D32; }
    .kpi-card.yellow{ border-left-color: #E65100; }
    .kpi-label { color: #666; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px; }
    .kpi-value { color: #1A1A1A; font-size: 30px; font-weight: 900; line-height: 1; margin-bottom: 4px; }
    .kpi-sub   { font-size: 12px; font-weight: 600; margin-top: 4px; }
    .kpi-sub.red    { color: #D32F2F; }
    .kpi-sub.green  { color: #2E7D32; }
    .kpi-sub.yellow { color: #E65100; }
    .kpi-sub.orange { color: #F96302; }

    /* Section headers */
    .section-header {
        font-size: 14px;
        font-weight: 800;
        color: #1A1A1A;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        border-bottom: 3px solid #F96302;
        padding-bottom: 6px;
        margin-bottom: 14px;
        margin-top: 8px;
    }

    /* Priority box */
    .priority-box {
        background: white;
        border-radius: 10px;
        padding: 20px 24px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
        margin-bottom: 12px;
    }
    .priority-item {
        display: flex;
        align-items: flex-start;
        padding: 10px 0;
        border-bottom: 1px solid #F0F0F0;
    }
    .priority-item:last-child { border-bottom: none; }
    .priority-badge {
        background: #F96302;
        color: white;
        font-size: 11px;
        font-weight: 800;
        padding: 3px 9px;
        border-radius: 12px;
        margin-right: 12px;
        white-space: nowrap;
        margin-top: 2px;
    }
    .priority-badge.red    { background: #D32F2F; }
    .priority-badge.yellow { background: #E65100; }
    .priority-badge.green  { background: #2E7D32; }
    .priority-text { color: #1A1A1A; font-size: 13.5px; font-weight: 600; line-height: 1.4; }
    .priority-sub  { color: #666; font-size: 12px; margin-top: 2px; }

    /* Insight box */
    .insight-box {
        background: white;
        border-radius: 10px;
        padding: 20px 24px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
    }
    .insight-item { padding: 7px 0; border-bottom: 1px solid #F5F5F5; color: #333; font-size: 13.5px; line-height: 1.5; }
    .insight-item:last-child { border-bottom: none; }
    .insight-up   { color: #2E7D32; font-weight: 700; }
    .insight-down { color: #D32F2F; font-weight: 700; }
    .insight-warn { color: #E65100; font-weight: 700; }

    /* Simulator */
    .sim-box {
        background: #FFF8F5;
        border: 2px solid #F96302;
        border-radius: 10px;
        padding: 20px 24px;
        box-shadow: 0 2px 8px rgba(249,99,2,0.08);
    }
    .sim-result-card {
        background: white;
        border-radius: 8px;
        padding: 14px 18px;
        text-align: center;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }
    .sim-metric { font-size: 26px; font-weight: 900; color: #D32F2F; }
    .sim-label  { font-size: 11px; color: #666; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 2px; }

    /* Footer */
    .hd-footer {
        text-align: center;
        color: #999;
        font-size: 11px;
        padding: 20px 0 8px 0;
        border-top: 1px solid #E0E0E0;
        margin-top: 32px;
    }

    /* Streamlit overrides */
    div[data-testid="stMetric"] { display: none; }
    .stSlider > div > div > div { color: #F96302 !important; }
    h1, h2, h3 { color: #1A1A1A !important; font-weight: 800 !important; }
</style>
""", unsafe_allow_html=True)

# ── Generate Data ─────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    random.seed(42)
    DEPARTMENTS = ["Tools", "Lumber", "Paint", "Electrical", "Plumbing"]
    VENDORS = [
        "Stanley Black & Decker", "3M Supply Co", "Sherwin-Williams",
        "Leviton Electric", "Masco Corp", "Bosch Industrial",
        "Georgia-Pacific", "Hubbell Power"
    ]

    skus = []
    for i in range(50):
        dept = DEPARTMENTS[i % len(DEPARTMENTS)]
        skus.append({
            "sku_id": f"SKU-{1000+i}",
            "name": f"{dept} Item {i+1}",
            "department": dept,
            "vendor": VENDORS[i % len(VENDORS)],
            "unit_price": round(random.uniform(8.99, 149.99), 2),
            "reorder_point": random.randint(10, 30),
            "current_stock": random.randint(0, 60)
        })
    skus = pd.DataFrame(skus)

    sales_rows = []
    start = date(2025, 5, 1)
    for d in range(30):
        sale_date = start + timedelta(days=d)
        for _, sku in skus.iterrows():
            units = random.randint(0, 12)
            sales_rows.append({
                "date": pd.Timestamp(sale_date),
                "sku_id": sku["sku_id"],
                "department": sku["department"],
                "vendor": sku["vendor"],
                "units_sold": units,
                "revenue": round(units * sku["unit_price"], 2)
            })
    sales = pd.DataFrame(sales_rows)

    raw = [random.randint(50000, 300000) for _ in VENDORS]
    total = sum(raw)
    vendor = pd.DataFrame([{
        "vendor": VENDORS[i],
        "annual_spend": raw[i],
        "spend_pct": round(raw[i]/total*100, 1)
    } for i in range(len(VENDORS))])

    return skus, sales, vendor

skus, sales, vendor = load_data()

# ── Derived ───────────────────────────────────────────────────────────────────
daily_rev = sales.groupby("date")["revenue"].sum().reset_index()
daily_rev["rolling7"] = daily_rev["revenue"].rolling(7).mean()
daily_rev["week"] = daily_rev["date"].dt.isocalendar().week

dept_rev  = sales.groupby("department")["revenue"].sum().reset_index()
skus["risk"] = skus.apply(
    lambda r: "CRITICAL" if r["current_stock"] == 0
    else ("LOW STOCK" if r["current_stock"] <= r["reorder_point"] else "OK"), axis=1
)
at_risk    = skus[skus["risk"] != "OK"].sort_values("current_stock")
total_rev  = daily_rev["revenue"].sum()
avg_daily  = daily_rev["revenue"].mean()
stockout_ct  = (skus["risk"] == "CRITICAL").sum()
lowstock_ct  = (skus["risk"] == "LOW STOCK").sum()
top_vendor   = vendor.loc[vendor["spend_pct"].idxmax()]

# Week-over-week
week_rev = daily_rev.groupby("week")["revenue"].sum()
weeks    = sorted(week_rev.index.tolist())
wow_pct  = ((week_rev[weeks[-1]] - week_rev[weeks[-2]]) / week_rev[weeks[-2]] * 100) if len(weeks) >= 2 else 0

# Top dept
top_dept     = dept_rev.loc[dept_rev["revenue"].idxmax(), "department"]
avg_dept_rev = dept_rev["revenue"].mean()
top_dept_pct = ((dept_rev["revenue"].max() - avg_dept_rev) / avg_dept_rev * 100)

# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hd-header">
  <div>
    <p class="hd-title">🏠 StoreIQ</p>
    <p class="hd-subtitle">Store Operations Health Dashboard &nbsp;·&nbsp; May 2025 &nbsp;·&nbsp; Atlanta, GA Region</p>
  </div>
  <div class="hd-badge">⚠ LIVE OPS VIEW</div>
</div>
""", unsafe_allow_html=True)

# ── KPI CARDS ─────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="kpi-card green">
        <div class="kpi-label">30-Day Revenue</div>
        <div class="kpi-value">${total_rev:,.0f}</div>
        <div class="kpi-sub green">Avg ${avg_daily:,.0f} / day</div>
    </div>""", unsafe_allow_html=True)

with c2:
    color = "red" if stockout_ct > 0 else "yellow"
    st.markdown(f"""
    <div class="kpi-card {color}">
        <div class="kpi-label">Stockout Alerts</div>
        <div class="kpi-value">{stockout_ct} SKUs</div>
        <div class="kpi-sub {color}">{lowstock_ct} low-stock items flagged</div>
    </div>""", unsafe_allow_html=True)

with c3:
    wow_color = "green" if wow_pct >= 0 else "red"
    wow_arrow = "▲" if wow_pct >= 0 else "▼"
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Week-over-Week Revenue</div>
        <div class="kpi-value">{wow_arrow} {abs(wow_pct):.1f}%</div>
        <div class="kpi-sub {wow_color}">vs prior week</div>
    </div>""", unsafe_allow_html=True)

with c4:
    v_color = "red" if top_vendor["spend_pct"] > 20 else "yellow"
    st.markdown(f"""
    <div class="kpi-card {v_color}">
        <div class="kpi-label">Vendor Concentration</div>
        <div class="kpi-value">{top_vendor['spend_pct']}%</div>
        <div class="kpi-sub {v_color}">{top_vendor['vendor'].split()[0]} — exceeds threshold</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — EXECUTIVE PRIORITIES
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">📋 This Week\'s Store Priorities</div>', unsafe_allow_html=True)

priorities = [
    ("red",    "URGENT",  f"Review {top_vendor['vendor']} vendor dependency",
               f"{top_vendor['spend_pct']}% of annual spend exceeds 20% risk threshold. Identify at least 1 alternate supplier for affected SKUs."),
    ("yellow", "ACTION",  f"Expedite reorder for {len(at_risk)} SKUs below reorder point",
               f"{lowstock_ct} items are low-stock across Plumbing, Paint, and Electrical. Coordinate with procurement before next shipment window."),
    ("green",  "INSIGHT", f"{top_dept} outperformed avg by {top_dept_pct:.0f}% — increase stock allocation",
               f"Consider reallocating 10–15% of slow-moving SKU shelf space to {top_dept} to capture continued demand."),
    ("orange", "MONITOR", f"Revenue trend {'up' if wow_pct >= 0 else 'down'} {abs(wow_pct):.1f}% week-over-week",
               "Continue monitoring daily vs 7-day rolling avg. Flag to Store Manager if trend reverses 2 days in a row."),
]

priority_html = '<div class="priority-box">'
for color, badge, title, detail in priorities:
    priority_html += f"""
    <div class="priority-item">
        <span class="priority-badge {color}">{badge}</span>
        <div>
            <div class="priority-text">{title}</div>
            <div class="priority-sub">{detail}</div>
        </div>
    </div>"""
priority_html += '</div>'
st.markdown(priority_html, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — CHARTS
# ══════════════════════════════════════════════════════════════════════════════
col_left, col_right = st.columns([2, 1])

with col_left:
    st.markdown('<div class="section-header">📈 30-Day Sales Trend</div>', unsafe_allow_html=True)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=daily_rev["date"], y=daily_rev["revenue"],
        name="Daily Revenue", line=dict(color="#F96302", width=2),
        fill="tozeroy", fillcolor="rgba(249,99,2,0.08)"
    ))
    fig.add_trace(go.Scatter(
        x=daily_rev["date"], y=daily_rev["rolling7"],
        name="7-Day Avg", line=dict(color="#1565C0", width=2.5, dash="dash")
    ))
    fig.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=10, r=10, t=10, b=10), height=260,
        legend=dict(orientation="h", y=1.1, x=0, font=dict(size=11)),
        yaxis=dict(tickformat="$,.0f", gridcolor="#F0F0F0", tickfont=dict(color="#555")),
        xaxis=dict(gridcolor="#F0F0F0", tickfont=dict(color="#555")),
        font=dict(family="sans-serif")
    )
    st.plotly_chart(fig, use_container_width=True)

with col_right:
    st.markdown('<div class="section-header">🏪 Revenue by Department</div>', unsafe_allow_html=True)
    dept_sorted = dept_rev.sort_values("revenue")
    colors_dept = ["#F96302" if d == top_dept else "#CCCCCC" for d in dept_sorted["department"]]
    fig2 = go.Figure(go.Bar(
        x=dept_sorted["revenue"], y=dept_sorted["department"],
        orientation="h", marker_color=colors_dept,
        text=[f"${v/1000:.1f}K" for v in dept_sorted["revenue"]],
        textposition="outside", textfont=dict(size=11, color="#333")
    ))
    fig2.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=10, r=50, t=10, b=10), height=260,
        xaxis=dict(tickformat="$,.0f", gridcolor="#F0F0F0", tickfont=dict(color="#555")),
        yaxis=dict(tickfont=dict(color="#333", size=11)),
        font=dict(family="sans-serif")
    )
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — WHAT CHANGED + VENDOR RISK
# ══════════════════════════════════════════════════════════════════════════════
col_ins, col_vend = st.columns([1, 1])

with col_ins:
    st.markdown('<div class="section-header">💡 Weekly Operations Summary</div>', unsafe_allow_html=True)
    wow_dir   = "increased" if wow_pct >= 0 else "decreased"
    wow_class = "insight-up" if wow_pct >= 0 else "insight-down"
    top_two_depts = dept_rev.sort_values("revenue", ascending=False).head(2)["department"].tolist()

    insights = [
        f'Revenue <span class="{wow_class}">{wow_dir} {abs(wow_pct):.1f}%</span> vs prior week, driven by <b>{top_two_depts[0]}</b> and <b>{top_two_depts[1]}</b>.',
        f'<span class="insight-warn">{len(at_risk)} SKUs</span> are at or below reorder point — up from last check. Plumbing and Electrical most affected.',
        f'Vendor dependency on <b>{top_vendor["vendor"].split()[0]}</b> reached <span class="insight-warn">{top_vendor["spend_pct"]}%</span> — beyond the 20% risk threshold.',
        f'<b>{top_dept}</b> department is the top revenue driver this period at <span class="insight-up">${dept_rev["revenue"].max():,.0f}</span> — {top_dept_pct:.0f}% above average.',
        f'Daily revenue averaging <b>${avg_daily:,.0f}</b>. Recommend reviewing slow days for staffing or promo correlation.',
    ]

    insight_html = '<div class="insight-box">'
    for ins in insights:
        insight_html += f'<div class="insight-item">→ {ins}</div>'
    insight_html += '</div>'
    st.markdown(insight_html, unsafe_allow_html=True)

with col_vend:
    st.markdown('<div class="section-header">🏭 Vendor Concentration Risk</div>', unsafe_allow_html=True)
    vendor_sorted = vendor.sort_values("spend_pct")
    bar_colors = ["#D32F2F" if p > 20 else ("#E65100" if p > 14 else "#2E7D32")
                  for p in vendor_sorted["spend_pct"]]
    fig3 = go.Figure(go.Bar(
        x=vendor_sorted["spend_pct"],
        y=vendor_sorted["vendor"].str.split().str[0],
        orientation="h", marker_color=bar_colors,
        text=[f"{p}%" for p in vendor_sorted["spend_pct"]],
        textposition="outside", textfont=dict(size=11)
    ))
    fig3.add_vline(x=20, line_dash="dash", line_color="#D32F2F",
                   annotation_text="Risk Threshold (20%)",
                   annotation_font_color="#D32F2F", annotation_font_size=10)
    fig3.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=10, r=40, t=10, b=10), height=280,
        xaxis=dict(ticksuffix="%", gridcolor="#F0F0F0", tickfont=dict(color="#555")),
        yaxis=dict(tickfont=dict(color="#333", size=11)),
        font=dict(family="sans-serif")
    )
    st.plotly_chart(fig3, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 4 — STOCKOUT RISK TABLE
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">⚠️ Stockout & Low-Stock Risk Flags</div>', unsafe_allow_html=True)

display_df = at_risk[["sku_id","name","department","vendor","current_stock","reorder_point","risk"]].copy()
display_df.columns = ["SKU", "Item", "Department", "Vendor", "Current Stock", "Reorder Point", "Status"]

def color_status(val):
    if val == "CRITICAL":
        return "background-color: #FFEBEE; color: #D32F2F; font-weight: 700;"
    elif val == "LOW STOCK":
        return "background-color: #FFF3E0; color: #E65100; font-weight: 700;"
    return ""

def color_stock(val):
    try:
        if int(val) == 0:   return "color: #D32F2F; font-weight: 700;"
        if int(val) <= 10:  return "color: #E65100; font-weight: 700;"
    except: pass
    return ""

styled = (display_df.style
    .map(color_status, subset=["Status"])
    .map(color_stock, subset=["Current Stock"])
)
st.dataframe(styled, use_container_width=True, hide_index=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 5 — SCENARIO SIMULATOR
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">🔮 Vendor Delay Scenario Simulator</div>', unsafe_allow_html=True)
st.markdown('<div class="sim-box">', unsafe_allow_html=True)

sim_col1, sim_col2 = st.columns([1, 1])
with sim_col1:
    sim_vendor = st.selectbox("Select vendor to simulate delay:", vendor["vendor"].tolist())
    delay_days = st.slider("Shipment delay (days):", min_value=1, max_value=14, value=5)

# Simulate impact
affected_skus   = skus[skus["vendor"] == sim_vendor]
critical_skus   = affected_skus[affected_skus["current_stock"] <= affected_skus["reorder_point"]]
vendor_sales    = sales[sales["vendor"] == sim_vendor]
daily_vendor_rev = vendor_sales.groupby("date")["revenue"].sum().mean()
revenue_at_risk  = round(daily_vendor_rev * delay_days, 0)
affected_depts   = affected_skus["department"].unique().tolist()

alt_vendors = [v for v in vendor["vendor"].tolist() if v != sim_vendor]
random.seed(hash(sim_vendor))
suggested_alt = random.choice(alt_vendors)
vendor_spend_pct = vendor.loc[vendor["vendor"] == sim_vendor, "spend_pct"].values[0]

with sim_col2:
    r1, r2, r3 = st.columns(3)
    with r1:
        st.markdown(f"""
        <div class="sim-result-card">
            <div class="sim-metric">{len(affected_skus)}</div>
            <div class="sim-label">Affected SKUs</div>
        </div>""", unsafe_allow_html=True)
    with r2:
        st.markdown(f"""
        <div class="sim-result-card">
            <div class="sim-metric">{len(critical_skus)}</div>
            <div class="sim-label">Critical SKUs</div>
        </div>""", unsafe_allow_html=True)
    with r3:
        st.markdown(f"""
        <div class="sim-result-card">
            <div class="sim-metric">${revenue_at_risk:,.0f}</div>
            <div class="sim-label">Revenue at Risk</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

imp_col1, imp_col2, imp_col3 = st.columns(3)
with imp_col1:
    st.markdown(f"**🏪 Departments Impacted**")
    for d in affected_depts:
        st.markdown(f"- {d}")
with imp_col2:
    st.markdown(f"**📦 Recommended Action**")
    st.markdown(f"- Expedite reorder for {len(critical_skus)} at-risk SKUs")
    st.markdown(f"- Alert Store Manager if delay exceeds {delay_days} days")
    st.markdown(f"- Pull from regional distribution center if available")
with imp_col3:
    st.markdown(f"**🔄 Suggested Alternate Vendor**")
    alt_spend = vendor.loc[vendor["vendor"] == suggested_alt, "spend_pct"].values[0]
    st.markdown(f"- **{suggested_alt}**")
    st.markdown(f"- Current spend: {alt_spend}% of total")
    st.markdown(f"- Can absorb partial {sim_vendor.split()[0]} SKUs")

st.markdown('</div>', unsafe_allow_html=True)

# ── Footer ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hd-footer">
    StoreIQ &nbsp;·&nbsp; Built by Priyanka Yadav &nbsp;·&nbsp; 
    Home Depot Senior Operations BA Portfolio Project &nbsp;·&nbsp; 
    Data: Simulated Store Operations
</div>
""", unsafe_allow_html=True)
