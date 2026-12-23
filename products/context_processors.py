def cart_count(request):
    if request.user.is_authenticated:
        try:
            cart = request.user.cart
            return {'cart_count': cart.total_items}
        except:
            pass
    return {'cart_count': 0}