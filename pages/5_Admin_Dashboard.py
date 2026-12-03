import streamlit as st

from backend.cart import get_cart_summary
from backend.orders import get_all_orders
from backend.products import load_products
from analytics.sales_metrics import (
    get_kpi_summary,
    get_order_status_distribution,
    get_revenue_over_time,
    get_sales_by_category,
    get_top_selling_products,
)


def ensure_session_state() -> None:
    """Ensure required session state keys exist even if user opens this page directly."""
    defaults = {
        "cart": {},
        "recently_viewed": [],
        "selected_category": "All",
        "search_query": "",
        "selected_product_id": None,
        "last_order": None,
        "customer_name": "Guest Shopper",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_sidebar() -> str:
    """Render sidebar navigation, analytics controls, and store summary."""
    with st.sidebar:
        st.title("🛒 ShopSphere")
        st.caption("Admin Analytics Dashboard")
        st.divider()

        st.subheader("Dashboard Controls")
        period = st.selectbox(
            "Revenue Trend Period",
            options=["Daily", "Weekly", "Monthly"],
            index=0,
        )

        if st.button("Refresh Data", type="primary", use_container_width=True):
            st.rerun()

        st.divider()
        cart_summary = get_cart_summary(st.session_state.cart)
        st.caption(
            f"Active Session Cart: {cart_summary.get('total_items', 0)} item(s) "
            f"(${cart_summary.get('total', 0.0):,.2f})"
        )

        st.divider()
        st.page_link("app.py", label="Main Portal", icon="🧭")
        st.page_link("pages/1_Home.py", label="Home Storefront", icon="🏠")
        st.page_link("pages/2_Products.py", label="Product Catalogue", icon="🛍️")
        st.page_link("pages/3_Cart.py", label="Shopping Cart", icon="🛒")
        st.page_link("pages/4_Recommendations.py", label="Recommendations", icon="✨")
        st.page_link("pages/5_Admin_Dashboard.py", label="Admin Dashboard", icon="📊")

    return period


def render_kpi_row() -> None:
    """Render top-level business KPIs fetched from Member 3's analytics module."""
    kpis = get_kpi_summary() or {}

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Revenue", f"${kpis.get('total_revenue', 0.0):,.2f}")
    k2.metric("Total Orders", f"{kpis.get('total_orders', 0):,}")
    k3.metric("Avg Order Value", f"${kpis.get('avg_order_value', 0.0):,.2f}")
    k4.metric("Total Customers", f"{kpis.get('total_customers', 0):,}")
    k5.metric("Top Category", str(kpis.get("top_category", "N/A")))


def main() -> None:
    st.set_page_config(
        page_title="Admin Dashboard | ShopSphere",
        page_icon="📊",
        layout="wide",
    )

    ensure_session_state()
    period = render_sidebar()

    st.title("📊 Admin Sales & Revenue Dashboard")
    st.write(
        "Monitor store revenue, order volume, category performance, and product sales "
        "powered by Member 3's analytics engine and Member 2's order database."
    )

    # Top KPI Row
    render_kpi_row()
    st.divider()

    # Organized Dashboard Tabs
    tab_overview, tab_top_products, tab_orders, tab_inventory = st.tabs(
        [
            "📈 Revenue & Category Charts",
            "🏆 Top-Selling Products",
            "🧾 Orders Log",
            "📦 Product Inventory",
        ]
    )

    # Tab 1: Revenue Trend, Category Sales & Order Status Charts
    with tab_overview:
        chart_left, chart_right = st.columns([1.6, 1])

        with chart_left:
            with st.container(border=True):
                st.subheader(f"Revenue Over Time ({period})")
                rev_df = get_revenue_over_time(period=period)
                if rev_df is None or len(rev_df) == 0:
                    st.info("No revenue trend data available yet.")
                else:
                    x_col = rev_df.columns[0]
                    y_col = "revenue" if "revenue" in rev_df.columns else rev_df.columns[-1]
                    st.area_chart(rev_df, x=x_col, y=y_col, use_container_width=True)

        with chart_right:
            with st.container(border=True):
                st.subheader("Sales by Category")
                cat_df = get_sales_by_category()
                if cat_df is None or len(cat_df) == 0:
                    st.info("No category sales data available yet.")
                else:
                    x_col = "category" if "category" in cat_df.columns else cat_df.columns[0]
                    y_col = "revenue" if "revenue" in cat_df.columns else cat_df.columns[-1]
                    st.bar_chart(cat_df, x=x_col, y=y_col, use_container_width=True)

        st.write("")
        bottom_left, bottom_right = st.columns(2)

        with bottom_left:
            with st.container(border=True):
                st.subheader(f"Orders Trend ({period})")
                rev_df = get_revenue_over_time(period=period)
                if rev_df is not None and len(rev_df) > 0 and "orders" in rev_df.columns:
                    x_col = rev_df.columns[0]
                    st.line_chart(rev_df, x=x_col, y="orders", use_container_width=True)
                else:
                    st.info("Order volume trend will appear when 'orders' data is available.")

        with bottom_right:
            with st.container(border=True):
                st.subheader("Order Status Breakdown")
                status_df = get_order_status_distribution()
                if status_df is None or len(status_df) == 0:
                    st.info("No order status distribution data available yet.")
                else:
                    x_col = "status" if "status" in status_df.columns else status_df.columns[0]
                    y_col = "count" if "count" in status_df.columns else status_df.columns[-1]
                    st.bar_chart(status_df, x=x_col, y=y_col, use_container_width=True)

    # Tab 2: Top Selling Products
    with tab_top_products:
        top_n = st.slider("Number of Top Products to Display", min_value=5, max_value=20, value=10)
        top_df = get_top_selling_products(top_n=top_n)

        if top_df is None or len(top_df) == 0:
            st.info("No top-selling product analytics available yet.")
        else:
            c1, c2 = st.columns([1.2, 1])
            with c1:
                with st.container(border=True):
                    st.subheader("Revenue by Top Products")
                    x_col = "name" if "name" in top_df.columns else top_df.columns[0]
                    y_col = "revenue" if "revenue" in top_df.columns else top_df.columns[-1]
                    st.bar_chart(top_df, x=x_col, y=y_col, use_container_width=True)
            with c2:
                with st.container(border=True):
                    st.subheader("Top-Selling Products Table")
                    st.dataframe(top_df, use_container_width=True, hide_index=True)

    # Tab 3: All Orders from Member 2's Backend
    with tab_orders:
        st.subheader("Customer Orders")
        orders_data = get_all_orders()
        if orders_data is None or len(orders_data) == 0:
            st.info("No orders have been recorded yet.")
        else:
            st.dataframe(orders_data, use_container_width=True, hide_index=True)

    # Tab 4: Product Catalogue & Stock Overview from Member 2's Backend
    with tab_inventory:
        st.subheader("Product Catalogue & Stock Levels")
        products_data = load_products()
        if products_data is None or len(products_data) == 0:
            st.info("No products found in the backend.")
        else:
            st.dataframe(products_data, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()