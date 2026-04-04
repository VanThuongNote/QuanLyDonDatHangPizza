from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from .models import Category, Pizza, Drink, Topping, Size, SideDish, PizzaSize

User = get_user_model()

class CategoryModelTests(TestCase):
    """Tests for Category model"""
    
    def test_create_category(self):
        """Test creating a category"""
        category = Category.objects.create(
            name='Pizza',
            slug='pizza',
            description='Pizza items'
        )
        self.assertEqual(category.name, 'Pizza')
        self.assertEqual(category.slug, 'pizza')
    
    def test_category_uniqueness(self):
        """Test category name uniqueness"""
        Category.objects.create(name='Pizza', slug='pizza')
        with self.assertRaises(Exception):
            Category.objects.create(name='Pizza', slug='pizza-2')


class SizeModelTests(TestCase):
    """Tests for Size model"""
    
    def test_create_sizes(self):
        """Test creating pizza sizes"""
        sizes = ['S', 'M', 'L']
        for size in sizes:
            Size.objects.create(size=size, display_name=f'Size {size}')
        
        self.assertEqual(Size.objects.count(), 3)
    
    def test_size_display(self):
        """Test size display name"""
        size = Size.objects.create(size='M', display_name='Medium')
        self.assertEqual(str(size), 'M')


class PizzaModelTests(TestCase):
    """Tests for Pizza model"""
    
    def setUp(self):
        self.category = Category.objects.create(
            name='Pizza',
            slug='pizza'
        )
    
    def test_create_pizza(self):
        """Test creating a pizza"""
        pizza = Pizza.objects.create(
            name='Margherita',
            description='Classic pizza',
            base_price=100000,
            category=self.category
        )
        self.assertEqual(pizza.name, 'Margherita')
        self.assertIsNotNone(pizza.code)
    
    def test_pizza_code_generation(self):
        """Test automatic pizza code generation"""
        pizza1 = Pizza.objects.create(
            name='Pizza 1',
            description='Test',
            base_price=100000,
            category=self.category
        )
        pizza2 = Pizza.objects.create(
            name='Pizza 2',
            description='Test',
            base_price=100000,
            category=self.category
        )
        
        self.assertIsNotNone(pizza1.code)
        self.assertIsNotNone(pizza2.code)
        self.assertNotEqual(pizza1.code, pizza2.code)
    
    def test_pizza_availability(self):
        """Test pizza availability flag"""
        pizza = Pizza.objects.create(
            name='Test Pizza',
            description='Test',
            base_price=100000,
            category=self.category,
            is_available=False
        )
        self.assertFalse(pizza.is_available)


class DrinkModelTests(TestCase):
    """Tests for Drink model"""
    
    def setUp(self):
        self.category = Category.objects.create(
            name='Drinks',
            slug='drinks'
        )
    
    def test_create_drink(self):
        """Test creating a drink"""
        drink = Drink.objects.create(
            name='Coca Cola',
            description='Soft drink',
            price=15000,
            category=self.category
        )
        self.assertEqual(drink.name, 'Coca Cola')
        self.assertIsNotNone(drink.code)
    
    def test_drink_code_generation(self):
        """Test automatic drink code generation"""
        drink = Drink.objects.create(
            name='Test Drink',
            description='Test',
            price=15000,
            category=self.category
        )
        self.assertTrue(drink.code.startswith('DR'))


class ToppingModelTests(TestCase):
    """Tests for Topping model"""
    
    def test_create_topping(self):
        """Test creating a topping"""
        topping = Topping.objects.create(
            name='Cheese',
            description='Extra cheese',
            price=5000
        )
        self.assertEqual(topping.name, 'Cheese')
        self.assertIsNotNone(topping.code)
    
    def test_topping_code_generation(self):
        """Test automatic topping code generation"""
        topping = Topping.objects.create(
            name='Test Topping',
            description='Test',
            price=5000
        )
        self.assertTrue(topping.code.startswith('TP'))


class SideDishModelTests(TestCase):
    """Tests for SideDish model"""
    
    def test_create_side_dish(self):
        """Test creating a side dish"""
        side = SideDish.objects.create(
            name='Garlic Bread',
            description='Crispy garlic bread',
            price=25000
        )
        self.assertEqual(side.name, 'Garlic Bread')
        self.assertIsNotNone(side.code)


class PizzaSizeTests(TestCase):
    """Tests for PizzaSize model"""
    
    def setUp(self):
        self.category = Category.objects.create(name='Pizza', slug='pizza')
        self.pizza = Pizza.objects.create(
            name='Test Pizza',
            description='Test',
            base_price=100000,
            category=self.category
        )
        self.size = Size.objects.create(size='M', display_name='Medium')
    
    def test_create_pizza_size(self):
        """Test creating a pizza size variant"""
        pizza_size = PizzaSize.objects.create(
            pizza=self.pizza,
            size=self.size,
            price=150000
        )
        self.assertEqual(pizza_size.pizza, self.pizza)
        self.assertEqual(pizza_size.size, self.size)
        self.assertEqual(pizza_size.price, 150000)
    
    def test_pizza_size_uniqueness(self):
        """Test pizza size uniqueness constraint"""
        PizzaSize.objects.create(
            pizza=self.pizza,
            size=self.size,
            price=150000
        )
        
        with self.assertRaises(Exception):
            PizzaSize.objects.create(
                pizza=self.pizza,
                size=self.size,
                price=160000
            )


class ProductViewsTests(TestCase):
    """Tests for product views"""
    
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Pizza', slug='pizza')
        self.pizza = Pizza.objects.create(
            name='Test Pizza',
            description='Test description',
            base_price=100000,
            category=self.category
        )
    
    def test_menu_view(self):
        """Test menu view"""
        response = self.client.get('/products/menu/')
        self.assertEqual(response.status_code, 200)
    
    def test_menu_view_with_search(self):
        """Test menu view with search query"""
        response = self.client.get('/products/menu/?search=Test')
        self.assertEqual(response.status_code, 200)
