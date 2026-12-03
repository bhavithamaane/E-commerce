import streamlit as st

from backend.products import get_categories, get_featured_products
from backend.cart import get_cart_summary
from analytics.sales_metrics import get_kpi_summary


def initialize_session_state() -> None:
    """Initialize shared session state variables used across all pages."""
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


def render_sidebar() -> None:
    """Render shared sidebar navigation, quick cart summary, and user status."""
    with st.sidebar:
        st.title("🛒 ShopSphere")
        st.caption("E-Commerce Store & Analytics")
        st.divider()

        st.subheader("Quick Navigation")
        st.page_link("app.py", label="Main Portal", icon="🧭")
        st.page_link("pages/1_Home.py", label="Home Storefront", icon="🏠")
        st.page_link("pages/2_Products.py", label="Product Catalogue", icon="🛍️")
        st.page_link("pages/3_Cart.py", label="Shopping Cart", icon="🛒")
        st.page_link("pages/4_Recommendations.py", label="Recommendations", icon="✨")
        st.page_link("pages/5_Admin_Dashboard.py", label="Admin Dashboard", icon="📊")

        st.divider()

        cart_summary = get_cart_summary(st.session_state.cart)
        total_items = cart_summary.get("total_items", 0)
        total_amount = cart_summary.get("total", 0.0)

        st.subheader("Cart Summary")
        col1, col2 = st.columns(2)
        col1.metric("Items", total_items)
        col2.metric("Total", f"${total_amount:,.2f}")

        if st.button("Go to Cart", use_container_width=True):
            st.switch_page("pages/3_Cart.py")

        st.divider()
        st.caption(f"Signed in as: {st.session_state.customer_name}")
        st.caption(f"Recently Viewed: {len(st.session_state.recently_viewed)} item(s)")


def main() -> None:
    st.set_page_config(
        page_title="ShopSphere | E-Commerce & Sales Dashboard",
        page_icon="🛒",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session_state()
    render_sidebar()

    # Header & Global Search Bar (Amazon/Flipkart style top strip)
    st.title("🛒 ShopSphere Online Store")
    st.write("Shop top products, track recently viewed items, get smart recommendations, and monitor live store analytics.")

    search_col, cat_col, btn_col = st.columns([3, 1.5, 1])
    with search_col:
        query = st.text_input(
            "Search products",
            value=st.session_state.search_query,
            placeholder="Search for electronics, fashion, accessories...",
            label_visibility="collapsed",
        )
    with cat_col:
        categories = ["All"] + list(get_categories())
        current_index = (
            categories.index(st.session_state.selected_category)
            if st.session_state.selected_category in categories
            else 0
        )
        chosen_category = st.selectbox(
            "Category",
            options=categories,
            index=current_index,
            label_visibility="collapsed",
        )
    with btn_col:
        if st.button("Search", type="primary", use_container_width=True):
            st.session_state.search_query = query
            st.session_state.selected_category = chosen_category
            st.switch_page("pages/2_Products.py")

    st.divider()

    # Store Highlights via Member 3's Analytics Module
    kpis = get_kpi_summary()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Revenue", f"${kpis.get('total_revenue', 0.0):,.2f}")
    m2.metric("Total Orders", f"{kpis.get('total_orders', 0):,}")
    m3.metric("Avg Order Value", f"${kpis.get('avg_order_value', 0.0):,.2f}")
    m4.metric("Top Category", str(kpis.get("top_category", "N/A")))

    st.divider()

    # Quick Portal Cards
    st.subheader("Explore ShopSphere")
    c1, c2, c3 = st.columns(3)

    with c1:
        with st.container(border=True):
            st.subheader("🏠 Storefront Home")
            st.write("Browse featured deals, trending categories, and recently viewed items.")
            if st.button("Open Home", use_container_width=True):
                st.switch_page("pages/1_Home.py")

    with c2:
        with st.container(border=True):
            st.subheader("🛍️ Product Catalogue")
            st.write("Search products and filter by category, price range, and rating.")
            if st.button("Browse Products", use_container_width=True):
                st.switch_page("pages/2_Products.py")

    with c3:
        with st.container(border=True):
            st.subheader("🛒 Cart & Checkout")
            st.write("Review selected items, adjust quantities, and place your order.")
            if st.button("View Cart", use_container_width=True):
                st.switch_page("pages/3_Cart.py")

    c4, c5 = st.columns(2)

    with c4:
        with st.container(border=True):
            st.subheader("✨ Smart Recommendations")
            st.write("Discover personalized product picks based on your browsing and cart.")
            if st.button("See Recommendations", use_container_width=True):
                st.switch_page("pages/4_Recommendations.py")

    with c5:
        with st.container(border=True):
            st.subheader("📊 Admin Sales Dashboard")
            st.write("Analyze revenue trends, top-selling products, and category performance.")
            if st.button("Open Admin Dashboard", use_container_width=True):
                st.switch_page("pages/5_Admin_Dashboard.py")

    st.divider()

    # Quick Preview of Featured Products from Member 2's Backend
    st.subheader("🔥 Top Featured Picks")
    featured = get_featured_products(limit=4)
    if not featured:
        st.info("No featured products available yet.")
    else:
        cols = st.columns(4)
        for idx, product in enumerate(featured):
            with cols[idx % 4]:
                with st.container(border=True):
                    if product.get("image_url"):
                        st.image(product["image_url"], use_container_width=True)
                    st.markdown(f"**{product.get('name', 'Unnamed Product')}**")
                    st.caption(f"Category: {product.get('category', 'General')}")
                    st.write(f"**${product.get('price', 0.0):,.2f}** | ⭐ {product.get('rating', 0.0)}")
                    if st.button("View in Catalogue", key=f"app_feat_{product.get('product_id', idx)}", use_container_width=True):
                        st.session_state.selected_product_id = product.get("product_id")
                        st.switch_page("pages/2_Products.py")


if __name__ == "__main__":
    main()