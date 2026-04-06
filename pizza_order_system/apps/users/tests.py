from django.test import TestCase

# Create your tests here.
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
from PIL import Image
import tempfile
import os

User = get_user_model()

class UserModelTests(TestCase):
    """Tests for User model"""
    
    def setUp(self):
        self.user_data = {
            'username': 'testuser@example.com',
            'email': 'testuser@example.com',
            'password': 'testpass123',
            'first_name': 'Test',
            'phone': '0123456789',
            'role': 'customer'
        }
    
    def test_create_user(self):
        """Test creating a new user"""
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(user.username, 'testuser@example.com')
        self.assertEqual(user.email, 'testuser@example.com')
        self.assertEqual(user.role, 'customer')
    
    def test_user_role_choices(self):
        """Test user role choices"""
        valid_roles = ['customer', 'kitchen', 'service', 'delivery', 'manager']
        user = User.objects.create_user(**self.user_data)
        
        for role in valid_roles:
            user.role = role
            user.save()
            self.assertEqual(user.role, role)
    
    def test_user_phone_field(self):
        """Test user phone field"""
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(user.phone, '0123456789')
    
    def test_user_address_field(self):
        """Test user address field"""
        self.user_data['address'] = '123 Main St, City, Country'
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(user.address, '123 Main St, City, Country')


class UserAuthenticationTests(TestCase):
    """Tests for user authentication"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='testpass123',
            role='customer'
        )
    
    def test_user_login(self):
        """Test user login"""
        logged_in = self.client.login(
            username='testuser@example.com',
            password='testpass123'
        )
        self.assertTrue(logged_in)
    
    def test_invalid_login(self):
        """Test invalid login"""
        logged_in = self.client.login(
            username='testuser@example.com',
            password='wrongpassword'
        )
        self.assertFalse(logged_in)
    
    def test_user_logout(self):
        """Test user logout"""
        self.client.login(
            username='testuser@example.com',
            password='testpass123'
        )
        response = self.client.get('/logout/')
        self.assertEqual(response.status_code, 302)  # Redirect


class FileUploadValidatorTests(TestCase):
    """Tests for file upload validation"""
    
    def setUp(self):
        from apps.users.file_handlers import FileUploadValidator
        self.validator = FileUploadValidator
    
    def create_test_image(self, size=(100, 100), image_format='PNG'):
        """Helper method to create a test image"""
        image = Image.new('RGB', size, color='red')
        temp_file = BytesIO()
        image.save(temp_file, format=image_format)
        temp_file.seek(0)
        return temp_file
    
    def test_valid_image_jpeg(self):
        """Test validating a valid JPEG image"""
        image_data = self.create_test_image(image_format='JPEG')
        file = SimpleUploadedFile(
            'test.jpg',
            image_data.read(),
            content_type='image/jpeg'
        )
        # Should not raise exception
        result = self.validator.validate_image(file)
        self.assertTrue(result['valid'])
    
    def test_valid_image_png(self):
        """Test validating a valid PNG image"""
        image_data = self.create_test_image(image_format='PNG')
        file = SimpleUploadedFile(
            'test.png',
            image_data.read(),
            content_type='image/png'
        )
        result = self.validator.validate_image(file)
        self.assertTrue(result['valid'])
    
    def test_file_size_limit(self):
        """Test file size validation"""
        from django.core.exceptions import ValidationError
        
        # Create a file larger than 5MB (default limit)
        large_file = SimpleUploadedFile(
            'large.jpg',
            b'x' * (6 * 1024 * 1024),
            content_type='image/jpeg'
        )
        
        with self.assertRaises(ValidationError):
            self.validator.validate_image(large_file)
    
    def test_invalid_mime_type(self):
        """Test validation with invalid MIME type"""
        from django.core.exceptions import ValidationError
        
        file = SimpleUploadedFile(
            'test.pdf',
            b'fake pdf content',
            content_type='application/pdf'
        )
        
        with self.assertRaises(ValidationError):
            self.validator.validate_image(file)
    
    def test_generate_safe_filename(self):
        """Test safe filename generation"""
        filename = self.validator.generate_safe_filename(
            'my_image.jpg',
            prefix='avatar'
        )
        
        # Check filename format
        self.assertTrue(filename.startswith('avatar_'))
        self.assertTrue(filename.endswith('.jpg'))
        # Check it contains UUID (hex characters)
        self.assertGreater(len(filename), len('avatar_.jpg'))