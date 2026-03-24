def cart_count(request):
    """Tính toán tổng số lượng các mặt hàng hiện có trong giỏ hàng"""
    cart = request.session.get("cart", [])

    cart_count = sum(item["quantity"] for item in cart)

    return {
        "cart_count": cart_count
    }