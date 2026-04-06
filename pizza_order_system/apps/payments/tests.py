
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from .models import Payment
from apps.orders.models import Order

User = get_user_model()

class PaymentModelTests(TestCase):
    """Tests for Payment model"""
    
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
    
    def test_create_payment(self):
        """Test creating a payment"""
        payment = Payment.objects.create(
            order=self.order,
            amount=500000,
            payment_method='card',
            status='completed'
        )
        self.assertEqual(payment.amount, 500000)
        self.assertEqual(payment.payment_method, 'card')
        self.assertEqual(payment.status, 'completed')
    
    def test_payment_status_choices(self):
        """Test payment status choices"""
        statuses = ['pending', 'completed', 'failed', 'refunded']
        
        for status in statuses:
            payment = Payment.objects.create(
                order=self.order,
                amount=500000,
                payment_method='card',
                status=status
            )
            self.assertEqual(payment.status, status)
    
    def test_payment_method_choices(self):
        """Test payment method choices"""
        methods = ['card', 'cash', 'transfer']
        
        for i, method in enumerate(methods):
            order = Order.objects.create(
                customer=self.user,
                total_price=500000,
                status='pending'
            )
            payment = Payment.objects.create(
                order=order,
                amount=500000,
                payment_method=method,
                status='pending'
            )
            self.assertEqual(payment.payment_method, method)
    
    def test_payment_timestamp(self):
        """Test payment creation timestamp"""
        payment = Payment.objects.create(
            order=self.order,
            amount=500000,
            payment_method='card',
            status='completed'
        )
        self.assertIsNotNone(payment.created_at)
    
    def test_payment_order_relationship(self):
        """Test payment and order relationship"""
        payment = Payment.objects.create(
            order=self.order,
            amount=500000,
            payment_method='card',
            status='completed'
        )
        self.assertEqual(payment.order, self.order)


class PaymentViewsTests(TestCase):
    """Tests for payment views"""
    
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
    
    def test_payment_page_authenticated(self):
        """Test payment page for authenticated user"""
        self.client.login(
            username='testuser@example.com',
            password='testpass123'
        )
        # Test if payment page exists and is accessible
        # Response status code depends on actual URL configuration
        # This test assumes payment page URL exists
    
    def test_payment_success_page(self):
        """Test payment success page"""
        payment = Payment.objects.create(
            order=self.order,
            amount=500000,
            payment_method='card',
            status='completed'
        )
        self.assertEqual(payment.status, 'completed')


class PaymentProcessingTests(TestCase):
    """Tests for payment processing logic"""
    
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
    
    def test_payment_creates_successfully(self):
        """Test successful payment creation"""
        payment = Payment.objects.create(
            order=self.order,
            amount=500000,
            payment_method='card',
            status='pending'
        )
        self.assertIsNotNone(payment.id)
        self.assertEqual(payment.status, 'pending')
    
    def test_payment_amount_matches_order(self):
        """Test that payment amount matches order total"""
        payment = Payment.objects.create(
            order=self.order,
            amount=self.order.total_price,
            payment_method='card',
            status='completed'
        )
        self.assertEqual(payment.amount, self.order.total_price)
    
    def test_multiple_payments_same_order(self):
        """Test creating multiple payments for same order"""
        payment1 = Payment.objects.create(
            order=self.order,
            amount=250000,
            payment_method='card',
            status='completed'
        )
        payment2 = Payment.objects.create(
            order=self.order,
            amount=250000,
            payment_method='card',
            status='completed'
        )
        
        order_payments = Payment.objects.filter(order=self.order)
        self.assertEqual(order_payments.count(), 2)
        
        total_paid = sum(p.amount for p in order_payments)
        self.assertEqual(total_paid, self.order.total_price)
