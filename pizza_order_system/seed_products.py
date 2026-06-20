import os
import django
from decimal import Decimal
from django.core.files import File

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pizza_order_system.settings")
django.setup()

from apps.products.models import Category, Pizza, Drink, SideDish, Topping, Size, PizzaSize

def format_name(filename):
    name = filename.replace('.png', '').replace('.jpg', '').replace('pi_', '').replace('_', ' ')
    if name.lower().startswith('pizza'):
        pass
    return name.title()

def seed_db():
    base_dir = "statics/pictures"

    # Create Categories
    cat_pizza, _ = Category.objects.get_or_create(name="Pizza", defaults={"slug": "pizza"})
    cat_drink, _ = Category.objects.get_or_create(name="Đồ uống", defaults={"slug": "do-uong"})
    cat_side, _ = Category.objects.get_or_create(name="Món phụ", defaults={"slug": "mon-phu"})
    cat_topping, _ = Category.objects.get_or_create(name="Topping", defaults={"slug": "topping"})
    
    # Create Sizes if not exist
    size_s, _ = Size.objects.get_or_create(size='S', defaults={'display_name': 'Small 7"'})
    size_m, _ = Size.objects.get_or_create(size='M', defaults={'display_name': 'Medium 9"'})
    size_l, _ = Size.objects.get_or_create(size='L', defaults={'display_name': 'Large 12"'})

    # 1. PIZZAS
    pizza_dir = os.path.join(base_dir, "pizza")
    if os.path.exists(pizza_dir):
        for file in os.listdir(pizza_dir):
            if file.endswith(('.png', '.jpg')):
                name = format_name(file)
                path = os.path.join(pizza_dir, file)
                pizza_name = name if name.lower().startswith('pizza') else "Pizza " + name
                try:
                    pizza = Pizza.objects.get(name=pizza_name)
                    created = False
                except Pizza.DoesNotExist:
                    latest = Pizza.objects.all().order_by('-code').first()
                    if latest and latest.code and latest.code.startswith('PZ'):
                        next_num = int(latest.code[2:]) + 1
                    else:
                        next_num = 1
                    code = f'PZ{next_num:03d}'
                    
                    pizza = Pizza.objects.create(
                        name=pizza_name,
                        code=code,
                        category=cat_pizza,
                        description=pizza_name + " thơm ngon, hấp dẫn.",
                        base_price=Decimal('79000.000'),
                        stock_quantity=100,
                        is_available=True
                    )
                    created = True
                if created or not pizza.image:
                    with open(path, 'rb') as f:
                        pizza.image.save(file, File(f), save=True)
                
                # Add PizzaSizes if not exist
                PizzaSize.objects.get_or_create(pizza=pizza, size=size_s, defaults={'price': Decimal('79000.000')})
                PizzaSize.objects.get_or_create(pizza=pizza, size=size_m, defaults={'price': Decimal('139000.000')})
                PizzaSize.objects.get_or_create(pizza=pizza, size=size_l, defaults={'price': Decimal('199000.000')})
                print(f"Added Pizza: {pizza_name}")

    # 2. DRINKS (water)
    drink_dir = os.path.join(base_dir, "water")
    if os.path.exists(drink_dir):
        for file in os.listdir(drink_dir):
            if file.endswith(('.png', '.jpg')):
                name = format_name(file)
                path = os.path.join(drink_dir, file)
                try:
                    drink = Drink.objects.get(name=name)
                    created = False
                except Drink.DoesNotExist:
                    latest = Drink.objects.all().order_by('-code').first()
                    if latest and latest.code and latest.code.startswith('DR'):
                        next_num = int(latest.code[2:]) + 1
                    else:
                        next_num = 1
                    code = f'DR{next_num:03d}'
                    
                    drink = Drink.objects.create(
                        name=name,
                        code=code,
                        category=cat_drink,
                        description="Nước giải khát " + name,
                        price=Decimal('25000.000'),
                        stock_quantity=200,
                        is_available=True
                    )
                    created = True
                if created or not drink.image:
                    with open(path, 'rb') as f:
                        drink.image.save(file, File(f), save=True)
                print(f"Added Drink: {name}")

    # 3. SIDE DISHES (other)
    other_dir = os.path.join(base_dir, "other")
    if os.path.exists(other_dir):
        for file in os.listdir(other_dir):
            if file.endswith(('.png', '.jpg')):
                name = format_name(file)
                path = os.path.join(other_dir, file)
                try:
                    side = SideDish.objects.get(name=name)
                    created = False
                except SideDish.DoesNotExist:
                    latest = SideDish.objects.all().order_by('-code').first()
                    if latest and latest.code and latest.code.startswith('SD'):
                        next_num = int(latest.code[2:]) + 1
                    else:
                        next_num = 1
                    code = f'SD{next_num:03d}'
                    
                    side = SideDish.objects.create(
                        name=name,
                        code=code,
                        category=cat_side,
                        description="Món phụ " + name + " nóng hổi",
                        price=Decimal('49000.000'),
                        stock_quantity=50,
                        is_available=True
                    )
                    created = True
                if created or not side.image:
                    with open(path, 'rb') as f:
                        side.image.save(file, File(f), save=True)
                print(f"Added Side Dish: {name}")

    # 4. TOPPINGS (toppping)
    topping_dir = os.path.join(base_dir, "toppping")
    if os.path.exists(topping_dir):
        for file in os.listdir(topping_dir):
            if file.endswith(('.png', '.jpg')):
                name = format_name(file)
                path = os.path.join(topping_dir, file)
                try:
                    topping = Topping.objects.get(name=name)
                    created = False
                except Topping.DoesNotExist:
                    latest = Topping.objects.all().order_by('-code').first()
                    if latest and latest.code and latest.code.startswith('TP'):
                        next_num = int(latest.code[2:]) + 1
                    else:
                        next_num = 1
                    code = f'TP{next_num:03d}'
                    
                    topping = Topping.objects.create(
                        name=name,
                        code=code,
                        category=cat_topping,
                        description="Topping " + name + " thêm",
                        price=Decimal('15000.000'),
                        stock_quantity=300,
                        is_available=True
                    )
                    created = True
                if created or not topping.image:
                    with open(path, 'rb') as f:
                        topping.image.save(file, File(f), save=True)
                print(f"Added Topping: {name}")
                        
    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_db()
