from django.db import models
from apps.users.file_handlers import upload_product_image_path

# Create your models here.
class Category(models.Model):
    """Danh mục sản phẩm (Pizza, Đồ uống, Món phụ) (US-03)"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"

class Topping(models.Model):
    """Các loại topping bổ sung cho pizza (US-04)"""
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='toppings', null=True, blank=True)
    code = models.CharField(max_length=10, unique=True, blank=True, null=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=8, decimal_places=3)
    image = models.ImageField(
        upload_to=upload_product_image_path,
        blank=True,
        null=True,
        help_text='Ảnh sản phẩm tối đa 5MB (PNG, JPG, GIF, WebP)'
    )
    stock_quantity = models.PositiveIntegerField(default=100, verbose_name="Số lượng tồn kho")
    is_available = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.code:
            # Generate code like TP001, TP002, etc.
            latest_topping = Topping.objects.all().order_by('-id').first()
            next_id = (latest_topping.id if latest_topping else 0) + 1
            self.code = f'TP{next_id:03d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} - {self.name}"

class Size(models.Model):
    """Kích thước pizza (S, M, L)"""
    SIZE_CHOICES = [
        ('S', 'Small'),
        ('M', 'Medium'),
        ('L', 'Large'),
    ]
    size = models.CharField(max_length=1, choices=SIZE_CHOICES, unique=True)
    display_name = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.get_size_display()}"

    class Meta:
        verbose_name_plural = "Sizes"

class Pizza(models.Model):
    """Thông tin chi tiết về từng loại Pizza"""
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='pizzas', null=True, blank=True)
    code = models.CharField(max_length=10, unique=True, blank=True, null=True)
    name = models.CharField(max_length=100)
    description = models.TextField()
    base_price = models.DecimalField(max_digits=12, decimal_places=3)
    image = models.ImageField(
        upload_to=upload_product_image_path,
        blank=True,
        null=True,
        help_text='Ảnh sản phẩm tối đa 5MB (PNG, JPG, GIF, WebP)'
    )
    stock_quantity = models.PositiveIntegerField(default=100, verbose_name="Số lượng tồn kho")
    is_available = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.code:
            # Generate code like PZ001, PZ002, etc.
            latest_pizza = Pizza.objects.all().order_by('-id').first()
            next_id = (latest_pizza.id if latest_pizza else 0) + 1
            self.code = f'PZ{next_id:03d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} - {self.name}"

class PizzaSize(models.Model):
    pizza = models.ForeignKey(Pizza, on_delete=models.CASCADE, related_name='sizes')
    size = models.ForeignKey(Size, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=12, decimal_places=3)

    class Meta:
        unique_together = ('pizza', 'size')

    def __str__(self):
        return f"{self.pizza.name} - {self.size.get_size_display()}: {self.price}"

class Drink(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='drinks', null=True, blank=True)
    code = models.CharField(max_length=10, unique=True, blank=True, null=True)
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=3)
    image = models.ImageField(
        upload_to=upload_product_image_path,
        blank=True,
        null=True,
        help_text='Ảnh sản phẩm tối đa 5MB (PNG, JPG, GIF, WebP)'
    )
    stock_quantity = models.PositiveIntegerField(default=100, verbose_name="Số lượng tồn kho")
    is_available = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.code:
            # Generate code like DR001, DR002, etc.
            latest_drink = Drink.objects.all().order_by('-id').first()
            next_id = (latest_drink.id if latest_drink else 0) + 1
            self.code = f'DR{next_id:03d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} - {self.name}"

class SideDish(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='side_dishes', null=True, blank=True)
    code = models.CharField(max_length=10, unique=True, blank=True, null=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=12, decimal_places=3)
    image = models.ImageField(
        upload_to=upload_product_image_path,
        blank=True,
        null=True,
        help_text='Ảnh sản phẩm tối đa 5MB (PNG, JPG, GIF, WebP)'
    )
    stock_quantity = models.PositiveIntegerField(default=100, verbose_name="Số lượng tồn kho")
    is_available = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.code:
            # Generate code like SD001, SD002, etc.
            latest_side = SideDish.objects.all().order_by('-id').first()
            next_id = (latest_side.id if latest_side else 0) + 1
            self.code = f'SD{next_id:03d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} - {self.name}"

    class Meta:
        verbose_name_plural = "Side Dishes"