import streamlit as st

from backend.products import (
    get_categories,
    search_and_filter_products,
    get_product_by_id,
)
from backend.cart import add_to_cart, get_cart_summary
from analytics.recommendations import get_recommendations_for_product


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


def render_sidebar_and_filters() -> dict:
    """Render sidebar navigation, cart summary, and product filter controls."""
    with st.sidebar:
        st.title("🛒 ShopSphere")
        st.caption("Product Catalogue")
        st.divider()

        cart_summary = get_cart_summary(st.session_state.cart)
        c1, c2 = st.columns(2)
        c1.metric("Cart Items", cart_summary.get("total_items", 0))
        c2.metric("Cart Total", f"${cart_summary.get('total', 0.0):,.2f}")

        if st.button("Go to Cart", use_container_width=True):
            st.switch_page("pages/3_Cart.py")

        st.divider()
        st.subheader("Filter Products")

        categories = ["All"] + list(get_categories())
        cat_index = (
            categories.index(st.session_state.selected_category)
            if st.session_state.selected_category in categories
            else 0
        )
        selected_cat = st.selectbox("Category", options=categories, index=cat_index)
        st.session_state.selected_category = selected_cat

        min_price = st.number_input(
            "Min Price ($)",
            min_value=0.0,
            value=0.0,
            step=10.0,
        )
        max_price_raw = st.number_input(
            "Max Price ($, 0 = No Limit)",
            min_value=0.0,
            value=0.0,
            step=10.0,
        )
        max_price = max_price_raw if max_price_raw > 0 else None

        min_rating = st.select_slider(
            "Minimum Rating",
            options=[0.0, 2.0, 3.0, 3.5, 4.0, 4.5],
            value=0.0,
        )

        sort_by = st.selectbox(
            "Sort By",
            options=[
                "Default",
                "Price: Low to High",
                "Price: High to Low",
                "Rating: High to Low",
                "Name: A to Z",
            ],
            index=0,
        )

        if st.button("Reset Filters", use_container_width=True):
            st.session_state.selected_category = "All"
            st.session_state.search_query = ""
            st.session_state.selected_product_id = None
            st.rerun()

        st.divider()
        st.page_link("app.py", label="Main Portal", icon="🧭")
        st.page_link("pages/1_Home.py", label="Home Storefront", icon="🏠")
        st.page_link("pages/2_Products.py", label="Product Catalogue", icon="🛍️")
        st.page_link("pages/3_Cart.py", label="Shopping Cart", icon="🛒")
        st.page_link("pages/4_Recommendations.py", label="Recommendations", icon="✨")
        st.page_link("pages/5_Admin_Dashboard.py", label="Admin Dashboard", icon="📊")

    return {
        "category": selected_cat,
        "min_price": min_price,
        "max_price": max_price,
        "min_rating": min_rating,
        "sort_by": sort_by,
    }


def render_product_card(product: dict, key_prefix: str) -> None:
    """Render an individual catalogue product card."""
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
        st.caption(f"In stock: {stock}" if stock > 0 else "Out of stock")

        col1, col2 = st.columns(2)
        with col1:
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
        with col2:
            if st.button(
                "Details",
                key=f"{key_prefix}_det_{product_id}",
                use_container_width=True,
            ):
                record_recently_viewed(product_id)
                st.session_state.selected_product_id = product_id
                st.rerun()


def render_selected_product_detail(product_id) -> None:
    """Render detailed view for the currently selected product and similar items."""
    product = get_product_by_id(product_id)
    if not product:
        st.warning("Selected product could not be found.")
        st.session_state.selected_product_id = None
        return

    record_recently_viewed(product_id)

    if st.button("← Back to Catalogue"):
        st.session_state.selected_product_id = None
        st.rerun()

    with st.container(border=True):
        img_col, info_col = st.columns([1.2, 2])
        with img_col:
            if product.get("image_url"):
                st.image(product["image_url"], use_container_width=True)
            else:
                st.info("No product image available.")

        with info_col:
            st.subheader(product.get("name", "Unnamed Product"))
            st.caption(
                f"Category: {product.get('category', 'General')} | "
                f"Brand: {product.get('brand', 'ShopSphere')}"
            )
            st.metric("Price", f"${product.get('price', 0.0):,.2f}")
            st.write(f"⭐ Rating: **{product.get('rating', 0.0)} / 5.0**")

            stock = product.get("stock", 0)
            if stock > 0:
                st.success(f"In Stock ({stock} available)")
            else:
                st.error("Currently Out of Stock")

            st.write(product.get("description", "No description available."))

            q_col, btn_col = st.columns([1, 2])
            with q_col:
                qty = st.number_input(
                    "Quantity",
                    min_value=1,
                    max_value=max(1, stock),
                    value=1,
                    step=1,
                    disabled=(stock <= 0),
                )
            with btn_col:
                st.write("")
                st.write("")
                if st.button(
                    "Add Selected Quantity to Cart",
                    type="primary",
                    disabled=(stock <= 0),
                    use_container_width=True,
                ):
                    st.session_state.cart = add_to_cart(
                        st.session_state.cart, product_id, quantity=int(qty)
                    )
                    st.toast(f"Added {int(qty)} x '{product.get('name')}' to cart!")
                    st.rerun()

    # Similar Products via Member 3's Analytics Module
    st.subheader("✨ Similar Products You May Like")
    similar = get_recommendations_for_product(product_id, top_n=4)
    if not similar:
        st.info("No similar product recommendations available for this item yet.")
    else:
        cols = st.columns(4)
        for idx, sim_item in enumerate(similar[:4]):
            with cols[idx]:
                render_product_card(sim_item, key_prefix="prod_sim")

    st.divider()


def main() -> None:
    st.set_page_config(
        page_title="Products | ShopSphere",
        page_icon="🛍️",
        layout="wide",
    )

    ensure_session_state()
    filters = render_sidebar_and_filters()

    st.title("🛍️ Product Catalogue")

    # Top Search Input
    s_col, b_col, c_col = st.columns([3.5, 1, 1])
    with s_col:
        query_input = st.text_input(
            "Search products",
            value=st.session_state.search_query,
            placeholder="Search by product name, brand, or keyword...",
            label_visibility="collapsed",
        )
    with b_col:
        if st.button("Search", type="primary", use_container_width=True):
            st.session_state.search_query = query_input
            st.rerun()
    with c_col:
        if st.button("Clear Search", use_container_width=True):
            st.session_state.search_query = ""
            st.rerun()

    # Sync search query if user presses Enter inside text_input
    if query_input != st.session_state.search_query:
        st.session_state.search_query = query_input

    st.divider()

    # Show Product Detail View if a product is selected
    if st.session_state.selected_product_id is not None:
        render_selected_product_detail(st.session_state.selected_product_id)

    # Fetch Filtered Products from Member 2's Backend
    products = search_and_filter_products(
        query=st.session_state.search_query,
        category=filters["category"],
        min_price=filters["min_price"],
        max_price=filters["max_price"],
        min_rating=filters["min_rating"],
        sort_by=filters["sort_by"],
    )

    st.subheader("All Matching Products")
    st.caption(
        f"Showing {len(products)} product(s) | Category: **{filters['category']}** | "
        f"Sort: **{filters['sort_by']}**"
    )

    if not products:
        st.info("No products match your search or filter criteria. Try adjusting the filters.")
    else:
        cols_per_row = 4
        for start in range(0, len(products), cols_per_row):
            row_items = products[start : start + cols_per_row]
            cols = st.columns(cols_per_row)
            for idx, product in enumerate(row_items):
                with cols[idx]:
                    render_product_card(product, key_prefix="cat_grid")

    st.divider()

    # Recently Viewed Products Strip
    st.subheader("🕒 Recently Viewed")
    if not st.session_state.recently_viewed:
        st.caption("Click 'Details' on any product to add it to your recently viewed list.")
    else:
        recent_items = []
        for pid in st.session_state.recently_viewed[:4]:
            item = get_product_by_id(pid)
            if item:
                recent_items.append(item)

        if recent_items:
            r_cols = st.columns(4)
            for idx, item in enumerate(recent_items):
                with r_cols[idx]:
                    render_product_card(item, key_prefix="cat_recent")


if __name__ == "__main__":
    main()