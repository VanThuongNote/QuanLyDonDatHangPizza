"""
File upload handler for user avatars and product images with validation
"""
import os
import uuid
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from pathlib import Path


class FileUploadValidator:
    """Validates files before upload"""
    
    # Allowed MIME types
    ALLOWED_MIME_TYPES = {
        'image/jpeg': ['.jpg', '.jpeg'],
        'image/png': ['.png'],
        'image/gif': ['.gif'],
        'image/webp': ['.webp'],
    }
    
    # Max file size in bytes (5MB)
    MAX_FILE_SIZE = 5 * 1024 * 1024
    
    @classmethod
    def validate_image(cls, file, max_size=None):
        """
        Validate image file
        
        Args:
            file: Django UploadedFile object or ImageFieldFile
            max_size: Maximum file size in bytes (default 5MB)
            
        Returns:
            dict with validation result
            
        Raises:
            ValidationError if file is invalid
        """
        if max_size is None:
            max_size = cls.MAX_FILE_SIZE
        
        # If file is already saved (ImageFieldFile), skip validation
        if not hasattr(file, 'content_type'):
            return {'valid': True, 'size': file.size, 'mime_type': 'image'}
            
        # Check file size
        if file.size > max_size:
            raise ValidationError(
                _('File size must be less than %(max_size)s MB') % {
                    'max_size': max_size // (1024 * 1024)
                }
            )
        
        # Get file extension
        ext = os.path.splitext(file.name)[1].lower()
        
        # Check MIME type and extension
        mime_type = file.content_type
        if mime_type not in cls.ALLOWED_MIME_TYPES:
            raise ValidationError(
                _('File type %(file_type)s is not allowed. Allowed types: %(allowed)s') % {
                    'file_type': mime_type,
                    'allowed': ', '.join(cls.ALLOWED_MIME_TYPES.keys())
                }
            )
        
        # Check extension matches MIME type
        if ext not in cls.ALLOWED_MIME_TYPES[mime_type]:
            raise ValidationError(
                _('File extension does not match file type')
            )
        
        return {'valid': True, 'size': file.size, 'mime_type': mime_type}
    
    @classmethod
    def generate_safe_filename(cls, original_filename, prefix='file'):
        """
        Generate a safe filename with random UUID
        
        Args:
            original_filename: Original filename
            prefix: Prefix for the filename (default 'file')
            
        Returns:
            Safe filename with random UUID
        """
        ext = os.path.splitext(original_filename)[1].lower()
        random_name = uuid.uuid4().hex
        return f'{prefix}_{random_name}{ext}'


def upload_avatar_path(instance, filename):
    """
    Generate upload path for user avatars
    Files are organized by user ID and saved outside webroot
    """
    safe_filename = FileUploadValidator.generate_safe_filename(filename, 'avatar')
    return f'user_files/{instance.id}/avatars/{safe_filename}'


def upload_product_image_path(instance, filename):
    """
    Generate upload path for product images
    Files are saved outside webroot
    """
    safe_filename = FileUploadValidator.generate_safe_filename(filename, 'product')
    product_type = instance.__class__.__name__.lower()
    return f'product_files/{product_type}/{instance.id}/{safe_filename}'
