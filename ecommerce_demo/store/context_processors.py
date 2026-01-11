def cart_context(request):
    cart = request.session.get("cart", {}) or {}
    try:
        cart_count = sum(int(v or 0) for v in cart.values())
    except Exception:
        cart_count = 0

    return {
        "cart_count": cart_count,
        "last_order_id": request.session.get("last_order_id"),
    }
