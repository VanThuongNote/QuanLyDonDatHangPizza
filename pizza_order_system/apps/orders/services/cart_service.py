from apps.products.models import Pizza, Topping, Drink, SideDish, PizzaSize

class CartService:
    @staticmethod
    def get_cart_details(cart_session_data):
        """
        Calculates cart details including product objects, 
        resolved topping names, and correct pricing based on size.
        """
        cart_items = []
        total_price = 0
        
        # In a real app, we'd fetch all needed products in a single query
        # But for this implementation, we'll keep it simple but correct.
        
        for index, item in enumerate(cart_session_data):
            product_type = item.get("product_type", "pizza")
            quantity = item.get("quantity", 1)
            item_details = {
                "index": index,
                "product_type": product_type,
                "quantity": quantity,
                "size": item.get("size"),
            }
            
            try:
                if product_type == "pizza":
                    pizza = Pizza.objects.get(id=item["pizza_id"])
                    item_details["product"] = pizza
                    
                    # Calculate price based on size
                    size_code = item.get("size", "M")
                    pizza_size = PizzaSize.objects.filter(pizza=pizza, size__size=size_code).first()
                    
                    if pizza_size:
                        base_price = pizza_size.price
                    else:
                        base_price = pizza.base_price
                        
                    # Add topping prices
                    topping_price = 0
                    toppings = []
                    item_toppings = item.get("toppings", [])
                    
                    for t_code in item_toppings:
                        topping = Topping.objects.filter(code=t_code).first()
                        if topping:
                            toppings.append(topping.name)
                            topping_price += topping.price
                    
                    item_details["toppings"] = toppings
                    item_details["price"] = (base_price + topping_price) * quantity
                    
                elif product_type == "drink":
                    drink = Drink.objects.get(id=item["drink_id"])
                    item_details["product"] = drink
                    item_details["price"] = drink.price * quantity
                    
                elif product_type == "side_dish":
                    side_dish = SideDish.objects.get(id=item["side_dish_id"])
                    item_details["product"] = side_dish
                    item_details["price"] = side_dish.price * quantity
                
                cart_items.append(item_details)
                total_price += item_details["price"]
                
            except (Pizza.DoesNotExist, Drink.DoesNotExist, SideDish.DoesNotExist):
                continue
                
        return {
            "items": cart_items,
            "total": total_price
        }

    @staticmethod
    def add_to_cart(cart_session_data, product_data):
        """
        Thêm một mặt hàng vào dữ liệu phiên giỏ hàng. 
        Tự động gộp các mặt hàng nếu chúng giống hệt nhau (cùng sản phẩm, kích thước và topping).
        """
        product_type = product_data.get("product_type", "pizza")
        found = False
        
        if product_type == "pizza":
            pizza_id = int(product_data.get("pizza_id"))
            size = product_data.get("size")
            toppings = sorted(product_data.get("toppings", []))
            
            for item in cart_session_data:
                if (item.get("product_type") == "pizza" and 
                    item.get("pizza_id") == pizza_id and 
                    item.get("size") == size and 
                    sorted(item.get("toppings", [])) == toppings):
                    item["quantity"] += 1
                    found = True
                    break
            
            if not found:
                cart_session_data.append({
                    "product_type": "pizza",
                    "pizza_id": pizza_id,
                    "size": size,
                    "toppings": toppings,
                    "quantity": 1
                })
                
        elif product_type == "drink":
            drink_id = int(product_data.get("drink_id"))
            quantity = int(product_data.get("quantity", 1))
            
            for item in cart_session_data:
                if item.get("product_type") == "drink" and item.get("drink_id") == drink_id:
                    item["quantity"] += quantity
                    found = True
                    break
            
            if not found:
                cart_session_data.append({
                    "product_type": "drink",
                    "drink_id": drink_id,
                    "quantity": quantity
                })
                
        elif product_type == "side_dish":
            side_dish_id = int(product_data.get("side_dish_id"))
            quantity = int(product_data.get("quantity", 1))
            
            for item in cart_session_data:
                if item.get("product_type") == "side_dish" and item.get("side_dish_id") == side_dish_id:
                    item["quantity"] += quantity
                    found = True
                    break
            
            if not found:
                cart_session_data.append({
                    "product_type": "side_dish",
                    "side_dish_id": side_dish_id,
                    "quantity": quantity
                })
        
        return cart_session_data

    @staticmethod
    def update_cart_item(cart_session_data, index, product_data):
        """
        Cập nhật một mặt hàng tại index cụ thể trong giỏ hàng.
        """
        if 0 <= index < len(cart_session_data):
            # Cập nhật các trường có trong product_data
            item = cart_session_data[index]
            for key, value in product_data.items():
                item[key] = value
        return cart_session_data

    @staticmethod
    def remove_from_cart(cart_session_data, index):
        """
        Xóa một mặt hàng khỏi giỏ hàng.
        """
        if 0 <= index < len(cart_session_data):
            cart_session_data.pop(index)
        return cart_session_data
