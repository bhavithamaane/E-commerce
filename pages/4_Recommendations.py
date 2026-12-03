import streamlit as st

from backend.products import get_product_by_id, load_products
from backend.cart import add_to_cart, get_cart_summary
from analytics.recommendations import (
    get_popular_products,
    get_recommendations_for_product,
    get_recommendations_for_user,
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
        st.caption("Smart Recommendations")
        st.divider()

        cart_summary = get_cart_summary(st.session_state.cart)
        c1, c2 = st.columns(2)
        c1.metric("Cart Items", cart_summary.get("total_items", 0))
        c2.metric("Cart Total", f"${cart_summary.get('total', 0.0):,.2f}")

        if st.button("Go to Cart", use_container_width=True):
            st.switch_page("pages/3_Cart.py")

        st.divider()
        st.metric("Recently Viewed", len(st.session_state.recently_viewed))
        st.page_link("app.py", label="Main Portal", icon="🧭")
        st.page_link("pages/1_Home.py", label="Home Storefront", icon="🏠")
        st.page_link("pages/2_Products.py", label="Product Catalogue", icon="🛍️")
        st.page_link("pages/3_Cart.py", label="Shopping Cart", icon="🛒")
        st.page_link("pages/4_Recommendations.py", label="Recommendations", icon="✨")
        st.page_link("pages/5_Admin_Dashboard.py", label="Admin Dashboard", icon="📊")


def render_product_card(product: dict, key_prefix: str) -> None:
    """Render a reusable recommendation card."""
    product_id = product.get("product_id")
    with st.container(border=True):
        if product.get("image_url"):
            st.image(product["image_url"], use_container_width=True)

        st.markdown(f"**{product.get('name', 'Unnamed Product')}**")
        st.caption(
            f"{product.get('category', 'General')} | {product.get('brand', 'ShopSphere')}"
        )

        price = product.get("price", 0.0)
        rating = product.get("rating", 0.0)
        stock = product.get("stock", 0)

        st.write(f"**${price:,.2f}**  |  ⭐ {rating}")
        if product.get("reason"):
            st.caption(f"Why recommended: {product['reason']}")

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
                "Details",
                key=f"{key_prefix}_det_{product_id}",
                use_container_width=True,
            ):
                record_recently_viewed(product_id)
                st.session_state.selected_product_id = product_id
                st.switch_page("pages/2_Products.py")


def render_product_grid(products: list, key_prefix: str, cols_per_row: int = 4) -> None:
    """Render a responsive multi-row grid of product cards."""
    for start in range(0, len(products), cols_per_row):
        row_items = products[start : start + cols_per_row]
        cols = st.columns(cols_per_row)
        for idx, item in enumerate(row_items):
            with cols[idx]:
                render_product_card(item, key_prefix=key_prefix)


def main() -> None:
    st.set_page_config(
        page_title="Recommendations | ShopSphere",
        page_icon="✨",
        layout="wide",
    )

    ensure_session_state()
    render_sidebar()

    st.title("✨ Personalized Product Recommendations")
    st.write(
        "Powered by Member 3's recommendation engine using your recently viewed products, "
        "cart items, and overall store popularity."
    )

    st.divider()

    # Section 1: Personalized For You (Recently Viewed + Cart Activity)
    st.subheader("🎯 Recommended For You")
    cart_product_ids = list(st.session_state.cart.keys())
    personal_recs = get_recommendations_for_user(
        recently_viewed_ids=st.session_state.recently_viewed,
        cart_product_ids=cart_product_ids,
        top_n=8,
    )

    if not personal_recs:
        st.info(
            "Browse products or add items to your cart to unlock personalized recommendations."
        )
    else:
        render_product_grid(personal_recs, key_prefix="rec_personal", cols_per_row=4)

    st.divider()

    # Section 2: Similar-Product Explorer (Item-to-Item Recommendations)
    st.subheader("🔍 Find Similar Products")
    raw_products = load_products()
    all_products = (
        raw_products.to_dict("records")
        if hasattr(raw_products, "to_dict")
        else list(raw_products or [])
    )

    if not all_products:
        st.info("No products available in catalogue.")
    else:
        product_options = {
            f"{p.get('name', 'Unnamed')} (${p.get('price', 0.0):,.2f})": p.get("product_id")
            for p in all_products
        }
        labels = list(product_options.keys())

        # Default to most recently viewed product if available
        default_index = 0
        if st.session_state.recently_viewed:
            latest_id = st.session_state.recently_viewed[0]
            for idx, label in enumerate(labels):
                if product_options[label] == latest_id:
                    default_index = idx
                    break

        selected_label = st.selectbox(
            "Choose a product to see similar recommendations:",
            options=labels,
            index=default_index,
        )
        chosen_product_id = product_options[selected_label]

        similar_items = get_recommendations_for_product(chosen_product_id, top_n=4)
        if not similar_items:
            st.info("No similar recommendations found for the selected product.")
        else:
            render_product_grid(similar_items, key_prefix="rec_similar", cols_per_row=4)

    st.divider()

    # Section 3: Popular & Trending Products
    st.subheader("🔥 Popular & Trending Picks")
    popular_items = get_popular_products(top_n=4)
    if not popular_items:
        st.info("Popular product data is currently unavailable.")
    else:
        render_product_grid(popular_items, key_prefix="rec_popular", cols_per_row=4)

    st.divider()

    # Section 4: Recently Viewed History
    st.subheader("🕒 Based on Your Recently Viewed History")
    if not st.session_state.recently_viewed:
        st.caption("You have no recently viewed items yet.")
    else:
        recent_products = []
        for pid in st.session_state.recently_viewed[:4]:
            item = get_product_by_id(pid)
            if item:
                recent_products.append(item)

        if recent_products:
            render_product_grid(recent_products, key_prefix="rec_recent", cols_per_row=4)


if __name__ == "__main__":
    main()