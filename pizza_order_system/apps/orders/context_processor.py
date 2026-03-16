def cart_count(request):

    cart = request.session.get("cart", [])

    cart_count = sum(item["quantity"] for item in cart)

    return {
        "cart_count": cart_count
    }