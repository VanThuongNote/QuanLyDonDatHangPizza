from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Order, OrderItem
from apps.products.models import Category, Pizza, Topping, Size, PizzaSize

User = get_user_model()

class OrderModelTests(TestCase):
    """Tests for Order model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='testpass123',
            role='customer'
        )
    
    def test_create_order(self):
        """Test creating an order"""
        order = Order.objects.create(
            customer=self.user,
            total_price=500000,
            status='pending'
        )
        self.assertEqual(order.customer, self.user)
        self.assertEqual(order.total_price, 500000)
        self.assertEqual(order.status, 'pending')
    
    def test_order_status_choices(self):
        """Test order status choices"""
        statuses = ['pending', 'confirmed', 'preparing', 'ready', 'shipping', 'completed', 'cancelled']
        
        for i, status in enumerate(statuses):
            user = User.objects.create_user(
                username=f'user{i}@example.com',
                email=f'user{i}@example.com',
                password='testpass123',
                role='customer'
            )
            order = Order.objects.create(
                customer=user,
                total_price=500000,
                status=status
            )
            self.assertEqual(order.status, status)
    
    def test_order_timestamp(self):
        """Test order creation timestamp"""
        order = Order.objects.create(
            customer=self.user,
            total_price=500000,
            status='pending'
        )
        self.assertIsNotNone(order.created_at)
        self.assertIsNotNone(order.updated_at)


class OrderItemModelTests(TestCase):
    """Tests for OrderItem model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='testpass123',
            role='customer'
        )
        self.order = Order.objects.create(
            customer=self.user,
            total_price=500000,
            status='pending'
        )
        
        self.category = Category.objects.create(name='Pizza', slug='pizza')
        self.pizza = Pizza.objects.create(
            name='Margherita',
            description='Classic pizza',
            base_price=100000,
            category=self.category
        )
        self.size = Size.objects.create(size='M', display_name='Medium')
        self.pizza_size = PizzaSize.objects.create(
            pizza=self.pizza,
            size=self.size,
            price=150000
        )
    
    def test_create_order_item(self):
        """Test creating an order item"""
        item = OrderItem.objects.create(
            order=self.order,
            pizza=self.pizza,
            size=self.size.size,
            quantity=2,
            price=150000
        )
        self.assertEqual(item.order, self.order)
        self.assertEqual(item.pizza, self.pizza)
        self.assertEqual(item.quantity, 2)
    
    def test_order_item_with_toppings(self):
        """Test order item with toppings"""
        item = OrderItem.objects.create(
            order=self.order,
            pizza=self.pizza,
            size=self.size.size,
            quantity=1,
            price=150000
        )
        
        topping = Topping.objects.create(
            name='Extra Cheese',
            price=10000
        )
        item.toppings.add(topping)
        
        self.assertEqual(item.toppings.count(), 1)
        self.assertIn(topping, item.toppings.all())


class OrderServiceTests(TestCase):
    """Tests for OrderService class"""
    
    def setUp(self):
        from apps.orders.views import OrderService
        self.service = OrderService
        
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='testpass123',
            role='customer'
        )
        self.category = Category.objects.create(name='Pizza', slug='pizza')
        self.pizza = Pizza.objects.create(
            name='Test Pizza',
            description='Test',
            base_price=100000,
            category=self.category
        )
        self.size = Size.objects.create(size='M', display_name='Medium')
    
    def test_get_customer_orders(self):
        """Test getting customer orders"""
        order1 = Order.objects.create(
            customer=self.user,
            total_price=500000,
            status='pending'
        )
        order2 = Order.objects.create(
            customer=self.user,
            total_price=300000,
            status='completed'
        )
        
        orders = self.service.get_customer_orders(self.user)
        self.assertEqual(orders.count(), 2)
    
    def test_update_order_status(self):
        """Test updating order status"""
        order = Order.objects.create(
            customer=self.user,
            total_price=500000,
            status='pending'
        )
        
        updated_order = self.service.update_order_status(order.id, 'confirmed')
        self.assertEqual(updated_order.status, 'confirmed')


class OrderViewsTests(TestCase):
    """Tests for order views"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='testpass123',
            role='customer'
        )
        self.order = Order.objects.create(
            customer=self.user,
            total_price=500000,
            status='pending'
        )
    
    def test_cart_view(self):
        """Test cart view"""
        response = self.client.get('/orders/cart/')
        self.assertEqual(response.status_code, 200)
    
    def test_order_history_view_unauthenticated(self):
        """Test order history view requires authentication"""
        response = self.client.get('/orders/history/')
        # Should redirect to login
        self.assertEqual(response.status_code, 302)
    
    def test_order_history_view_authenticated(self):
        """Test order history view for authenticated user"""
        self.client.login(
            username='testuser@example.com',
            password='testpass123'
        )
        response = self.client.get('/orders/history/')
        self.assertEqual(response.status_code, 200)
    
    def test_order_history_with_filter(self):
        """Test order history with status filter"""
        self.client.login(
            username='testuser@example.com',
            password='testpass123'
        )
        response = self.client.get('/orders/history/?status=pending')
        self.assertEqual(response.status_code, 200)
    
    def test_order_detail_view_own_order(self):
        """Test viewing own order detail"""
        self.client.login(
            username='testuser@example.com',
            password='testpass123'
        )
        response = self.client.get(f'/orders/detail/{self.order.id}/')
        self.assertEqual(response.status_code, 200)
    
    def test_order_detail_view_other_order(self):
        """Test cannot view other user's order detail"""
        other_user = User.objects.create_user(
            username='other@example.com',
            email='other@example.com',
            password='testpass123',
            role='customer'
        )
        other_order = Order.objects.create(
            customer=other_user,
            total_price=500000,
            status='pending'
        )
        
        self.client.login(
            username='testuser@example.com',
            password='testpass123'
        )
        response = self.client.get(f'/orders/detail/{other_order.id}/')
        # Should be redirected or get 403
        self.assertIn(response.status_code, [302, 403])


class OrderSearchAndFilterTests(TestCase):
    """Tests for order search and filter functionality"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='testpass123',
            role='customer'
        )
        
        # Create orders with different statuses
        self.order_pending = Order.objects.create(
            customer=self.user,
            total_price=500000,
            status='pending'
        )
        self.order_completed = Order.objects.create(
            customer=self.user,
            total_price=300000,
            status='completed'
        )
    
    def test_order_history_search(self):
        """Test searching orders"""
        self.client.login(
            username='testuser@example.com',
            password='testpass123'
        )
        response = self.client.get(f'/orders/history/?search={self.order_pending.id}')
        self.assertEqual(response.status_code, 200)
    
    def test_order_history_status_filter(self):
        """Test filtering orders by status"""
        self.client.login(
            username='testuser@example.com',
            password='testpass123'
        )
        response = self.client.get('/orders/history/?status=completed')
        self.assertEqual(response.status_code, 200)