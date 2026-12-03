import streamlit as st

from backend.cart import (
    add_to_cart,
    clear_cart,
    get_cart_items,
    get_cart_summary,
    remove_from_cart,
    update_cart_quantity,
)
from backend.orders import place_order
from analytics.recommendations import get_recommendations_for_user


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


def render_sidebar() -> None:
    """Render shared sidebar navigation and cart status."""
    with st.sidebar:
        st.title("🛒 ShopSphere")
        st.caption("Shopping Cart & Checkout")
        st.divider()

        cart_summary = get_cart_summary(st.session_state.cart)
        c1, c2 = st.columns(2)
        c1.metric("Items", cart_summary.get("total_items", 0))
        c2.metric("Total", f"${cart_summary.get('total', 0.0):,.2f}")

        st.divider()
        st.page_link("app.py", label="Main Portal", icon="🧭")
        st.page_link("pages/1_Home.py", label="Home Storefront", icon="🏠")
        st.page_link("pages/2_Products.py", label="Product Catalogue", icon="🛍️")
        st.page_link("pages/3_Cart.py", label="Shopping Cart", icon="🛒")
        st.page_link("pages/4_Recommendations.py", label="Recommendations", icon="✨")
        st.page_link("pages/5_Admin_Dashboard.py", label="Admin Dashboard", icon="📊")


def render_last_order_confirmation() -> None:
    """Display confirmation banner for the most recently placed order."""
    order = st.session_state.last_order
    if not order:
        return

    with st.container(border=True):
        st.success("Order Placed Successfully!")
        o1, o2, o3, o4 = st.columns(4)
        o1.metric("Order ID", str(order.get("order_id", "N/A")))
        o2.metric("Status", str(order.get("status", "Confirmed")))
        o3.metric("Amount Paid", f"${order.get('total', 0.0):,.2f}")
        o4.metric("Date", str(order.get("timestamp", "Just now")))
        if order.get("message"):
            st.write(order["message"])


def main() -> None:
    st.set_page_config(
        page_title="Cart & Checkout | ShopSphere",
        page_icon="🛒",
        layout="wide",
    )

    ensure_session_state()
    render_sidebar()

    st.title("🛒 Shopping Cart & Checkout")

    # Show recent order confirmation if present
    if st.session_state.last_order:
        render_last_order_confirmation()
        if st.button("Dismiss Confirmation"):
            st.session_state.last_order = None
            st.rerun()
        st.divider()

    cart_items = get_cart_items(st.session_state.cart)
    cart_summary = get_cart_summary(st.session_state.cart)

    if not cart_items:
        st.info("Your shopping cart is currently empty.")
        c1, c2, _ = st.columns([1, 1, 2])
        with c1:
            if st.button("Browse Products", type="primary", use_container_width=True):
                st.switch_page("pages/2_Products.py")
        with c2:
            if st.button("View Recommendations", use_container_width=True):
                st.switch_page("pages/4_Recommendations.py")
    else:
        left_col, right_col = st.columns([2, 1.1])

        # Left Column: Cart Line Items
        with left_col:
            header_l, header_r = st.columns([3, 1])
            with header_l:
                st.subheader(f"Cart Items ({cart_summary.get('total_items', 0)})")
            with header_r:
                if st.button("Clear Cart", use_container_width=True):
                    st.session_state.cart = clear_cart(st.session_state.cart)
                    st.toast("Cart cleared.")
                    st.rerun()

            for item in cart_items:
                product_id = item.get("product_id")
                current_qty = int(item.get("quantity", 1))
                max_stock = int(item.get("stock", 99)) if item.get("stock") else 99

                with st.container(border=True):
                    img_c, info_c, qty_c, act_c = st.columns([1, 2.2, 1.3, 1])

                    with img_c:
                        if item.get("image_url"):
                            st.image(item["image_url"], use_container_width=True)

                    with info_c:
                        st.markdown(f"**{item.get('name', 'Unnamed Product')}**")
                        st.caption(f"Category: {item.get('category', 'General')}")
                        st.write(f"Unit Price: **${item.get('price', 0.0):,.2f}**")
                        st.write(f"Line Total: **${item.get('line_total', 0.0):,.2f}**")

                    with qty_c:
                        new_qty = st.number_input(
                            "Qty",
                            min_value=1,
                            max_value=max(1, max_stock),
                            value=min(current_qty, max(1, max_stock)),
                            step=1,
                            key=f"cart_qty_{product_id}",
                        )
                        if st.button(
                            "Update",
                            key=f"cart_upd_{product_id}",
                            use_container_width=True,
                        ):
                            st.session_state.cart = update_cart_quantity(
                                st.session_state.cart, product_id, int(new_qty)
                            )
                            st.toast(f"Updated quantity for '{item.get('name')}'.")
                            st.rerun()

                    with act_c:
                        st.write("")
                        st.write("")
                        if st.button(
                            "Remove",
                            key=f"cart_rem_{product_id}",
                            use_container_width=True,
                        ):
                            st.session_state.cart = remove_from_cart(
                                st.session_state.cart, product_id
                            )
                            st.toast(f"Removed '{item.get('name')}' from cart.")
                            st.rerun()

            if st.button("← Continue Shopping"):
                st.switch_page("pages/2_Products.py")

        # Right Column: Order Summary & Checkout Form
        with right_col:
            with st.container(border=True):
                st.subheader("Order Summary")
                st.write(f"Subtotal: **${cart_summary.get('subtotal', 0.0):,.2f}**")
                st.write(f"Tax: **${cart_summary.get('tax', 0.0):,.2f}**")
                st.write(f"Shipping: **${cart_summary.get('shipping', 0.0):,.2f}**")
                st.divider()
                st.metric("Grand Total", f"${cart_summary.get('total', 0.0):,.2f}")

            st.subheader("Checkout Details")
            with st.form("checkout_form"):
                default_name = (
                    ""
                    if st.session_state.customer_name == "Guest Shopper"
                    else st.session_state.customer_name
                )
                full_name = st.text_input("Full Name *", value=default_name)
                email = st.text_input("Email Address *")
                phone = st.text_input("Phone Number")
                address = st.text_area("Shipping Address *")
                city_col, zip_col = st.columns(2)
                with city_col:
                    city = st.text_input("City *")
                with zip_col:
                    postal_code = st.text_input("Postal Code *")

                payment_method = st.selectbox(
                    "Payment Method",
                    options=[
                        "Credit / Debit Card",
                        "UPI / Digital Wallet",
                        "Net Banking",
                        "Cash on Delivery",
                    ],
                )

                submitted = st.form_submit_button(
                    "Place Order",
                    type="primary",
                    use_container_width=True,
                )

                if submitted:
                    if (
                        not full_name.strip()
                        or not email.strip()
                        or not address.strip()
                        or not city.strip()
                        or not postal_code.strip()
                    ):
                        st.error("Please fill in all required (*) shipping fields.")
                    else:
                        customer_info = {
                            "name": full_name.strip(),
                            "email": email.strip(),
                            "phone": phone.strip(),
                            "address": address.strip(),
                            "city": city.strip(),
                            "postal_code": postal_code.strip(),
                            "payment_method": payment_method,
                        }
                        order_confirmation = place_order(
                            customer_info=customer_info,
                            cart_items=cart_items,
                            summary=cart_summary,
                        )
                        st.session_state.customer_name = full_name.strip()
                        st.session_state.last_order = order_confirmation
                        st.session_state.cart = clear_cart(st.session_state.cart)
                        st.rerun()

    st.divider()

    # Cart-Based Recommendations (Member 3's Analytics Module)
    st.subheader("✨ Recommended Add-Ons For You")
    cart_product_ids = list(st.session_state.cart.keys())
    recommended = get_recommendations_for_user(
        recently_viewed_ids=st.session_state.recently_viewed,
        cart_product_ids=cart_product_ids,
        top_n=4,
    )

    if not recommended:
        st.caption("Browse more products to receive tailored add-on recommendations.")
    else:
        r_cols = st.columns(4)
        for idx, rec in enumerate(recommended[:4]):
            rec_id = rec.get("product_id")
            with r_cols[idx]:
                with st.container(border=True):
                    if rec.get("image_url"):
                        st.image(rec["image_url"], use_container_width=True)
                    st.markdown(f"**{rec.get('name', 'Unnamed Product')}**")
                    st.caption(rec.get("category", "General"))
                    st.write(f"**${rec.get('price', 0.0):,.2f}** | ⭐ {rec.get('rating', 0.0)}")
                    if st.button(
                        "Add to Cart",
                        key=f"cart_rec_add_{rec_id}",
                        type="primary",
                        use_container_width=True,
                    ):
                        st.session_state.cart = add_to_cart(
                            st.session_state.cart, rec_id, quantity=1
                        )
                        st.toast(f"Added '{rec.get('name')}' to cart!")
                        st.rerun()


if __name__ == "__main__":
    main()