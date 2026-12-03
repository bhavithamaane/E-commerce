import streamlit as st

from backend.products import (
    get_categories,
    get_featured_products,
    get_product_by_id,
)
from backend.cart import add_to_cart, get_cart_summary
from analytics.recommendations import get_popular_products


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


def record_recently_viewed(product_id) -> None:
    """Update recently viewed product IDs in session state (most recent first)."""
    if product_id is None:
        return
    viewed = [pid for pid in st.session_state.recently_viewed if pid != product_id]
    viewed.insert(0, product_id)
    st.session_state.recently_viewed = viewed[:10]


def render_sidebar() -> None:
    """Render shared sidebar with cart summary and navigation."""
    with st.sidebar:
        st.title("🛒 ShopSphere")
        st.caption("Storefront Home")
        st.divider()

        cart_summary = get_cart_summary(st.session_state.cart)
        col1, col2 = st.columns(2)
        col1.metric("Cart Items", cart_summary.get("total_items", 0))
        col2.metric("Cart Total", f"${cart_summary.get('total', 0.0):,.2f}")

        if st.button("Proceed to Cart", use_container_width=True):
            st.switch_page("pages/3_Cart.py")

        st.divider()
        st.page_link("app.py", label="Main Portal", icon="🧭")
        st.page_link("pages/1_Home.py", label="Home Storefront", icon="🏠")
        st.page_link("pages/2_Products.py", label="Product Catalogue", icon="🛍️")
        st.page_link("pages/3_Cart.py", label="Shopping Cart", icon="🛒")
        st.page_link("pages/4_Recommendations.py", label="Recommendations", icon="✨")
        st.page_link("pages/5_Admin_Dashboard.py", label="Admin Dashboard", icon="📊")


def render_product_card(product: dict, key_prefix: str) -> None:
    """Render a reusable product card inside a bordered container."""
    product_id = product.get("product_id")
    with st.container(border=True):
        if product.get("image_url"):
            st.image(product["image_url"], use_container_width=True)

        st.markdown(f"**{product.get('name', 'Unnamed Product')}**")
        st.caption(
            f"{product.get('category', 'General')} | Brand: {product.get('brand', 'ShopSphere')}"
        )

        price = product.get("price", 0.0)
        rating = product.get("rating", 0.0)
        stock = product.get("stock", 0)

        st.write(f"**${price:,.2f}**  |  ⭐ {rating}")
        if stock > 0:
            st.caption(f"In stock ({stock} available)")
        else:
            st.caption("Out of stock")

        b1, b2 = st.columns(2)
        with b1:
            if st.button(
                "Add to Cart",
                key=f"{key_prefix}_add_{product_id}",
                disabled=(stock <= 0),
                type="primary",
                use_container_width=True,
            ):
                st.session_state.cart = add_to_cart(
                    st.session_state.cart, product_id, quantity=1
                )
                st.toast(f"Added '{product.get('name', 'Item')}' to cart!")
                st.rerun()
        with b2:
            if st.button(
                "View",
                key=f"{key_prefix}_view_{product_id}",
                use_container_width=True,
            ):
                record_recently_viewed(product_id)
                st.session_state.selected_product_id = product_id
                st.switch_page("pages/2_Products.py")


def main() -> None:
    st.set_page_config(
        page_title="Home | ShopSphere",
        page_icon="🏠",
        layout="wide",
    )

    ensure_session_state()
    render_sidebar()

    # Top Storefront Bar (Search + Cart Button)
    top_l, top_m, top_r = st.columns([3.5, 1, 1])
    with top_l:
        home_query = st.text_input(
            "Search ShopSphere",
            value=st.session_state.search_query,
            placeholder="Search products, brands, and categories...",
            label_visibility="collapsed",
        )
    with top_m:
        if st.button("Search Store", type="primary", use_container_width=True):
            st.session_state.search_query = home_query
            st.session_state.selected_category = "All"
            st.switch_page("pages/2_Products.py")
    with top_r:
        cart_summary = get_cart_summary(st.session_state.cart)
        if st.button(
            f"🛒 Cart ({cart_summary.get('total_items', 0)})",
            use_container_width=True,
        ):
            st.switch_page("pages/3_Cart.py")

    # Hero Banner
    with st.container(border=True):
        hero_left, hero_right = st.columns([2.5, 1])
        with hero_left:
            st.title("Welcome to ShopSphere")
            st.subheader("Mega Deals Across Electronics, Fashion & Home Essentials")
            st.write(
                "Discover top-rated products, enjoy instant cart checkout, and explore "
                "personalized recommendations tailored to your shopping activity."
            )
            cta1, cta2, _ = st.columns([1, 1, 2])
            with cta1:
                if st.button("Shop All Products", type="primary", use_container_width=True):
                    st.session_state.selected_category = "All"
                    st.session_state.search_query = ""
                    st.switch_page("pages/2_Products.py")
            with cta2:
                if st.button("For You ✨", use_container_width=True):
                    st.switch_page("pages/4_Recommendations.py")
        with hero_right:
            st.metric("Shopper", st.session_state.customer_name)
            st.metric("Recently Viewed", len(st.session_state.recently_viewed))

    st.divider()

    # Shop by Category Section
    st.subheader("🗂️ Shop by Category")
    categories = list(get_categories())
    if not categories:
        st.info("No categories available yet.")
    else:
        cols_per_row = 4
        for start in range(0, len(categories), cols_per_row):
            row_cats = categories[start : start + cols_per_row]
            cols = st.columns(cols_per_row)
            for idx, category in enumerate(row_cats):
                with cols[idx]:
                    with st.container(border=True):
                        st.markdown(f"**{category}**")
                        st.caption("Explore bestsellers")
                        if st.button(
                            "Browse",
                            key=f"home_cat_{category}",
                            use_container_width=True,
                        ):
                            st.session_state.selected_category = category
                            st.session_state.search_query = ""
                            st.switch_page("pages/2_Products.py")

    st.divider()

    # Featured Products Section (Member 2's Backend)
    st.subheader("⭐ Featured Products")
    featured_products = get_featured_products(limit=8)
    if not featured_products:
        st.info("No featured products found.")
    else:
        cols_per_row = 4
        for start in range(0, len(featured_products), cols_per_row):
            row_items = featured_products[start : start + cols_per_row]
            cols = st.columns(cols_per_row)
            for idx, product in enumerate(row_items):
                with cols[idx]:
                    render_product_card(product, key_prefix="home_feat")

    st.divider()

    # Popular / Trending Products (Member 3's Analytics)
    st.subheader("🔥 Trending Now")
    popular_products = get_popular_products(top_n=4)
    if not popular_products:
        st.info("Trending product data will appear here once analytics are populated.")
    else:
        cols = st.columns(4)
        for idx, product in enumerate(popular_products[:4]):
            with cols[idx]:
                render_product_card(product, key_prefix="home_pop")

    st.divider()

    # Recently Viewed Products (Session State + Backend Lookup)
    st.subheader("🕒 Recently Viewed Products")
    recent_ids = st.session_state.recently_viewed
    if not recent_ids:
        st.info("You haven't viewed any products yet. Click 'View' on any product to track it here!")
    else:
        recent_products = []
        for pid in recent_ids[:4]:
            item = get_product_by_id(pid)
            if item:
                recent_products.append(item)

        if not recent_products:
            st.info("Recently viewed products could not be loaded.")
        else:
            cols = st.columns(4)
            for idx, product in enumerate(recent_products):
                with cols[idx]:
                    render_product_card(product, key_prefix="home_recent")


if __name__ == "__main__":
    main()