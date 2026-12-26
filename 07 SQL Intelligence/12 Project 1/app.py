import html
import os
import sys
from datetime import date

import altair as alt
import pandas as pd
import psycopg2
import streamlit as st

# Add the current directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), "."))

from Database import conn
from customers import Customer
from products import Product
from sales import Sale
from sales_items import SaleItem

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Smart Inventory and Billing System",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_OPTIONS = [
    "Dashboard",
    "Customer Management",
    "Product Management",
    "Sales Management",
    "Analytics & Reports",
]

NAV_LABELS = {
    "Dashboard": "📊  Dashboard",
    "Customer Management": "👥  Customers",
    "Product Management": "📦  Products",
    "Sales Management": "🧾  Sales & Billing",
    "Analytics & Reports": "📈  Analytics & Reports",
}


# ---------------------------------------------------------------------------
# Database Initialization
# ---------------------------------------------------------------------------
def initialize_tables():
    """Initialize required database tables and synchronize ID sequences."""
    try:
        Customer.create_table()
        Product.create_table()
        Sale.create_table()
        SaleItem.create_table()

        cur = conn.cursor()
        cur.execute("SELECT setval('customers_id_seq', (SELECT MAX(id) FROM customers))")
        cur.execute("SELECT setval('products_id_seq', (SELECT MAX(id) FROM products))")
        cur.execute("SELECT setval('sales_id_seq', (SELECT MAX(id) FROM sales))")
        cur.execute("SELECT setval('sale_items_id_seq', (SELECT MAX(id) FROM sale_items))")
        conn.commit()
        cur.close()

        st.toast("Database tables initialized successfully!", icon="✅")
    except Exception as e:
        st.error(f"Error initializing tables: {e}")


# ---------------------------------------------------------------------------
# Styling & UI Components
# ---------------------------------------------------------------------------
def apply_custom_styles():
    """Apply cohesive, theme-adaptive SaaS styling across the application."""
    st.html(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }

        /* Tighter, intentional workspace spacing */
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1360px;
        }

        /* Tabular numerals for clean prices, counts, and tables */
        [data-testid="stMetricValue"],
        [data-testid="stDataFrame"],
        .tabular-nums {
            font-variant-numeric: tabular-nums;
        }

        /* Metric card refinement */
        [data-testid="stMetric"] {
            border-radius: 14px;
            padding: 1rem 1.15rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 18px rgba(79, 70, 229, 0.08);
        }
        [data-testid="stMetricLabel"] p {
            font-size: 0.84rem;
            font-weight: 600;
            letter-spacing: 0.01em;
            opacity: 0.82;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.75rem;
            font-weight: 700;
        }

        /* Sidebar navigation alignment & polish */
        [data-testid="stSidebar"] .stButton button {
            justify-content: flex-start !important;
            text-align: left !important;
            border-radius: 10px !important;
            padding: 0.58rem 0.9rem !important;
            font-weight: 500 !important;
            transition: all 0.15s ease !important;
        }
        [data-testid="stSidebar"] .stButton button[kind="primary"] {
            font-weight: 600 !important;
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.22) !important;
        }

        /* Segmented action tabs polish */
        [data-testid="stSegmentedControl"] {
            margin-bottom: 0.75rem;
        }

        /* Bordered containers */
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 14px !important;
        }

        /* Custom UI blocks */
        .sb-brand-card {
            display: flex;
            align-items: center;
            gap: 0.78rem;
            padding: 0.9rem 0.95rem;
            border-radius: 14px;
            background: linear-gradient(135deg, rgba(79, 70, 229, 0.14), rgba(14, 165, 233, 0.10));
            border: 1px solid rgba(99, 102, 241, 0.25);
            margin-bottom: 1.1rem;
        }
        .sb-brand-icon {
            width: 40px;
            height: 40px;
            border-radius: 11px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            background: linear-gradient(135deg, #4F46E5, #0EA5E9);
            color: #FFFFFF;
            box-shadow: 0 4px 10px rgba(79, 70, 229, 0.28);
            flex-shrink: 0;
        }
        .sb-brand-title {
            font-size: 0.98rem;
            font-weight: 700;
            line-height: 1.2;
            margin: 0;
        }
        .sb-brand-sub {
            font-size: 0.75rem;
            opacity: 0.75;
            margin: 0.15rem 0 0 0;
        }
        .sb-section-label {
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            opacity: 0.55;
            margin: 0.25rem 0 0.45rem 0.2rem;
        }
        .sb-status-card {
            margin-top: 1.25rem;
            padding: 0.85rem 0.95rem;
            border-radius: 12px;
            background: rgba(128, 128, 128, 0.08);
            border: 1px solid rgba(128, 128, 128, 0.18);
            font-size: 0.78rem;
        }
        .sb-status-row {
            display: flex;
            align-items: center;
            gap: 0.45rem;
            font-weight: 600;
            margin-bottom: 0.25rem;
        }
        .sb-dot {
            width: 8px;
            height: 8px;
            border-radius: 999px;
            background: #10B981;
            box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.2);
            display: inline-block;
        }
        .page-hero {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            padding: 1.2rem 1.45rem;
            border-radius: 16px;
            background: linear-gradient(135deg, rgba(79, 70, 229, 0.09), rgba(14, 165, 233, 0.06));
            border: 1px solid rgba(99, 102, 241, 0.22);
            margin-bottom: 1.15rem;
        }
        .page-hero-badge {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            padding: 0.22rem 0.6rem;
            border-radius: 999px;
            background: rgba(79, 70, 229, 0.14);
            color: #6366F1;
            border: 1px solid rgba(99, 102, 241, 0.24);
            margin-bottom: 0.4rem;
        }
        .page-hero-title {
            font-size: 1.55rem;
            font-weight: 800;
            line-height: 1.2;
            margin: 0;
            letter-spacing: -0.02em;
        }
        .page-hero-sub {
            font-size: 0.9rem;
            opacity: 0.78;
            margin: 0.28rem 0 0 0;
        }
        .page-hero-pill {
            padding: 0.45rem 0.85rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            background: rgba(128, 128, 128, 0.10);
            border: 1px solid rgba(128, 128, 128, 0.20);
            white-space: nowrap;
        }
        .empty-card {
            text-align: center;
            padding: 2.2rem 1.2rem;
            border-radius: 14px;
            border: 1px dashed rgba(128, 128, 128, 0.30);
            background: rgba(128, 128, 128, 0.04);
        }
        .empty-card-icon {
            font-size: 2rem;
            margin-bottom: 0.4rem;
        }
        .empty-card-title {
            font-size: 1rem;
            font-weight: 700;
            margin-bottom: 0.25rem;
        }
        .empty-card-text {
            font-size: 0.86rem;
            opacity: 0.72;
        }
        .pos-banner {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 0.75rem;
            padding: 0.85rem 1.15rem;
            border-radius: 12px;
            background: rgba(16, 185, 129, 0.10);
            border: 1px solid rgba(16, 185, 129, 0.30);
            margin: 0.65rem 0 1rem 0;
        }
        .invoice-paper {
            background: #FFFFFF;
            color: #0F172A;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 2rem 2.15rem;
            box-shadow: 0 12px 32px rgba(15, 23, 42, 0.09);
            max-width: 760px;
            margin: 0.5rem auto 1rem auto;
        }
        .invoice-top {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 1rem;
            padding-bottom: 1.25rem;
            border-bottom: 2px solid #F1F5F9;
        }
        .invoice-brand {
            font-size: 1.15rem;
            font-weight: 800;
            color: #0F172A;
            letter-spacing: -0.01em;
        }
        .invoice-brand-sub {
            font-size: 0.78rem;
            color: #64748B;
            margin-top: 0.2rem;
        }
        .invoice-badge {
            display: inline-block;
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 700;
            background: #EEF2FF;
            color: #4338CA;
            border: 1px solid #C7D2FE;
        }
        .invoice-meta {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1rem;
            padding: 1rem 0;
            border-bottom: 1px solid #E2E8F0;
        }
        .invoice-meta-label {
            font-size: 0.7rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #64748B;
        }
        .invoice-meta-val {
            font-size: 0.94rem;
            font-weight: 600;
            color: #0F172A;
            margin-top: 0.2rem;
        }
        .invoice-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 1.1rem;
            font-size: 0.9rem;
            font-variant-numeric: tabular-nums;
        }
        .invoice-table th {
            text-align: left;
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #64748B;
            padding: 0.65rem 0.5rem;
            border-bottom: 1.5px solid #CBD5E1;
        }
        .invoice-table td {
            padding: 0.75rem 0.5rem;
            border-bottom: 1px solid #F1F5F9;
            color: #1E293B;
        }
        .invoice-table th.num,
        .invoice-table td.num {
            text-align: right;
        }
        .invoice-total-box {
            display: flex;
            justify-content: flex-end;
            margin-top: 1.1rem;
            padding-top: 0.9rem;
            border-top: 2px solid #0F172A;
        }
        .invoice-total-inner {
            min-width: 240px;
        }
        .invoice-total-row {
            display: flex;
            justify-content: space-between;
            font-size: 0.86rem;
            color: #475569;
            margin-bottom: 0.35rem;
        }
        .invoice-grand-total {
            display: flex;
            justify-content: space-between;
            font-size: 1.2rem;
            font-weight: 800;
            color: #0F172A;
            margin-top: 0.35rem;
        }
        .invoice-footer {
            margin-top: 1.5rem;
            padding-top: 1rem;
            border-top: 1px dashed #CBD5E1;
            text-align: center;
            font-size: 0.78rem;
            color: #64748B;
        }
        </style>
        """
    )


def render_page_header(badge: str, title: str, subtitle: str, pill_text: str | None = None):
    """Render a consistent top hero header for each workspace page."""
    pill_html = (
        f'<div class="page-hero-pill">{html.escape(pill_text)}</div>' if pill_text else ""
    )
    st.html(
        f"""
        <div class="page-hero">
            <div>
                <div class="page-hero-badge">{html.escape(badge)}</div>
                <div class="page-hero-title">{html.escape(title)}</div>
                <div class="page-hero-sub">{html.escape(subtitle)}</div>
            </div>
            {pill_html}
        </div>
        """
    )


def render_empty_state(icon: str, title: str, message: str):
    """Render a clean empty-state placeholder card."""
    st.html(
        f"""
        <div class="empty-card">
            <div class="empty-card-icon">{html.escape(icon)}</div>
            <div class="empty-card-title">{html.escape(title)}</div>
            <div class="empty-card-text">{html.escape(message)}</div>
        </div>
        """
    )


def set_navigation(page_name: str, sub_key: str | None = None, sub_val: str | None = None):
    """Navigate to a top-level page and optionally pre-select a sub-action."""
    st.session_state.menu_option = page_name
    if sub_key and sub_val:
        st.session_state[sub_key] = sub_val


def render_action_tabs(key: str, action_labels: dict[str, str], default_action: str) -> str:
    """Render horizontal segmented action tabs backed cleanly by session state."""
    if key not in st.session_state:
        st.session_state[key] = default_action
    return st.segmented_control(
        "Select Action",
        options=list(action_labels.keys()),
        required=True,
        format_func=lambda x: action_labels[x],
        label_visibility="collapsed",
        key=key,
    )


def refresh_sequence(seq_name: str, table_name: str):
    """Synchronize a PostgreSQL serial sequence with the table's current max ID."""
    cur = conn.cursor()
    cur.execute(f"SELECT setval('{seq_name}', (SELECT MAX(id) FROM {table_name}))")
    conn.commit()
    cur.close()


def render_sidebar() -> str:
    """Render branded sidebar navigation and return the selected menu option."""
    if "menu_option" not in st.session_state:
        st.session_state.menu_option = "Dashboard"

    with st.sidebar:
        st.html(
            """
            <div class="sb-brand-card">
                <div class="sb-brand-icon">🏪</div>
                <div>
                    <div class="sb-brand-title">Smart Inventory</div>
                    <div class="sb-brand-sub">Billing &amp; POS Suite</div>
                </div>
            </div>
            <div class="sb-section-label">Workspace</div>
            """
        )

        for opt in NAV_OPTIONS:
            is_active = st.session_state.menu_option == opt
            st.button(
                NAV_LABELS[opt],
                key=f"nav_btn_{opt}",
                type="primary" if is_active else "tertiary",
                width="stretch",
                on_click=set_navigation,
                args=(opt,),
            )

        st.html(
            f"""
            <div class="sb-status-card">
                <div class="sb-status-row">
                    <span class="sb-dot"></span>
                    <span>System Online</span>
                </div>
                <div style="opacity:0.74;">PostgreSQL &bull; Ecommerce DB</div>
                <div style="opacity:0.65; margin-top:0.2rem;">{date.today().strftime('%b %d, %Y')}</div>
            </div>
            """
        )

    return st.session_state.menu_option


def build_daily_revenue_chart(df: pd.DataFrame):
    """Create a polished Altair area/line chart for daily revenue trends."""
    chart_df = df.copy()
    chart_df["Date"] = pd.to_datetime(chart_df["Date"])
    return (
        alt.Chart(chart_df)
        .mark_area(
            line={"color": "#4F46E5", "width": 2.5},
            point={"color": "#4F46E5", "filled": True, "size": 55},
            color=alt.Gradient(
                gradient="linear",
                stops=[
                    alt.GradientStop(color="rgba(79, 70, 229, 0.32)", offset=0),
                    alt.GradientStop(color="rgba(79, 70, 229, 0.02)", offset=1),
                ],
                x1=1,
                x2=1,
                y1=1,
                y2=0,
            ),
        )
        .encode(
            x=alt.X("Date:T", title="Date", axis=alt.Axis(format="%b %d")),
            y=alt.Y("Revenue:Q", title="Revenue ($)", axis=alt.Axis(format="$,.0f")),
            tooltip=[
                alt.Tooltip("Date:T", title="Date", format="%Y-%m-%d"),
                alt.Tooltip("Revenue:Q", title="Revenue", format="$,.2f"),
            ],
        )
        .properties(height=280)
        .interactive()
    )


def render_invoice_html(sale, items):
    """Render a crisp, commercial-grade receipt/invoice card."""
    sale_id, customer_name, sale_date, total_amount = sale
    total_val = float(total_amount or 0.0)
    status_label = "PAID" if total_val > 0 else "OPEN ORDER"

    rows_html = []
    total_units = 0
    for prod_name, qty, unit_price, line_total in items:
        total_units += int(qty)
        rows_html.append(
            "<tr>"
            f"<td>{html.escape(str(prod_name))}</td>"
            f'<td class="num">{int(qty)}</td>'
            f'<td class="num">${float(unit_price):,.2f}</td>'
            f'<td class="num"><strong>${float(line_total):,.2f}</strong></td>'
            "</tr>"
        )

    st.html(
        f"""
        <div class="invoice-paper">
            <div class="invoice-top">
                <div>
                    <div class="invoice-brand">🏪 Smart Inventory &amp; Billing System</div>
                    <div class="invoice-brand-sub">Official Point-of-Sale Sales Receipt</div>
                </div>
                <div style="text-align:right;">
                    <div class="invoice-badge">{status_label}</div>
                    <div style="font-size:0.85rem; font-weight:700; color:#334155; margin-top:0.45rem;">
                        INV-{int(sale_id):04d}
                    </div>
                </div>
            </div>
            <div class="invoice-meta">
                <div>
                    <div class="invoice-meta-label">Billed To</div>
                    <div class="invoice-meta-val">{html.escape(str(customer_name))}</div>
                </div>
                <div>
                    <div class="invoice-meta-label">Sale ID</div>
                    <div class="invoice-meta-val">#{int(sale_id)}</div>
                </div>
                <div>
                    <div class="invoice-meta-label">Invoice Date</div>
                    <div class="invoice-meta-val">{html.escape(str(sale_date))}</div>
                </div>
            </div>
            <table class="invoice-table">
                <thead>
                    <tr>
                        <th>Item Description</th>
                        <th class="num">Qty</th>
                        <th class="num">Unit Price</th>
                        <th class="num">Line Total</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join(rows_html)}
                </tbody>
            </table>
            <div class="invoice-total-box">
                <div class="invoice-total-inner">
                    <div class="invoice-total-row">
                        <span>Line Items / Units</span>
                        <span>{len(items)} items ({total_units} units)</span>
                    </div>
                    <div class="invoice-grand-total">
                        <span>Total Amount</span>
                        <span>${total_val:,.2f}</span>
                    </div>
                </div>
            </div>
            <div class="invoice-footer">
                Thank you for your business! &bull; Generated on {date.today().strftime('%Y-%m-%d')}
            </div>
        </div>
        """
    )


def format_receipt_text(sale, items) -> str:
    """Create a plain-text downloadable receipt matching the invoice data."""
    sale_id, customer_name, sale_date, total_amount = sale
    lines = [
        "================================================",
        "       SMART INVENTORY & BILLING SYSTEM",
        "             OFFICIAL SALES RECEIPT",
        "================================================",
        f"Invoice No : INV-{int(sale_id):04d} (Sale #{sale_id})",
        f"Customer   : {customer_name}",
        f"Date       : {sale_date}",
        "------------------------------------------------",
        f"{'Product':<22} {'Qty':>4} {'Price':>9} {'Total':>9}",
        "------------------------------------------------",
    ]
    for prod_name, qty, unit_price, line_total in items:
        short_name = str(prod_name)[:22]
        price_str = f"${float(unit_price):,.2f}"
        total_str = f"${float(line_total):,.2f}"
        lines.append(f"{short_name:<22} {int(qty):>4} {price_str:>9} {total_str:>9}")
    grand_str = f"${float(total_amount or 0.0):,.2f}"
    lines.extend(
        [
            "------------------------------------------------",
            f"{'TOTAL AMOUNT':<37} {grand_str:>10}",
            "================================================",
            "         Thank you for your business!",
        ]
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Page Views
# ---------------------------------------------------------------------------
def render_dashboard():
    """Render the executive Dashboard view."""
    render_page_header(
        badge="Overview",
        title="Smart Inventory & Billing Dashboard",
        subtitle="Real-time snapshot of customers, catalog inventory health, and sales revenue.",
        pill_text=f"📅 {date.today().strftime('%A, %b %d, %Y')}",
    )

    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM customers")
        customer_count = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM products")
        product_count = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM sales")
        sales_count = cur.fetchone()[0]

        cur.execute("SELECT COALESCE(SUM(total_amount), 0) FROM sales")
        total_revenue = float(cur.fetchone()[0] or 0.0)

        cur.execute("SELECT COUNT(*) FROM products WHERE quantity < 10")
        low_stock_count = cur.fetchone()[0]

        cur.execute("SELECT COALESCE(SUM(price * quantity), 0) FROM products")
        inventory_value = float(cur.fetchone()[0] or 0.0)

        cur.execute(
            """SELECT s.id, c.name, s.date, s.total_amount
               FROM sales s JOIN customers c ON s.customer_id = c.id
               ORDER BY s.date DESC, s.id DESC
               LIMIT 5"""
        )
        recent_sales = cur.fetchall()

        cur.execute(
            """SELECT date, SUM(total_amount) AS daily_total
               FROM sales
               GROUP BY date
               ORDER BY date"""
        )
        daily_trend = cur.fetchall()

        cur.execute("SELECT name, quantity, price FROM products ORDER BY quantity ASC LIMIT 6")
        stock_snapshot = cur.fetchall()
        cur.close()

        # KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Customers", f"{customer_count:,}", delta="Registered accounts", delta_color="off", border=True)
        col2.metric(
            "Total Products",
            f"{product_count:,}",
            delta=f"{low_stock_count} low stock" if low_stock_count else "All well-stocked",
            delta_color="inverse" if low_stock_count else "normal",
            border=True,
        )
        col3.metric("Total Sales", f"{sales_count:,}", delta="Completed orders", delta_color="off", border=True)
        col4.metric(
            "Total Revenue",
            f"${total_revenue:,.2f}",
            delta=f"Stock value ${inventory_value:,.2f}",
            delta_color="off",
            border=True,
        )

        # Quick Actions Bar
        st.markdown("")
        q1, q2, q3, q4 = st.columns(4)
        q1.button(
            "🧾 Create New Sale",
            width="stretch",
            type="primary",
            on_click=set_navigation,
            args=("Sales Management", "sales_action_ctrl", "Create New Sale"),
        )
        q2.button(
            "👤 Add Customer",
            width="stretch",
            on_click=set_navigation,
            args=("Customer Management", "customer_action_ctrl", "Add New Customer"),
        )
        q3.button(
            "📦 Add Product",
            width="stretch",
            on_click=set_navigation,
            args=("Product Management", "product_action_ctrl", "Add New Product"),
        )
        q4.button(
            "📈 Open Analytics",
            width="stretch",
            on_click=set_navigation,
            args=("Analytics & Reports", "analytics_action_ctrl", "Sales Summary"),
        )

        st.markdown("")
        left_col, right_col = st.columns([1.45, 1.0], gap="medium")

        with left_col:
            with st.container(border=True):
                st.subheader("Revenue Trend & Recent Sales")
                if daily_trend:
                    trend_df = pd.DataFrame(
                        [(row[0], float(row[1] or 0.0)) for row in daily_trend],
                        columns=["Date", "Revenue"],
                    )
                    st.altair_chart(build_daily_revenue_chart(trend_df), width="stretch", theme="streamlit")
                else:
                    render_empty_state(
                        "🧾",
                        "No Sales Activity Yet",
                        "Create your first customer sale in Sales & Billing to see revenue trends here.",
                    )

                if recent_sales:
                    st.caption("Latest Transactions")
                    recent_df = pd.DataFrame(
                        [
                            {
                                "Sale ID": int(r[0]),
                                "Customer": r[1],
                                "Date": r[2],
                                "Total": float(r[3] or 0.0),
                            }
                            for r in recent_sales
                        ]
                    )
                    st.dataframe(
                        recent_df,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Sale ID": st.column_config.NumberColumn("ID", width="small", format="#%d"),
                            "Customer": st.column_config.TextColumn("Customer"),
                            "Date": st.column_config.DateColumn("Date"),
                            "Total": st.column_config.NumberColumn("Total", format="dollar"),
                        },
                    )

        with right_col:
            with st.container(border=True):
                st.subheader("Inventory Health Watchlist")
                if stock_snapshot:
                    stock_df = pd.DataFrame(
                        [
                            {
                                "Product": p[0],
                                "Units": int(p[1]),
                                "Price": float(p[2] or 0.0),
                                "Status": "🔴 Out" if p[1] <= 0 else ("🟡 Low" if p[1] < 10 else "🟢 Healthy"),
                            }
                            for p in stock_snapshot
                        ]
                    )
                    st.dataframe(
                        stock_df,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Product": st.column_config.TextColumn("Product"),
                            "Units": st.column_config.ProgressColumn(
                                "Stock", min_value=0, max_value=max(20, int(stock_df["Units"].max())), format="%d"
                            ),
                            "Price": st.column_config.NumberColumn("Price", format="dollar", width="small"),
                            "Status": st.column_config.TextColumn("Status", width="small"),
                        },
                    )
                else:
                    render_empty_state(
                        "📦",
                        "Catalog Is Empty",
                        "Add products to your catalog to monitor stock levels and inventory value.",
                    )

    except Exception:
        st.warning("Database statistics not available yet.")


def render_customer_management():
    """Render Customer Management CRUD workflows."""
    render_page_header(
        badge="Customers",
        title="Customer Management",
        subtitle="Maintain your customer directory, contact records, and account details.",
    )

    action_labels = {
        "View All Customers": "📋 View All Customers",
        "Add New Customer": "➕ Add New Customer",
        "Update Customer": "✏️ Update Customer",
        "Delete Customer": "🗑️ Delete Customer",
    }
    customer_action = render_action_tabs("customer_action_ctrl", action_labels, "View All Customers")

    if customer_action == "View All Customers":
        try:
            customers = Customer.get_all_customers()
            if customers:
                c1, c2 = st.columns([2.5, 1])
                with c1:
                    search_query = st.text_input(
                        "Search Customers",
                        placeholder="🔍 Search by customer name, contact, or ID...",
                        label_visibility="collapsed",
                    )
                with c2:
                    st.metric("Total Customers", len(customers), border=True)

                df = pd.DataFrame(customers, columns=["ID", "Customer Name", "Contact Information"])
                if search_query:
                    q = search_query.strip().lower()
                    mask = (
                        df["Customer Name"].astype(str).str.lower().str.contains(q, na=False)
                        | df["Contact Information"].astype(str).str.lower().str.contains(q, na=False)
                        | df["ID"].astype(str).str.contains(q, na=False)
                    )
                    df = df[mask]

                if not df.empty:
                    st.dataframe(
                        df,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "ID": st.column_config.NumberColumn("ID", width="small", format="#%d"),
                            "Customer Name": st.column_config.TextColumn("Customer Name", width="medium"),
                            "Contact Information": st.column_config.TextColumn("Contact Information", width="large"),
                        },
                    )
                    st.caption(f"Showing {len(df)} of {len(customers)} customer(s)")
                else:
                    render_empty_state("🔍", "No Matching Customers", "Try clearing or adjusting your search query.")
            else:
                render_empty_state("👥", "No Customers Found", "Add your first customer using the 'Add New Customer' tab.")
        except Exception as e:
            st.error(f"Error retrieving customers: {e}")

    elif customer_action == "Add New Customer":
        form_col, side_col = st.columns([1.6, 1], gap="medium")
        with form_col:
            with st.container(border=True):
                st.subheader("Add New Customer")
                st.caption("Register a new customer profile for billing and purchase tracking.")
                with st.form("add_customer_form"):
                    name = st.text_input("Customer Name", placeholder="e.g., Jane Doe or Acme Retail")
                    contact = st.text_input("Contact Information", placeholder="e.g., +1 555-0192 or jane@example.com")
                    submitted = st.form_submit_button("Add Customer", type="primary", width="stretch")

                    if submitted:
                        if name and contact:
                            try:
                                Customer.insert_customer(name, contact)
                                st.success(f"Customer '{name}' added successfully!")
                                refresh_sequence("customers_id_seq", "customers")
                            except Exception as e:
                                st.error(f"Error adding customer: {e}")
                        else:
                            st.warning("Please fill in all fields.")
        with side_col:
            with st.container(border=True):
                st.markdown("**Tips for clean records**")
                st.caption(
                    "• Use full customer or business names for unambiguous invoice receipts.\n\n"
                    "• Include either a phone number or email address in Contact Information."
                )

    elif customer_action == "Update Customer":
        try:
            customers = Customer.get_all_customers()
            if customers:
                customer_lookup = {c[0]: f"{c[1]} (ID: {c[0]})" for c in customers}
                customer_ids = [c[0] for c in customers]

                form_col, info_col = st.columns([1.6, 1], gap="medium")
                customer = None
                with form_col:
                    with st.container(border=True):
                        st.subheader("Update Customer")
                        selected_id = st.selectbox(
                            "Select Customer to Update",
                            customer_ids,
                            format_func=lambda cid: customer_lookup.get(cid, str(cid)),
                        )

                        if selected_id:
                            cur = conn.cursor()
                            cur.execute("SELECT * FROM customers WHERE id = %s", (selected_id,))
                            customer = cur.fetchone()
                            cur.close()

                            if customer:
                                with st.form(f"update_customer_form_{selected_id}"):
                                    name = st.text_input(
                                        "Customer Name", value=customer[1], key=f"upd_cust_name_{selected_id}"
                                    )
                                    contact = st.text_input(
                                        "Contact Information", value=customer[2], key=f"upd_cust_contact_{selected_id}"
                                    )
                                    submitted = st.form_submit_button("Update Customer", type="primary", width="stretch")

                                    if submitted:
                                        try:
                                            Customer.update_customer(selected_id, name, contact)
                                            st.success(f"Customer '{name}' updated successfully!")
                                        except Exception as e:
                                            st.error(f"Error updating customer: {e}")
                with info_col:
                    if selected_id and customer:
                        with st.container(border=True):
                            st.markdown("**Current Record**")
                            st.metric("Customer ID", f"#{customer[0]}", border=True)
                            st.write(f"**Name:** {customer[1]}")
                            st.write(f"**Contact:** {customer[2]}")
            else:
                render_empty_state("👥", "No Customers Available", "Create a customer first before updating records.")
        except Exception as e:
            st.error(f"Error retrieving customers: {e}")

    elif customer_action == "Delete Customer":
        try:
            customers = Customer.get_all_customers()
            if customers:
                with st.container(border=True):
                    st.subheader("Delete Customer")
                    customer_options = {f"{c[1]} (ID: {c[0]})": c[0] for c in customers}
                    selected_customer = st.selectbox("Select Customer to Delete", list(customer_options.keys()))

                    if selected_customer:
                        customer_id = customer_options[selected_customer]
                        st.warning(
                            f"You are about to permanently remove **{selected_customer}** from the customer directory."
                        )

                    if st.button("🗑️ Delete Customer", type="primary"):
                        if selected_customer:
                            customer_id = customer_options[selected_customer]
                            try:
                                Customer.delete_customer(customer_id)
                                st.success(f"Customer '{selected_customer}' deleted successfully!")
                                refresh_sequence("customers_id_seq", "customers")
                            except Exception as e:
                                st.error(f"Error deleting customer: {e}")
                        else:
                            st.warning("Please select a customer to delete.")
            else:
                render_empty_state("👥", "No Customers Available", "There are currently no customers to delete.")
        except Exception as e:
            st.error(f"Error retrieving customers: {e}")


def render_product_management():
    """Render Product Management catalog and inventory workflows."""
    render_page_header(
        badge="Inventory",
        title="Product Management",
        subtitle="Manage catalog pricing, product descriptions, and real-time stock quantities.",
    )

    action_labels = {
        "View All Products": "📋 View All Products",
        "Add New Product": "➕ Add New Product",
        "Update Product": "✏️ Update Product",
        "Delete Product": "🗑️ Delete Product",
    }
    product_action = render_action_tabs("product_action_ctrl", action_labels, "View All Products")

    if product_action == "View All Products":
        try:
            products = Product.view_products()
            if products:
                total_units = sum(int(p[4]) for p in products)
                total_val = sum(float(p[3]) * int(p[4]) for p in products)
                low_count = sum(1 for p in products if int(p[4]) < 10)

                k1, k2, k3, k4 = st.columns(4)
                k1.metric("Total Products", len(products), border=True)
                k2.metric("Total Units", f"{total_units:,}", border=True)
                k3.metric("Inventory Value", f"${total_val:,.2f}", border=True)
                k4.metric("Low Stock (<10)", low_count, border=True)

                st.markdown("")
                f1, f2 = st.columns([2, 1.3])
                with f1:
                    search_prod = st.text_input(
                        "Search Products",
                        placeholder="🔍 Search by product name, description, or ID...",
                        label_visibility="collapsed",
                    )
                with f2:
                    stock_filter = st.segmented_control(
                        "Stock Filter",
                        options=["All", "In Stock", "Low Stock", "Out of Stock"],
                        default="All",
                        required=True,
                        label_visibility="collapsed",
                    )

                rows = []
                for p in products:
                    qty = int(p[4])
                    price_val = float(p[3])
                    if qty <= 0:
                        status = "🔴 Out of Stock"
                    elif qty < 10:
                        status = "🟡 Low Stock"
                    else:
                        status = "🟢 In Stock"
                    rows.append(
                        {
                            "ID": int(p[0]),
                            "Product Name": p[1],
                            "Description": p[2] or "",
                            "Price": price_val,
                            "Quantity": qty,
                            "Stock Value": price_val * qty,
                            "Status": status,
                        }
                    )

                df = pd.DataFrame(rows)
                if stock_filter == "In Stock":
                    df = df[df["Quantity"] >= 10]
                elif stock_filter == "Low Stock":
                    df = df[(df["Quantity"] > 0) & (df["Quantity"] < 10)]
                elif stock_filter == "Out of Stock":
                    df = df[df["Quantity"] <= 0]

                if search_prod:
                    q = search_prod.strip().lower()
                    mask = (
                        df["Product Name"].str.lower().str.contains(q, na=False)
                        | df["Description"].str.lower().str.contains(q, na=False)
                        | df["ID"].astype(str).str.contains(q, na=False)
                    )
                    df = df[mask]

                if not df.empty:
                    st.dataframe(
                        df,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "ID": st.column_config.NumberColumn("ID", width="small", format="#%d"),
                            "Product Name": st.column_config.TextColumn("Product Name", width="medium"),
                            "Description": st.column_config.TextColumn("Description", width="large"),
                            "Price": st.column_config.NumberColumn("Unit Price", format="dollar", width="small"),
                            "Quantity": st.column_config.NumberColumn("Qty", format="%d", width="small"),
                            "Stock Value": st.column_config.NumberColumn("Value", format="dollar", width="small"),
                            "Status": st.column_config.TextColumn("Status", width="small"),
                        },
                    )
                    st.caption(f"Showing {len(df)} of {len(products)} product(s)")
                else:
                    render_empty_state("🔍", "No Matching Products", "Adjust your search or stock filter.")
            else:
                render_empty_state("📦", "No Products Found", "Add your first inventory item using 'Add New Product'.")
        except Exception as e:
            st.error(f"Error retrieving products: {e}")

    elif product_action == "Add New Product":
        with st.container(border=True):
            st.subheader("Add New Product")
            st.caption("Define product details, unit price, and initial stock count.")
            with st.form("add_product_form"):
                name = st.text_input("Product Name", placeholder="e.g., Wireless Mechanical Keyboard")
                c1, c2 = st.columns(2)
                with c1:
                    price = st.number_input("Price ($)", min_value=0.0, step=0.01)
                with c2:
                    quantity = st.number_input("Quantity", min_value=0, step=1)
                description = st.text_area("Description", placeholder="Key specifications, SKU notes, or supplier details...")
                submitted = st.form_submit_button("Add Product", type="primary", width="stretch")

                if submitted:
                    if name and price >= 0 and quantity >= 0:
                        try:
                            Product.insert_product(name, description, price, quantity)
                            st.success(f"Product '{name}' added successfully!")
                            refresh_sequence("products_id_seq", "products")
                        except Exception as e:
                            st.error(f"Error adding product: {e}")
                    else:
                        st.warning("Please fill in all required fields correctly.")

    elif product_action == "Update Product":
        try:
            products = Product.view_products()
            if products:
                product_lookup = {p[0]: f"{p[1]} — ${float(p[3]):.2f} ({p[4]} in stock) [ID: {p[0]}]" for p in products}
                product_ids = [p[0] for p in products]

                with st.container(border=True):
                    st.subheader("Update Product")
                    selected_id = st.selectbox(
                        "Select Product to Update",
                        product_ids,
                        format_func=lambda pid: product_lookup.get(pid, str(pid)),
                    )

                    if selected_id:
                        product = Product.view_product_id(selected_id)
                        if product:
                            with st.form(f"update_product_form_{selected_id}"):
                                name = st.text_input(
                                    "Product Name", value=product[1], key=f"upd_prod_name_{selected_id}"
                                )
                                c1, c2 = st.columns(2)
                                with c1:
                                    price = st.number_input(
                                        "Price ($)",
                                        min_value=0.0,
                                        step=0.01,
                                        value=float(product[3]),
                                        key=f"upd_prod_price_{selected_id}",
                                    )
                                with c2:
                                    quantity = st.number_input(
                                        "Quantity",
                                        min_value=0,
                                        step=1,
                                        value=int(product[4]),
                                        key=f"upd_prod_qty_{selected_id}",
                                    )
                                description = st.text_area(
                                    "Description", value=product[2] or "", key=f"upd_prod_desc_{selected_id}"
                                )
                                submitted = st.form_submit_button("Update Product", type="primary", width="stretch")

                                if submitted:
                                    try:
                                        Product.update_product(selected_id, name, description, price, quantity)
                                        st.success(f"Product '{name}' updated successfully!")
                                    except Exception as e:
                                        st.error(f"Error updating product: {e}")
            else:
                render_empty_state("📦", "No Products Available", "Add a product first before updating inventory.")
        except Exception as e:
            st.error(f"Error retrieving products: {e}")

    elif product_action == "Delete Product":
        try:
            products = Product.view_products()
            if products:
                with st.container(border=True):
                    st.subheader("Delete Product")
                    product_options = {f"{p[1]} (ID: {p[0]})": p[0] for p in products}
                    selected_product = st.selectbox("Select Product to Delete", list(product_options.keys()))

                    if selected_product:
                        st.warning(
                            f"You are about to permanently remove **{selected_product}** from your product catalog."
                        )

                    if st.button("🗑️ Delete Product", type="primary"):
                        if selected_product:
                            product_id = product_options[selected_product]
                            try:
                                Product.delete_product(product_id)
                                st.success(f"Product '{selected_product}' deleted successfully!")
                                refresh_sequence("products_id_seq", "products")
                            except Exception as e:
                                st.error(f"Error deleting product: {e}")
                        else:
                            st.warning("Please select a product to delete.")
            else:
                render_empty_state("📦", "No Products Available", "There are currently no products to delete.")
        except Exception as e:
            st.error(f"Error retrieving products: {e}")


def render_sales_management():
    """Render Point-of-Sale checkout, sales history, and invoice generation."""
    render_page_header(
        badge="Point of Sale",
        title="Sales Management & Billing",
        subtitle="Process new customer sales, track order history, and issue itemized receipts.",
    )

    action_labels = {
        "Create New Sale": "🛒 Create New Sale",
        "View All Sales": "📋 View All Sales",
        "Generate Bill": "🧾 Generate Bill",
    }
    sales_action = render_action_tabs("sales_action_ctrl", action_labels, "Create New Sale")

    if sales_action == "Create New Sale":
        try:
            customers = Customer.get_all_customers()
            if customers:
                with st.container(border=True):
                    st.subheader("Step 1 · Order Setup")
                    customer_dict = {f"{c[1]} (ID: {c[0]})": c[0] for c in customers}

                    with st.form("create_sale_form"):
                        c1, c2 = st.columns([1.6, 1])
                        with c1:
                            selected_customer = st.selectbox("Select Customer", list(customer_dict.keys()))
                        with c2:
                            sale_date = st.date_input("Sale Date", date.today())
                        submitted = st.form_submit_button("Start New Sale", type="primary")

                        if submitted and selected_customer:
                            customer_id = customer_dict[selected_customer]
                            try:
                                cur = conn.cursor()
                                cur.execute(
                                    """INSERT INTO sales (customer_id, date, total_amount)
                                       VALUES (%s, %s, %s) RETURNING id""",
                                    (customer_id, sale_date, 0.0),
                                )
                                sale_id = cur.fetchone()[0]
                                conn.commit()
                                cur.close()

                                st.success(f"Sale created successfully with ID: {sale_id}")
                                refresh_sequence("sales_id_seq", "sales")
                                st.session_state.new_sale_id = sale_id
                            except Exception as e:
                                st.error(f"Error creating sale: {e}")

                # Active POS Session
                if "new_sale_id" in st.session_state:
                    active_id = st.session_state.new_sale_id
                    cur = conn.cursor()
                    cur.execute(
                        """SELECT s.id, c.name, s.date
                           FROM sales s JOIN customers c ON s.customer_id = c.id
                           WHERE s.id = %s""",
                        (active_id,),
                    )
                    active_sale_info = cur.fetchone()
                    cur.close()

                    cust_label = active_sale_info[1] if active_sale_info else "Customer"
                    date_label = str(active_sale_info[2]) if active_sale_info else str(date.today())

                    st.html(
                        f"""
                        <div class="pos-banner">
                            <div>
                                <strong>🟢 Active POS Session &bull; Sale #{int(active_id)}</strong>
                                <span style="opacity:0.8; margin-left:0.5rem;">
                                    Customer: {html.escape(str(cust_label))} &bull; Date: {html.escape(date_label)}
                                </span>
                            </div>
                            <span style="font-size:0.82rem; font-weight:600;">Add items below, then click Finish Sale</span>
                        </div>
                        """
                    )

                    products = Product.view_products()
                    if products:
                        left_pos, right_pos = st.columns([1.05, 1.2], gap="medium")

                        with left_pos:
                            with st.container(border=True):
                                st.subheader("Step 2 · Add Line Item")
                                product_dict = {
                                    f"{p[1]} — ${float(p[3]):.2f} ({p[4]} in stock) [ID: {p[0]}]": p[0]
                                    for p in products
                                }
                                selected_product = st.selectbox("Select Product", list(product_dict.keys()))

                                if selected_product:
                                    product_id = product_dict[selected_product]
                                    product_details = Product.view_product_id(product_id)
                                    if product_details:
                                        default_price = float(product_details[3])
                                        available_stock = int(product_details[4])

                                        with st.form("add_item_form"):
                                            q_col, p_col = st.columns(2)
                                            with q_col:
                                                quantity = st.number_input(
                                                    "Quantity",
                                                    min_value=1,
                                                    value=1,
                                                    key=f"sale_item_qty_{product_id}",
                                                )
                                            with p_col:
                                                price = st.number_input(
                                                    "Price per Item ($)",
                                                    min_value=0.0,
                                                    value=default_price,
                                                    step=0.01,
                                                    key=f"sale_item_price_{product_id}",
                                                )
                                            st.caption(
                                                f"Available stock: **{available_stock} units** &bull; "
                                                f"Line preview: **${quantity * price:,.2f}**"
                                            )
                                            submitted_item = st.form_submit_button(
                                                "➕ Add Item to Sale", type="primary", width="stretch"
                                            )

                                            if submitted_item:
                                                try:
                                                    cur = conn.cursor()
                                                    cur.execute(
                                                        """INSERT INTO sale_items (sale_id, product_id, quantity, price)
                                                           VALUES (%s, %s, %s, %s)""",
                                                        (st.session_state.new_sale_id, product_id, quantity, price),
                                                    )
                                                    conn.commit()
                                                    cur.close()

                                                    refresh_sequence("sale_items_id_seq", "sale_items")

                                                    new_quantity = product_details[4] - quantity
                                                    Product.update_product(product_id, quantity=new_quantity)
                                                    st.success("Item added to sale successfully!")
                                                except Exception as e:
                                                    st.error(f"Error adding item to sale: {e}")

                        with right_pos:
                            with st.container(border=True):
                                st.subheader("Current Order Cart")
                                cur = conn.cursor()
                                cur.execute(
                                    """SELECT p.name, si.quantity, si.price, (si.quantity * si.price) AS line_total
                                       FROM sale_items si
                                       JOIN products p ON si.product_id = p.id
                                       WHERE si.sale_id = %s
                                       ORDER BY si.id ASC""",
                                    (active_id,),
                                )
                                cart_items = cur.fetchall()
                                cur.close()

                                if cart_items:
                                    cart_df = pd.DataFrame(
                                        [
                                            {
                                                "Product": item[0],
                                                "Qty": int(item[1]),
                                                "Unit Price": float(item[2]),
                                                "Subtotal": float(item[3]),
                                            }
                                            for item in cart_items
                                        ]
                                    )
                                    running_total = float(cart_df["Subtotal"].sum())
                                    st.dataframe(
                                        cart_df,
                                        width="stretch",
                                        hide_index=True,
                                        column_config={
                                            "Product": st.column_config.TextColumn("Product"),
                                            "Qty": st.column_config.NumberColumn("Qty", width="small", format="%d"),
                                            "Unit Price": st.column_config.NumberColumn("Price", format="dollar"),
                                            "Subtotal": st.column_config.NumberColumn("Subtotal", format="dollar"),
                                        },
                                    )
                                    st.metric("Order Total", f"${running_total:,.2f}", border=True)
                                else:
                                    render_empty_state(
                                        "🛍️",
                                        "Cart Is Empty",
                                        "Select a product on the left and click 'Add Item to Sale'.",
                                    )

                                if st.button("✅ Finish Sale", type="primary", width="stretch"):
                                    try:
                                        cur = conn.cursor()
                                        cur.execute(
                                            "SELECT SUM(quantity * price) FROM sale_items WHERE sale_id = %s",
                                            (st.session_state.new_sale_id,),
                                        )
                                        total_amount = cur.fetchone()[0] or 0.0

                                        cur.execute(
                                            "UPDATE sales SET total_amount = %s WHERE id = %s",
                                            (total_amount, st.session_state.new_sale_id),
                                        )
                                        conn.commit()
                                        cur.close()

                                        st.success(f"Sale completed! Total amount: ${float(total_amount):.2f}")
                                        del st.session_state.new_sale_id
                                    except Exception as e:
                                        st.error(f"Error finalizing sale: {e}")
                    else:
                        st.info("No products available. Please add products first.")
            else:
                render_empty_state("👥", "No Customers Available", "Please add customers first before creating a sale.")
        except Exception as e:
            st.error(f"Error retrieving data: {e}")

    elif sales_action == "View All Sales":
        try:
            cur = conn.cursor()
            cur.execute(
                """SELECT s.id, c.name, s.date, s.total_amount
                   FROM sales s JOIN customers c ON s.customer_id = c.id
                   ORDER BY s.date DESC, s.id DESC"""
            )
            sales = cur.fetchall()
            cur.close()

            if sales:
                total_orders = len(sales)
                gross_rev = sum(float(s[3] or 0.0) for s in sales)
                avg_val = gross_rev / total_orders if total_orders else 0.0

                k1, k2, k3 = st.columns(3)
                k1.metric("Total Sales", total_orders, border=True)
                k2.metric("Gross Revenue", f"${gross_rev:,.2f}", border=True)
                k3.metric("Average Order Value", f"${avg_val:,.2f}", border=True)

                st.markdown("")
                search_sale = st.text_input(
                    "Search Sales",
                    placeholder="🔍 Filter by customer name, date, or Sale ID...",
                    label_visibility="collapsed",
                )

                df = pd.DataFrame(
                    [
                        {
                            "Sale ID": int(s[0]),
                            "Customer": s[1],
                            "Sale Date": s[2],
                            "Total Amount": float(s[3] or 0.0),
                        }
                        for s in sales
                    ]
                )
                if search_sale:
                    q = search_sale.strip().lower()
                    mask = (
                        df["Customer"].astype(str).str.lower().str.contains(q, na=False)
                        | df["Sale Date"].astype(str).str.contains(q, na=False)
                        | df["Sale ID"].astype(str).str.contains(q, na=False)
                    )
                    df = df[mask]

                if not df.empty:
                    st.dataframe(
                        df,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Sale ID": st.column_config.NumberColumn("Sale ID", width="small", format="#%d"),
                            "Customer": st.column_config.TextColumn("Customer", width="medium"),
                            "Sale Date": st.column_config.DateColumn("Sale Date"),
                            "Total Amount": st.column_config.NumberColumn("Total Amount", format="dollar"),
                        },
                    )
                    st.caption(f"Showing {len(df)} of {total_orders} transaction(s)")
                else:
                    render_empty_state("🔍", "No Matching Sales", "Try adjusting your filter text.")
            else:
                render_empty_state("🧾", "No Sales Found", "Transactions created via 'Create New Sale' will appear here.")
        except Exception as e:
            st.error(f"Error retrieving sales: {e}")

    elif sales_action == "Generate Bill":
        try:
            cur = conn.cursor()
            cur.execute(
                """SELECT s.id, c.name, s.date, s.total_amount
                   FROM sales s JOIN customers c ON s.customer_id = c.id
                   ORDER BY s.id DESC"""
            )
            sales = cur.fetchall()
            cur.close()

            if sales:
                sale_lookup = {
                    s[0]: f"Sale #{s[0]} — {s[1]} ({s[2]}) — ${float(s[3] or 0.0):.2f}" for s in sales
                }
                sale_ids = [s[0] for s in sales]

                with st.container(border=True):
                    sel_col, btn_col = st.columns([3, 1], vertical_alignment="bottom")
                    with sel_col:
                        selected_sale_id = st.selectbox(
                            "Select Sale Record",
                            sale_ids,
                            format_func=lambda sid: sale_lookup.get(sid, str(sid)),
                        )
                    with btn_col:
                        generate_clicked = st.button("🧾 Generate Bill", type="primary", width="stretch")

                if generate_clicked:
                    try:
                        cur = conn.cursor()
                        cur.execute(
                            """SELECT s.id, c.name, s.date, s.total_amount
                               FROM sales s JOIN customers c ON s.customer_id = c.id
                               WHERE s.id = %s""",
                            (selected_sale_id,),
                        )
                        sale = cur.fetchone()

                        if sale:
                            cur.execute(
                                """SELECT p.name, si.quantity, si.price, (si.quantity * si.price) AS total
                                   FROM sale_items si JOIN products p ON si.product_id = p.id
                                   WHERE si.sale_id = %s""",
                                (selected_sale_id,),
                            )
                            items = cur.fetchall()

                            if items:
                                render_invoice_html(sale, items)
                                _, dl_col, _ = st.columns([1.2, 1, 1.2])
                                with dl_col:
                                    st.download_button(
                                        "⬇️ Download Receipt (.txt)",
                                        data=format_receipt_text(sale, items),
                                        file_name=f"invoice_sale_{selected_sale_id}.txt",
                                        mime="text/plain",
                                        width="stretch",
                                    )
                            else:
                                st.info("No items found for this sale.")
                        else:
                            st.warning("Sale not found.")
                        cur.close()
                    except Exception as e:
                        st.error(f"Error generating bill: {e}")
            else:
                render_empty_state("🧾", "No Sales Available", "Create a sale first to generate a customer invoice.")
        except Exception as e:
            st.error(f"Error retrieving sales: {e}")


def render_analytics_reports():
    """Render Analytics & Reports dashboards and data tables."""
    render_page_header(
        badge="Intelligence",
        title="Analytics & Reports",
        subtitle="Analyze revenue trends, date-range performance, top products, and customer spend.",
    )

    action_labels = {
        "Sales Summary": "📊 Sales Summary",
        "Sales by Date Range": "📅 Sales by Date Range",
        "Top Selling Products": "🏆 Top Selling Products",
        "Low Stock Alert": "⚠️ Low Stock Alert",
        "Customer Purchase History": "🧾 Customer History",
    }
    analytics_action = render_action_tabs("analytics_action_ctrl", action_labels, "Sales Summary")

    if analytics_action == "Sales Summary":
        try:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*), SUM(total_amount) FROM sales")
            result = cur.fetchone()
            total_sales = result[0] or 0
            total_revenue = float(result[1] or 0.0)
            avg_order = total_revenue / total_sales if total_sales else 0.0

            c1, c2, c3 = st.columns(3)
            c1.metric("Total Sales", f"{total_sales:,}", border=True)
            c2.metric("Total Revenue", f"${total_revenue:,.2f}", border=True)
            c3.metric("Average Order Value", f"${avg_order:,.2f}", border=True)

            cur.execute(
                """SELECT date, SUM(total_amount) AS daily_total
                   FROM sales
                   GROUP BY date
                   ORDER BY date"""
            )
            sales_data = cur.fetchall()
            cur.close()

            st.markdown("")
            if sales_data:
                trend_df = pd.DataFrame(
                    [(row[0], float(row[1] or 0.0)) for row in sales_data],
                    columns=["Date", "Revenue"],
                )
                with st.container(border=True):
                    st.subheader("Daily Sales Trend")
                    st.altair_chart(build_daily_revenue_chart(trend_df), width="stretch", theme="streamlit")

                with st.expander("View Daily Revenue Table"):
                    st.dataframe(
                        trend_df,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Date": st.column_config.DateColumn("Date"),
                            "Revenue": st.column_config.NumberColumn("Revenue", format="dollar"),
                        },
                    )
            else:
                render_empty_state("📈", "No Sales Data Available", "Record sales to visualize daily revenue trends.")
        except Exception as e:
            st.error(f"Error generating sales summary: {e}")

    elif analytics_action == "Sales by Date Range":
        try:
            with st.container(border=True):
                st.subheader("Sales by Date Range")
                c1, c2, c3 = st.columns([1.2, 1.2, 1], vertical_alignment="bottom")
                with c1:
                    start_date = st.date_input("Start Date", date.today())
                with c2:
                    end_date = st.date_input("End Date", date.today())
                with c3:
                    fetch_report = st.button("📊 Get Sales Report", type="primary", width="stretch")

            if fetch_report:
                if start_date <= end_date:
                    cur = conn.cursor()
                    cur.execute(
                        """SELECT s.id, c.name, s.date, s.total_amount
                           FROM sales s JOIN customers c ON s.customer_id = c.id
                           WHERE s.date BETWEEN %s AND %s
                           ORDER BY s.date DESC""",
                        (start_date, end_date),
                    )
                    sales_data = cur.fetchall()
                    cur.close()

                    if sales_data:
                        total_sales_count = len(sales_data)
                        total_amount = sum(float(row[3] or 0.0) for row in sales_data)
                        avg_amount = total_amount / total_sales_count if total_sales_count else 0.0

                        m1, m2, m3 = st.columns(3)
                        m1.metric("Total Sales", total_sales_count, border=True)
                        m2.metric("Total Revenue", f"${total_amount:,.2f}", border=True)
                        m3.metric("Period Average", f"${avg_amount:,.2f}", border=True)

                        st.markdown("")
                        sales_df = pd.DataFrame(
                            [
                                {
                                    "Sale ID": int(row[0]),
                                    "Customer": row[1],
                                    "Date": row[2],
                                    "Amount": float(row[3] or 0.0),
                                }
                                for row in sales_data
                            ]
                        )
                        st.dataframe(
                            sales_df,
                            width="stretch",
                            hide_index=True,
                            column_config={
                                "Sale ID": st.column_config.NumberColumn("Sale ID", width="small", format="#%d"),
                                "Customer": st.column_config.TextColumn("Customer"),
                                "Date": st.column_config.DateColumn("Date"),
                                "Amount": st.column_config.NumberColumn("Amount", format="dollar"),
                            },
                        )
                    else:
                        render_empty_state(
                            "📅",
                            "No Sales Found",
                            f"No transactions were recorded between {start_date} and {end_date}.",
                        )
                else:
                    st.warning("End date must be after start date.")
        except Exception as e:
            st.error(f"Error retrieving sales data: {e}")

    elif analytics_action == "Top Selling Products":
        try:
            cur = conn.cursor()
            cur.execute(
                """SELECT p.name, SUM(si.quantity) AS total_quantity
                   FROM sale_items si
                   JOIN products p ON si.product_id = p.id
                   GROUP BY p.name, p.id
                   ORDER BY total_quantity DESC
                   LIMIT 10"""
            )
            top_products = cur.fetchall()
            cur.close()

            if top_products:
                top_df = pd.DataFrame(
                    [
                        {"Rank": idx + 1, "Product": row[0], "Units Sold": int(row[1])}
                        for idx, row in enumerate(top_products)
                    ]
                )
                max_units = max(int(top_df["Units Sold"].max()), 1)

                left_t, right_c = st.columns([1, 1.3], gap="medium")
                with left_t:
                    with st.container(border=True):
                        st.subheader("Top 10 Leaderboard")
                        st.dataframe(
                            top_df,
                            width="stretch",
                            hide_index=True,
                            column_config={
                                "Rank": st.column_config.NumberColumn("#", width="small", format="%d"),
                                "Product": st.column_config.TextColumn("Product"),
                                "Units Sold": st.column_config.ProgressColumn(
                                    "Units Sold", min_value=0, max_value=max_units, format="%d"
                                ),
                            },
                        )
                with right_c:
                    with st.container(border=True):
                        st.subheader("Units Sold by Product")
                        bar_chart = (
                            alt.Chart(top_df)
                            .mark_bar(cornerRadiusEnd=6, color="#4F46E5")
                            .encode(
                                x=alt.X("Units Sold:Q", title="Units Sold"),
                                y=alt.Y("Product:N", sort="-x", title=""),
                                tooltip=["Product:N", "Units Sold:Q"],
                            )
                            .properties(height=max(240, len(top_df) * 34))
                        )
                        st.altair_chart(bar_chart, width="stretch", theme="streamlit")
            else:
                render_empty_state("🏆", "No Sales Data Available", "Complete a sale to see top-selling products.")
        except Exception as e:
            st.error(f"Error retrieving top selling products: {e}")

    elif analytics_action == "Low Stock Alert":
        try:
            cur = conn.cursor()
            cur.execute("SELECT name, quantity FROM products WHERE quantity < 10 ORDER BY quantity ASC")
            low_stock = cur.fetchall()
            cur.close()

            if low_stock:
                critical_count = sum(1 for item in low_stock if int(item[1]) <= 3)
                k1, k2 = st.columns(2)
                k1.metric("Items Below Threshold (<10)", len(low_stock), border=True)
                k2.metric("Critical Stock (≤3 units)", critical_count, border=True)

                st.markdown("")
                with st.container(border=True):
                    st.subheader("Reorder Watchlist")
                    low_df = pd.DataFrame(
                        [
                            {
                                "Product": item[0],
                                "Units Remaining": int(item[1]),
                                "Alert Level": "🔴 Out of Stock"
                                if int(item[1]) <= 0
                                else ("🔴 Critical" if int(item[1]) <= 3 else "🟡 Low"),
                            }
                            for item in low_stock
                        ]
                    )
                    st.dataframe(
                        low_df,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Product": st.column_config.TextColumn("Product", width="medium"),
                            "Units Remaining": st.column_config.ProgressColumn(
                                "Stock Remaining", min_value=0, max_value=10, format="%d"
                            ),
                            "Alert Level": st.column_config.TextColumn("Severity", width="small"),
                        },
                    )
            else:
                st.success("No low stock items. All products are well-stocked!")
        except Exception as e:
            st.error(f"Error retrieving low stock products: {e}")

    elif analytics_action == "Customer Purchase History":
        try:
            customers = Customer.get_all_customers()
            if customers:
                customer_lookup = {c[0]: f"{c[1]} (ID: {c[0]})" for c in customers}
                customer_ids = [c[0] for c in customers]
                with st.container(border=True):
                    customer_id = st.selectbox(
                        "Select Customer",
                        customer_ids,
                        format_func=lambda cid: customer_lookup.get(cid, str(cid)),
                        key="analytics_customer",
                    )

                if customer_id:
                    selected_customer = customer_lookup[customer_id]
                    cur = conn.cursor()
                    cur.execute(
                        """SELECT s.id, s.date, s.total_amount
                           FROM sales s
                           WHERE s.customer_id = %s
                           ORDER BY s.date DESC""",
                        (customer_id,),
                    )
                    customer_sales = cur.fetchall()
                    cur.close()

                    if customer_sales:
                        total_purchases = sum(float(row[2] or 0.0) for row in customer_sales)
                        order_count = len(customer_sales)
                        avg_order = total_purchases / order_count if order_count else 0.0

                        m1, m2, m3 = st.columns(3)
                        m1.metric("Orders Placed", order_count, border=True)
                        m2.metric("Total Purchases by Customer", f"${total_purchases:,.2f}", border=True)
                        m3.metric("Average Order Value", f"${avg_order:,.2f}", border=True)

                        st.markdown("")
                        hist_df = pd.DataFrame(
                            [
                                {
                                    "Sale ID": int(row[0]),
                                    "Date": row[1],
                                    "Amount": float(row[2] or 0.0),
                                }
                                for row in customer_sales
                            ]
                        )
                        st.dataframe(
                            hist_df,
                            width="stretch",
                            hide_index=True,
                            column_config={
                                "Sale ID": st.column_config.NumberColumn("Sale ID", width="small", format="#%d"),
                                "Date": st.column_config.DateColumn("Purchase Date"),
                                "Amount": st.column_config.NumberColumn("Amount", format="dollar"),
                            },
                        )
                    else:
                        render_empty_state(
                            "🧾",
                            "No Purchase History",
                            f"{selected_customer} has not placed any orders yet.",
                        )
            else:
                render_empty_state("👥", "No Customers Available", "Add customers first to inspect purchase history.")
        except Exception as e:
            st.error(f"Error retrieving customer purchase history: {e}")


# ---------------------------------------------------------------------------
# App Entrypoint
# ---------------------------------------------------------------------------
apply_custom_styles()

if "tables_initialized" not in st.session_state:
    initialize_tables()
    st.session_state.tables_initialized = True

menu_option = render_sidebar()

if menu_option == "Dashboard":
    render_dashboard()
elif menu_option == "Customer Management":
    render_customer_management()
elif menu_option == "Product Management":
    render_product_management()
elif menu_option == "Sales Management":
    render_sales_management()
elif menu_option == "Analytics & Reports":
    render_analytics_reports()
