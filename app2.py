import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import random
import io

# ----------------------------
# Page Config
# ----------------------------
st.set_page_config(
    page_title="Market Intelligence Platform - Transworld",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------
# Design System (Palette, CSS, Components)
# ----------------------------
agriq_palette = {
    'main_green': '#1E8449',
    'light_green': '#D4EFDF',
    'chart_green': '#2ECC71',
    'accent_gold': '#F39C12',
    'dark_text': '#2C3E50',
    'light_text': '#ECF0F1',
    'background': '#FDFEFE',
    'red_negative': '#E74C3C',
    'positive_trend': '#28B463',
    'negative_trend': '#C0392B',
    'blue_import': '#5DADE2',
    'orange_export': '#85C74D',
}

st.markdown(
    f"""
    <style>
    .metric-card {{
        background-color: white;
        padding: 16px;
        border-radius: 12px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.06);
        text-align: center;
        margin-bottom: 16px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 100%;
        border: 1px solid #eef2f7;
    }}
    .metric-value {{ font-size: 2rem; font-weight: 700; color: {agriq_palette['main_green']}; }}
    .metric-title {{ font-size: 0.95rem; font-weight: 600; color: {agriq_palette['dark_text']}; opacity: 0.85; }}
    .metric-trend {{ font-size: 0.9rem; margin-top: 8px; }}
    .positive-trend {{ color: {agriq_palette['positive_trend']}; }}
    .negative-trend {{ color: {agriq_palette['negative_trend']}; }}
    .pill {{ display:inline-block; padding:4px 10px; border-radius:999px; background:#f4f6f8; margin-right:6px; font-size:12px; color:{agriq_palette['dark_text']}; }}
    </style>
    """,
    unsafe_allow_html=True
)

def create_kpi_card(title, value, unit, trend_value=None, trend_label="MoM"):
    trend_text = ""
    if trend_value is not None:
        icon = "▲" if trend_value >= 0 else "▼"
        klass = "positive-trend" if trend_value >= 0 else "negative-trend"
        trend_text = f"<span class='metric-trend {klass}'>{icon} {trend_value:.1f}% {trend_label}</span>"
    return f"""
    <div class='metric-card'>
        <div class='metric-title'>{title}</div>
        <div class='metric-value'>{value:,.0f} {unit}</div>
        {trend_text}
    </div>
    """

# ----------------------------
# Session Bootstrap
# ----------------------------
def init_session_state():
    if "selected_products" not in st.session_state:
        st.session_state.selected_products = ["Alphonso Mango", "Basmati Rice"]
    if "selected_regions" not in st.session_state:
        st.session_state.selected_regions = ["UAE", "Saudi Arabia"]
    if "selected_region_groups" not in st.session_state:
        st.session_state.selected_region_groups = ["GCC"]
    if "date_range" not in st.session_state:
        st.session_state.date_range = [
            datetime.now() - timedelta(days=90),
            datetime.now(),
        ]
    if "alert_rules" not in st.session_state:
        st.session_state.alert_rules = []
    if "recent_exports" not in st.session_state:
        st.session_state.recent_exports = []

# ----------------------------
# Static Taxonomies
# ----------------------------
@st.cache_data(show_spinner=False)
def load_product_data():
    return {
        "Fresh Vegetables": ["Carrot", "Tomatoes"],
        "Fresh Fruits": ["Alphonso Mango", "Dates"],
        "IQF": ["IQF Vegetables"],
        "Grains": ["Basmati Rice"],
        "Proteins": ["Frozen Chicken"],
    }

@st.cache_data(show_spinner=False)
def load_region_data():
    return {
        "GCC": ["UAE", "Saudi Arabia", "Qatar", "Kuwait"],
        "Europe": ["UK", "Germany"],
        "Americas": ["USA"],
        "South Asia": ["India"],
    }

def get_flat_product_list():
    d = load_product_data()
    return [p for v in d.values() for p in v]

def get_flat_region_list():
    d = load_region_data()
    return [c for v in d.values() for c in v]

# ----------------------------
# Synthetic Data Generators
# ----------------------------
@st.cache_data(show_spinner=False)
def generate_enhanced_trade_data(products, regions, date_range):
    start, end = date_range
    dates = pd.date_range(start, end, freq="D")
    product_volumes = {
        "Alphonso Mango": {"min": 50, "max": 300, "seasonal_peak": [4, 5, 6]},
        "Basmati Rice": {"min": 500, "max": 2000, "seasonal_peak": [10, 11, 12]},
        "Carrot": {"min": 100, "max": 800, "seasonal_peak": [1, 2, 11, 12]},
        "Tomatoes": {"min": 150, "max": 1000, "seasonal_peak": [1, 2, 3, 10, 11, 12]},
        "IQF Vegetables": {"min": 200, "max": 600, "seasonal_peak": [6, 7, 8, 9]},
        "Dates": {"min": 80, "max": 400, "seasonal_peak": [9, 10, 11]},
        "Frozen Chicken": {"min": 300, "max": 1200, "seasonal_peak": [11, 12, 1]},
    }
    consignees = [
        "Al Rawabi Trading LLC",
        "Fresh Express International",
        "Gulf Food Distributors",
        "Emirates Food Group",
        "Lulu Hypermarket",
        "Carrefour UAE",
    ]
    exporters = [
        "AgroGlobal Exports",
        "GreenFields Produce",
        "IndoMills",
        "EuroFresh GmbH",
        "US Agro Foods",
        "VN Frozen Foods",
    ]
    ports = ["Jebel Ali Port", "Abu Dhabi Commercial Port", "Sharjah Port", "Port Rashid"]
    origins = ["India", "Vietnam", "Egypt", "Turkey", "USA", "UK", "Germany"]

    rows = []
    for product in products:
        vol_cfg = product_volumes.get(product, {"min": 100, "max": 500, "seasonal_peak": []})
        for region in regions:
            for d in dates:
                seasonal = 1.5 if d.month in vol_cfg["seasonal_peak"] else 1.0
                region_mult = {
                    "UAE": 1.2,
                    "Saudi Arabia": 1.0,
                    "Qatar": 0.8,
                    "Kuwait": 0.7,
                    "USA": 1.5,
                    "UK": 1.1,
                    "Germany": 0.9,
                    "India": 0.6,
                }.get(region, 1.0)

                inbound = int(random.randint(vol_cfg["min"], vol_cfg["max"]) * seasonal * region_mult)
                outbound = int(inbound * random.uniform(0.5, 0.9))
                price_per_mt = random.uniform(600, 1400)
                value = price_per_mt * (inbound + outbound)

                rows.append(
                    {
                        "Date": d,
                        "Product": product,
                        "Region": region,
                        "Inbound_Volume_MT": inbound,
                        "Outbound_Volume_MT": outbound,
                        "Shipment_Value_USD": round(value, 2),
                        "Port": random.choice(ports),
                        "Consignee": random.choice(consignees),
                        "Exporter": random.choice(exporters),
                        "Origin_Country": random.choice(origins),
                    }
                )
    df = pd.DataFrame(rows)
    return df

@st.cache_data(show_spinner=False)
def generate_consumption_data(products, regions, date_range):
    start, end = date_range
    dates = pd.date_range(start, end, freq="D")
    channels = ["Retail", "Foodservice", "Institutional", "Re-Export"]
    rows = []
    for product in products:
        for region in regions:
            for d in dates:
                for ch in channels:
                    base = random.randint(1000, 6000)
                    wday = 1.0 + 0.05 * np.sin(d.weekday() / 7 * 2 * np.pi)
                    seasonal = 1.0 + 0.2 * np.sin(2 * np.pi * d.timetuple().tm_yday / 365)
                    ch_mult = {"Retail": 1.0, "Foodservice": 0.9, "Institutional": 0.7, "Re-Export": 0.5}[ch]
                    qty_kg = int(base * wday * seasonal * ch_mult)
                    price = round(random.uniform(0.8, 3.5), 2)
                    demand_score = round(random.uniform(50, 95), 1)
                    rows.append(
                        {
                            "Date": d,
                            "Product": product,
                            "Region": region,
                            "Channel": ch,
                            "Consumption_Kg": qty_kg,
                            "Price_USD_per_Kg": price,
                            "Demand_Score": demand_score,
                        }
                    )
    return pd.DataFrame(rows)

@st.cache_data(show_spinner=False)
def generate_supplier_data(products, regions):
    certs = ["HACCP", "FSSC22000", "ISO22000", "BRCGS"]
    pay = ["Advance", "Net 15", "Net 30", "LC 30", "LC 60"]
    origins = ["India", "Vietnam", "Egypt", "Turkey", "USA", "UK", "Germany"]
    rows = []
    for i in range(120):
        rows.append(
            {
                "Supplier_Name": f"Supplier {i+1}",
                "Origin": random.choice(origins),
                "Products": ", ".join(random.sample(products, k=min(2, len(products)))),
                "Primary_Product": random.choice(products) if products else "",
                "Regions": ", ".join(random.sample(regions, k=min(2, len(regions)))),
                "Volume_MT": random.randint(50, 2000),
                "Rating": round(random.uniform(3.0, 5.0), 1),
                "MOQ_MT": random.choice([5, 10, 20, 25]),
                "Lead_Time_Days": random.choice([7, 10, 14, 21, 30]),
                "Payment_Terms": random.choice(pay),
                "Certifications": ", ".join(random.sample(certs, k=random.randint(1, 3))),
                "Last_Shipment": (datetime.now() - timedelta(days=random.randint(1, 120))).date(),
            }
        )
    return pd.DataFrame(rows)

# ----------------------------
# Sidebar / Navigation
# ----------------------------
def render_global_sidebar():
    st.sidebar.title(" Market Intelligence Platform")
    st.sidebar.markdown("*Transworld Group - Logistics & AgriTech*")
    st.sidebar.markdown("---")

    # Global Filters
    st.sidebar.subheader(" Global Filters")

    products_dict = load_product_data()
    regions_dict = load_region_data()

    # Products
    st.sidebar.markdown("**Products**")
    flat_products = [p for v in products_dict.values() for p in v]
    selected_products = st.sidebar.multiselect(
        "Select Products",
        flat_products,
        default=st.session_state.selected_products,
        key="sidebar_products",
    )
    st.session_state.selected_products = selected_products

    # Regions
    st.sidebar.markdown("**Regions**")
    flat_regions = [c for v in regions_dict.values() for c in v]
    selected_regions = st.sidebar.multiselect(
        "Select Regions",
        flat_regions,
        default=st.session_state.selected_regions,
        key="sidebar_regions",
    )
    st.session_state.selected_regions = selected_regions

    # Date range
    date_range = st.sidebar.date_input(
        "Date Range",
        value=tuple(st.session_state.date_range),
        key="sidebar_daterange",
    )
    # Convert to datetimes
    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        st.session_state.date_range = [
            datetime.combine(date_range[0], datetime.min.time()),
            datetime.combine(date_range[1], datetime.min.time()),
        ]

    st.sidebar.markdown("---")
    st.sidebar.subheader(" Navigation")
    tabs = [
        "Executive Summary",
        "Product Analytics",
        "Region Details",
        "Forecasting & Demand",
        "Alerts",
        "Reports & Export",
    ]
    selected_tab = st.sidebar.radio("Select Section", tabs, key="main_nav")

    st.sidebar.markdown("---")
    st.sidebar.subheader(" Active Filters")
    st.sidebar.info(f"Products: {len(st.session_state.selected_products)}")
    st.sidebar.info(f"Regions: {len(st.session_state.selected_regions)}")

    return selected_tab

# ----------------------------
# Tabs
# ----------------------------
def executive_summary_tab():
    st.header(" Executive Summary")
    st.markdown("High-level market intelligence across selected filters")

    if not st.session_state.selected_products or not st.session_state.selected_regions:
        st.warning(" Please select at least one product and one region from the sidebar.")
        return

    trade = generate_enhanced_trade_data(
        st.session_state.selected_products,
        st.session_state.selected_regions,
        st.session_state.date_range,
    )
    cons = generate_consumption_data(
        st.session_state.selected_products,
        st.session_state.selected_regions,
        st.session_state.date_range,
    )
    # KPI Row (Styled Cards) + Filter Pills
    st.markdown(
        f"**Filters:** "
        f"<span class='pill'>Products: {', '.join(st.session_state.selected_products)}</span>"
        f"<span class='pill'>Regions: {', '.join(st.session_state.selected_regions)}</span>"
        f"<span class='pill'>Range: {st.session_state.date_range[0].date()} → {st.session_state.date_range[1].date()}</span>",
        unsafe_allow_html=True,
    )

    # KPIs
    production_mt = cons["Consumption_Kg"].sum() / 1000  # proxy
    consumption_mt = cons["Consumption_Kg"].sum() / 1000
    imports_mt = trade["Inbound_Volume_MT"].sum()
    exports_mt = trade["Outbound_Volume_MT"].sum()
    balance_mt = production_mt + imports_mt - consumption_mt - exports_mt

    # Trends from last two periods (daily)
    _hist = cons.groupby("Date")["Consumption_Kg"].sum().tail(14) / 1000
    trend_prod = ((_hist.iloc[-1] - _hist.iloc[-2]) / max(_hist.iloc[-2], 1e-6)) * 100 if len(_hist) > 2 else 0
    trend_cons = trend_prod
    _imp = trade.groupby("Date")["Inbound_Volume_MT"].sum().tail(14)
    _exp = trade.groupby("Date")["Outbound_Volume_MT"].sum().tail(14)
    trend_imp = ((_imp.iloc[-1] - _imp.iloc[-2]) / max(_imp.iloc[-2], 1e-6)) * 100 if len(_imp) > 2 else 0
    trend_exp = ((_exp.iloc[-1] - _exp.iloc[-2]) / max(_exp.iloc[-2], 1e-6)) * 100 if len(_exp) > 2 else 0

    r1c1, r1c2, r1c3 = st.columns(3)
    r1c1.markdown(create_kpi_card("Production (proxy)", production_mt, "MT", trend_prod), unsafe_allow_html=True)
    r1c2.markdown(create_kpi_card("Consumption", consumption_mt, "MT", trend_cons), unsafe_allow_html=True)
    r1c3.markdown(create_kpi_card("Market Balance", balance_mt, "MT"), unsafe_allow_html=True)

    r2c1, r2c2 = st.columns(2)
    r2c1.markdown(create_kpi_card("Imports", imports_mt, "MT", trend_imp), unsafe_allow_html=True)
    r2c2.markdown(create_kpi_card("Exports", exports_mt, "MT", trend_exp), unsafe_allow_html=True)

    # Charts (consistent colors)
    c1, c2 = st.columns(2)
    with c1:
        prod_daily = cons.groupby("Date")["Consumption_Kg"].sum() / 1000
        cons_daily = cons.groupby("Date")["Consumption_Kg"].sum() / 1000
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=prod_daily.index, y=prod_daily.values, name="Production (proxy)", line=dict(color=agriq_palette['chart_green'])))
        fig.add_trace(go.Scatter(x=cons_daily.index, y=cons_daily.values, name="Consumption", line=dict(color=agriq_palette['accent_gold'])))
        fig.update_layout(title="Production vs Consumption", xaxis_title="Date", yaxis_title="MT")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        imp_daily = trade.groupby("Date")["Inbound_Volume_MT"].sum()
        exp_daily = trade.groupby("Date")["Outbound_Volume_MT"].sum()
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=imp_daily.index, y=imp_daily.values, name="Imports", line=dict(color=agriq_palette['blue_import'])))
        fig2.add_trace(go.Scatter(x=exp_daily.index, y=exp_daily.values, name="Exports", line=dict(color=agriq_palette['orange_export'])))
        fig2.update_layout(title="Import vs Export Flows", xaxis_title="Date", yaxis_title="MT")
        st.plotly_chart(fig2, use_container_width=True)

    # Market Balance Waterfall
    st.subheader("Market Balance Waterfall")
    wf = go.Figure(go.Waterfall(
        name="Balance",
        orientation="v",
        measure=["relative", "relative", "relative", "relative"],
        x=["Production", "Imports", "- Consumption", "- Exports"],
        textposition="outside",
        y=[production_mt, imports_mt, -consumption_mt, -exports_mt],
        connector={"line": {"color": "rgb(63, 63, 63)"}},
    ))
    wf.update_layout(showlegend=False, yaxis_title="MT")
    st.plotly_chart(wf, use_container_width=True)


def product_analytics_tab():
    st.header(" Product Analytics")
    st.markdown("Deep-dive into product performance, pricing, and trade partners")

    if not st.session_state.selected_products or not st.session_state.selected_regions:
        st.warning(" Please select products and regions.")
        return

    product = st.selectbox(
        "🔍 Select Product",
        st.session_state.selected_products,
        key="product_detail_selector",
    )

    trade = generate_enhanced_trade_data([product], st.session_state.selected_regions, st.session_state.date_range)
    cons = generate_consumption_data([product], st.session_state.selected_regions, st.session_state.date_range)

    # KPIs
    production_mt = cons["Consumption_Kg"].sum() / 1000
    consumption_mt = cons["Consumption_Kg"].sum() / 1000
    inventory_mt = max(0, production_mt * 0.2)  # placeholder
    price_avg = cons["Price_USD_per_Kg"].mean()
    price_vol = cons["Price_USD_per_Kg"].std()
    imports_mt = trade["Inbound_Volume_MT"].sum()
    exports_mt = trade["Outbound_Volume_MT"].sum()
    demand_score = cons["Demand_Score"].mean()
    balance_mt = production_mt + imports_mt - consumption_mt - exports_mt

    c1, c2, c3, c4, c5, c6, c7, c8 = st.columns(8)
    c1.metric("Production", f"{production_mt:,.0f} MT")
    c2.metric("Consumption", f"{consumption_mt:,.0f} MT")
    c3.metric("Inventory (est.)", f"{inventory_mt:,.0f} MT")
    c4.metric("Avg Price", f"${price_avg:,.2f}/kg")
    c5.metric("Price Volatility (σ)", f"{price_vol:,.2f}")
    c6.metric("Imports", f"{imports_mt:,.0f} MT")
    c7.metric("Exports", f"{exports_mt:,.0f} MT")
    c8.metric("Demand Score", f"{demand_score:,.1f}")

    # Charts
    t1, t2 = st.columns(2)
    with t1:
        daily = cons.groupby("Date").agg(Consumption_Kg=("Consumption_Kg", "sum"))
        daily["MT"] = daily["Consumption_Kg"] / 1000
        fig = px.line(daily.reset_index(), x="Date", y="MT", title=f"{product}: Consumption Trend")
        st.plotly_chart(fig, use_container_width=True)
    with t2:
        fig = px.box(cons, x="Region", y="Price_USD_per_Kg", points="suspectedoutliers", title="Regional Price Distribution")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader(" Demand Score by Region & Channel")
    treemap_df = cons.groupby(["Region", "Channel"]).agg(score=("Demand_Score", "mean")).reset_index()
    fig_t = px.treemap(treemap_df, path=["Region", "Channel"], values="score", title="Demand Score Treemap")
    st.plotly_chart(fig_t, use_container_width=True)

    st.subheader(" Top Consignees & Exporters")
    col1, col2 = st.columns(2)
    with col1:
        cons_tbl = (
            trade.groupby("Consignee")
            .agg(
                Inbound_Volume_MT=("Inbound_Volume_MT", "sum"),
                Shipments=("Consignee", "count"),
                Shipment_Value_USD=("Shipment_Value_USD", "sum"),
                Last_Transaction=("Date", "max"),
            )
            .sort_values("Inbound_Volume_MT", ascending=False)
            .head(5)
        )
        cons_tbl["Market_Share_%"] = (cons_tbl["Inbound_Volume_MT"] / cons_tbl["Inbound_Volume_MT"].sum() * 100).round(1)
        st.dataframe(cons_tbl, use_container_width=True)
    with col2:
        exp_tbl = (
            trade.groupby("Exporter")
            .agg(
                Outbound_Volume_MT=("Outbound_Volume_MT", "sum"),
                Shipments=("Exporter", "count"),
                Shipment_Value_USD=("Shipment_Value_USD", "sum"),
                Last_Transaction=("Date", "max"),
            )
            .sort_values("Outbound_Volume_MT", ascending=False)
            .head(5)
        )
        exp_tbl["Market_Share_%"] = (exp_tbl["Outbound_Volume_MT"] / exp_tbl["Outbound_Volume_MT"].sum() * 100).round(1)
        st.dataframe(exp_tbl, use_container_width=True)


def region_details_tab():
    st.header(" Region Details")
    st.markdown("Regional market intelligence and trade-flow analysis")

    if not st.session_state.selected_regions:
        st.warning(" Please select at least one region.")
        return

    region = st.selectbox(" Select Region", st.session_state.selected_regions, key="region_detail_selector")

    trade = generate_enhanced_trade_data(st.session_state.selected_products, [region], st.session_state.date_range)
    cons = generate_consumption_data(st.session_state.selected_products, [region], st.session_state.date_range)
    suppliers = generate_supplier_data(st.session_state.selected_products, [region])

    # KPIs
    production_mt = cons["Consumption_Kg"].sum() / 1000  # proxy
    consumption_mt = cons["Consumption_Kg"].sum() / 1000
    imports_mt = trade["Inbound_Volume_MT"].sum()
    exports_mt = trade["Outbound_Volume_MT"].sum()
    balance_mt = production_mt + imports_mt - consumption_mt - exports_mt
    active_suppliers = len(suppliers)
    active_consignees = trade["Consignee"].nunique()

    col1, col2, col3, col4, col5, col6, col7 = st.columns(7)
    col1.metric("Production", f"{production_mt:,.0f} MT")
    col2.metric("Consumption", f"{consumption_mt:,.0f} MT")
    col3.metric("Imports", f"{imports_mt:,.0f} MT")
    col4.metric("Exports", f"{exports_mt:,.0f} MT")
    col5.metric("Market Balance", f"{balance_mt:,.0f} MT")
    col6.metric("Active Suppliers", f"{active_suppliers}")
    col7.metric("Active Consignees", f"{active_consignees}")

    # Inbound vs Outbound trends
    t1, t2 = st.columns(2)
    with t1:
        daily_imp = trade.groupby("Date")["Inbound_Volume_MT"].sum()
        daily_exp = trade.groupby("Date")["Outbound_Volume_MT"].sum()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily_imp.index, y=daily_imp.values, name="Inbound (MT)"))
        fig.add_trace(go.Scatter(x=daily_exp.index, y=daily_exp.values, name="Outbound (MT)"))
        fig.update_layout(title=f"{region}: Inbound vs Outbound", xaxis_title="Date", yaxis_title="MT")
        st.plotly_chart(fig, use_container_width=True)
    with t2:
        port_df = trade.groupby("Port").agg(
            Inbound_Volume_MT=("Inbound_Volume_MT", "sum"),
            Outbound_Volume_MT=("Outbound_Volume_MT", "sum"),
        ).reset_index()
        figp = px.bar(port_df, x="Port", y=["Inbound_Volume_MT", "Outbound_Volume_MT"], barmode="group", title="Port-wise Shipment Breakdown")
        st.plotly_chart(figp, use_container_width=True)

    # Top Consignees & Exporters (tables)
    st.subheader(" Top Consignees & Exporters")
    c1, c2 = st.columns(2)
    with c1:
        cons_tbl = (
            trade.groupby("Consignee")
            .agg(
                Inbound_Volume_MT=("Inbound_Volume_MT", "sum"),
                Shipments=("Consignee", "count"),
                Last_Transaction=("Date", "max"),
            )
            .sort_values("Inbound_Volume_MT", ascending=False)
            .head(10)
        )
        st.dataframe(cons_tbl, use_container_width=True)
    with c2:
        exp_tbl = (
            trade.groupby("Exporter")
            .agg(
                Outbound_Volume_MT=("Outbound_Volume_MT", "sum"),
                Shipments=("Exporter", "count"),
                Last_Transaction=("Date", "max"),
            )
            .sort_values("Outbound_Volume_MT", ascending=False)
            .head(10)
        )
        st.dataframe(exp_tbl, use_container_width=True)

    # Channel-based consumption insights
    st.subheader(" Channel Insights")
    ch = cons.groupby("Channel").agg(Kg=("Consumption_Kg", "sum")).reset_index()
    figc = px.bar(ch, x="Channel", y="Kg", title="Consumption by Channel (Kg)")
    st.plotly_chart(figc, use_container_width=True)

    # Supplier overview
    st.subheader(" Supplier Overview")
    sup_cols = ["Supplier_Name", "Origin", "Products", "Volume_MT", "Rating", "Last_Shipment", "MOQ_MT", "Lead_Time_Days", "Payment_Terms", "Certifications"]
    st.dataframe(suppliers[sup_cols].sort_values("Volume_MT", ascending=False).head(20), use_container_width=True)

    # Map: trade origins
    st.subheader(" Origins Map")
    origins_df = trade.groupby("Origin_Country").agg(Volume_MT=("Inbound_Volume_MT", "sum")).reset_index()
    if not origins_df.empty:
        figm = px.scatter_geo(
            origins_df,
            locations="Origin_Country",
            locationmode="country names",
            size="Volume_MT",
            hover_name="Origin_Country",
            projection="natural earth",
            title="Inbound Origins by Volume",
        )
        st.plotly_chart(figm, use_container_width=True)
    else:
        st.info("No trade origin data for the selected filters.")


def _resample_consumption(cons_df, granularity):
    df = cons_df.copy()
    df = df.groupby("Date")["Consumption_Kg"].sum().to_frame()
    if granularity == "Daily":
        return df
    elif granularity == "Weekly":
        return df.resample("W").sum()
    else:
        return df.resample("MS").sum()  # Monthly start


def forecasting_demand_planning_tab():
    st.header(" Forecasting & Demand Planning")
    st.markdown("Historical vs projected demand and supply-demand balance")

    if not st.session_state.selected_products or not st.session_state.selected_regions:
        st.warning(" Please select products and regions.")
        return

    product = st.selectbox("Product", st.session_state.selected_products, key="fc_product")
    region = st.selectbox("Region", st.session_state.selected_regions, key="fc_region")
    horizon = st.selectbox("Forecast Horizon", ["1M", "3M", "6M"], index=1, key="fc_horizon")
    granularity = st.selectbox("Granularity", ["Daily", "Weekly", "Monthly"], index=2, key="fc_gran")

    cons = generate_consumption_data([product], [region], st.session_state.date_range)

    hist = _resample_consumption(cons, granularity)
    hist.index = pd.to_datetime(hist.index)

    # naive forecast = last N average
    window = {"Daily": 7, "Weekly": 4, "Monthly": 3}[granularity]
    avg = hist.tail(window)["Consumption_Kg"].mean()
    if granularity == "Daily":
        periods = {"1M": 30, "3M": 90, "6M": 180}[horizon]
        freq = "D"
    elif granularity == "Weekly":
        periods = {"1M": 4, "3M": 12, "6M": 26}[horizon]
        freq = "W"
    else:
        periods = {"1M": 1, "3M": 3, "6M": 6}[horizon]
        freq = "MS"

    future_idx = pd.date_range(hist.index.max() + pd.tseries.frequencies.to_offset(freq), periods=periods, freq=freq)
    fc = pd.DataFrame(index=future_idx, data={"Consumption_Kg": avg})

    # KPIs
    forecast_kg = fc["Consumption_Kg"].sum()
    forecast_mt = forecast_kg / 1000

    trade = generate_enhanced_trade_data([product], [region], st.session_state.date_range)
    production_mt = hist["Consumption_Kg"].sum() / 1000 * 0.9  # proxy 90%
    imports_mt = trade["Inbound_Volume_MT"].sum()
    est_supply_mt = production_mt + imports_mt
    gap_mt = est_supply_mt - forecast_mt

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Forecasted Demand", f"{forecast_mt:,.0f} MT")
    k2.metric("Estimated Supply", f"{est_supply_mt:,.0f} MT")
    k3.metric("Supply–Demand Gap", f"{gap_mt:,.0f} MT", delta=None)
    growth_rate = (fc["Consumption_Kg"].mean() - hist.tail(window)["Consumption_Kg"].mean()) / hist.tail(window)["Consumption_Kg"].mean() * 100 if not hist.tail(window).empty else 0.0
    k4.metric("Growth Rate (naive)", f"{growth_rate:,.1f}%")

    # Plots
    st.subheader("History vs Forecast")
    histr = hist.copy()
    histr["Type"] = "History"
    fcr = fc.copy()
    fcr["Type"] = "Forecast"
    both = pd.concat([histr, fcr]).reset_index().rename(columns={"index": "Date"})
    fig = px.line(both, x="Date", y="Consumption_Kg", color="Type", title=f"{product} @ {region}: {granularity} Demand")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Channel-wise Forecast (naive)")
    ch = cons.groupby("Channel")["Consumption_Kg"].sum()
    ch_df = ch.reset_index().rename(columns={"Consumption_Kg": "Hist_Kg"})
    ch_df["Forecast_Kg"] = ch_df["Hist_Kg"] * (forecast_kg / max(1.0, hist["Consumption_Kg"].sum()))
    figc = px.bar(ch_df, x="Channel", y=["Hist_Kg", "Forecast_Kg"], barmode="group", title="Channel Allocation")
    st.plotly_chart(figc, use_container_width=True)

    st.subheader("Supply vs Forecast Demand")
    comp = pd.DataFrame(
        {
            "Metric": ["Estimated Supply (MT)", "Forecast Demand (MT)"],
            "MT": [est_supply_mt, forecast_mt],
        }
    )
    figb = px.bar(comp, x="Metric", y="MT", title="Supply vs Demand")
    st.plotly_chart(figb, use_container_width=True)


def alerts_tab():
    st.header("🚨 Alerts")
    st.markdown("Create and manage alerts for price, volume, new suppliers, and anomalies")

    with st.form("alert_form", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            a_type = st.selectbox("Alert Type", ["Price Threshold", "Volume Change", "New Supplier", "Anomaly"])
        with col2:
            product = st.selectbox("Product", st.session_state.selected_products or get_flat_product_list())
        with col3:
            region = st.selectbox("Region", st.session_state.selected_regions or get_flat_region_list())

        thresh = st.text_input("Threshold / Rule (e.g., price > 2.5, volume change > 20%)")
        priority = st.selectbox("Priority", ["Low", "Medium", "High"])
        channels = st.multiselect("Channels", ["Email", "SMS", "Dashboard", "Push"], default=["Dashboard"])
        freq = st.selectbox("Frequency", ["Real-time", "Hourly", "Daily", "Weekly"], index=2)
        submitted = st.form_submit_button("Create Alert")

        if submitted:
            st.session_state.alert_rules.append(
                {
                    "type": a_type,
                    "product": product,
                    "region": region,
                    "threshold": thresh,
                    "priority": priority,
                    "channels": channels,
                    "frequency": freq,
                    "active": True,
                    "created_at": datetime.now(),
                }
            )
            st.success(" Alert created.")

    st.subheader("Active Alerts")
    if not st.session_state.alert_rules:
        st.info("No alerts configured yet.")
    else:
        for idx, rule in enumerate(list(st.session_state.alert_rules)):
            cols = st.columns([3, 3, 3, 1, 1])
            cols[0].markdown(f"**{rule['type']}** — {rule['product']} @ {rule['region']}")
            cols[1].markdown(f"Rule: `{rule['threshold']}` • Priority: **{rule['priority']}**")
            cols[2].markdown(f"Channels: {', '.join(rule['channels'])} • {rule['frequency']}")
            if cols[3].button(("Pause" if rule["active"] else "Resume"), key=f"toggle_{idx}"):
                st.session_state.alert_rules[idx]["active"] = not rule["active"]
            if cols[4].button("Delete", key=f"delete_{idx}"):
                st.session_state.alert_rules.pop(idx)
                st.experimental_rerun()

    st.subheader("Recent Notifications (Mock)")
    noti = pd.DataFrame(
        [
            {"Time": datetime.now() - timedelta(hours=2), "Severity": "High", "Message": "Price > $3.0/kg for Tomatoes in UAE"},
            {"Time": datetime.now() - timedelta(hours=5), "Severity": "Medium", "Message": "New supplier detected for IQF Vegetables (India)"},
            {"Time": datetime.now() - timedelta(days=1), "Severity": "Low", "Message": "Volume +12% for Basmati Rice imports"},
        ]
    )
    st.table(noti)


def reports_export_tab():
    st.header(" Reports & Export")
    st.markdown("Configure and download reports. (Exports are generated in-memory.)")

    rtype = st.selectbox("Report Type", ["Market Summary", "Trade Flow", "Price Trend"], index=0)
    start, end = st.date_input("Report Date Range", value=tuple(st.session_state.date_range))
    fmt = st.selectbox("Format", ["CSV", "XLSX", "PDF (mock)", "PPTX (mock)"], index=1)
    include_charts = st.checkbox("Include charts snapshot (where applicable)")
    include_raw = st.checkbox("Include raw data extract", value=True)

    # Preview
    st.subheader("Preview")
    st.write(
        f"**Type:** {rtype}  •  **Range:** {start} to {end}  •  **Format:** {fmt}  •  "
        f"**Include charts:** {include_charts}  •  **Include raw:** {include_raw}"
    )

    # Build datasets for export
    trade = generate_enhanced_trade_data(
        st.session_state.selected_products, st.session_state.selected_regions, st.session_state.date_range
    )
    cons = generate_consumption_data(
        st.session_state.selected_products, st.session_state.selected_regions, st.session_state.date_range
    )

    buffer = io.BytesIO()
    filename = f"{rtype.replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    mime = "text/csv"
    data_bytes = None

    if fmt == "CSV":
        if rtype == "Market Summary":
            df = cons.groupby(["Date", "Region"]).agg(Consumption_Kg=("Consumption_Kg", "sum")).reset_index()
        elif rtype == "Trade Flow":
            df = trade.copy()
        else:
            df = cons[["Date", "Product", "Region", "Price_USD_per_Kg"]].copy()
        data_bytes = df.to_csv(index=False).encode("utf-8")
        filename += ".csv"
        mime = "text/csv"
    elif fmt == "XLSX":
        with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
            if rtype == "Market Summary":
                cons.groupby(["Date", "Product", "Region"]).agg(Consumption_Kg=("Consumption_Kg", "sum")).reset_index().to_excel(
                    writer, sheet_name="Market Summary", index=False
                )
            if rtype == "Trade Flow":
                trade.to_excel(writer, sheet_name="Trade Flow", index=False)
            if rtype == "Price Trend":
                cons[["Date", "Product", "Region", "Price_USD_per_Kg"]].to_excel(writer, sheet_name="Price", index=False)
        data_bytes = buffer.getvalue()
        filename += ".xlsx"
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    elif fmt == "PDF (mock)":
        data_bytes = b"%PDF-1.4\n% Mock PDF content generated by Streamlit app.\n"
        filename += ".pdf"
        mime = "application/pdf"
    else:  # PPTX mock
        data_bytes = b"PPTX-MOCK-BYTES"
        filename += ".pptx"
        mime = "application/vnd.openxmlformats-officedocument.presentationml.presentation"

    st.download_button("⬇ Download Report", data=data_bytes, file_name=filename, mime=mime)

    # Schedule (simple stub)
    st.subheader("Scheduled Reports (Stub)")
    s1, s2 = st.columns(2)
    with s1:
        sch_enabled = st.checkbox("Enable Scheduling")
    with s2:
        sch_freq = st.selectbox("Frequency", ["Daily", "Weekly", "Monthly"], index=1)
    if sch_enabled:
        st.success(f"Scheduling enabled: {sch_freq}")

    # Recent exports history
    if st.button("Save to Export History"):
        st.session_state.recent_exports.append({"date": datetime.now(), "type": rtype, "format": fmt, "status": "Completed"})
    if st.session_state.recent_exports:
        st.subheader("Recent Exports")
        st.table(pd.DataFrame(st.session_state.recent_exports))

# ----------------------------
# App Entrypoint
# ----------------------------
def main():
    init_session_state()
    selected_tab = render_global_sidebar()

    if selected_tab == "Executive Summary":
        executive_summary_tab()
    elif selected_tab == "Product Analytics":
        product_analytics_tab()
    elif selected_tab == "Region Details":
        region_details_tab()
    elif selected_tab == "Forecasting & Demand":
        forecasting_demand_planning_tab()
    elif selected_tab == "Alerts":
        alerts_tab()
    else:
        reports_export_tab()

if __name__ == "__main__":
    main()
