import sys
from django.db import models
from userauth.models import User
import uuid
from datetime import date
from django.conf import settings
from django.utils import timezone
from django.db.models import Avg
from django.utils.text import slugify
from ckeditor.fields import RichTextField


class Product(models.Model):
    # product_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product_id = models.SlugField(primary_key=True, unique=True,blank=True,max_length=300, editable=False)
    name = models.CharField(max_length=300)
    seo_friendly_name = models.CharField(max_length=200, blank=True, null=True)
    category = models.ForeignKey('Category', on_delete=models.CASCADE,null=True, related_name='products')
    sub_category = models.ForeignKey('SubCategory', on_delete=models.CASCADE,null=True,blank=True, related_name='products')
    brand = models.ForeignKey('Brand', on_delete=models.CASCADE,null=True, related_name='products')
    # series = models.ForeignKey('Series', on_delete=models.CASCADE,null=True,blank=True, related_name='products')   
    deal = models.BooleanField(default=False)
    old_price = models.FloatField(null=True,blank=True)
    before_deal_price = models.FloatField(null=True,blank=True)
    price = models.IntegerField(default=0)
    description= RichTextField(null=True, blank=True)
    meta_description = models.TextField(blank=True)
    meta_keywords = models.TextField(blank=True)
    published_date = models.DateField(default=date.today)
    trending = models.BooleanField(default=False)
    best_seller = models.BooleanField(default=False)
    featured = models.BooleanField(default=False)
    stock_count = models.PositiveIntegerField(default=0)
    usecases = models.ManyToManyField('UseCase', blank=True, related_name='products')
    skin_type = models.ManyToManyField('SkinType', blank=True, related_name='products')
    combo = models.ManyToManyField('Combo', blank=True, related_name='products')
    concern = models.ManyToManyField('Concern', blank=True, related_name='concern');

    def __str__(self):
        return self.name
    def save(self, *args, **kwargs):
        if not self.product_id:
            # Use seo_friendly_name if it exists, otherwise use name
            slug_source = self.seo_friendly_name if self.seo_friendly_name else self.name
            self.product_id = slugify(slug_source)
            original_id = self.product_id
            num = 1
            while Product.objects.filter(product_id=self.product_id).exists():
                self.product_id = f"{original_id}-{num}"
                num += 1
        super().save(*args, **kwargs)

class Variant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    name = models.CharField(max_length=100)
    additional_price = models.FloatField(default=0)

    def __str__(self):
        return f"{self.product.name} - {self.name}"

class Size(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sizes')
    name = models.CharField(max_length=50)  # e.g., XS, S, M, L, XL, XXL
    price = models.PositiveIntegerField(default=0)  # Absolute selling price for this size
    stock = models.PositiveIntegerField(default=0)  # Stock for this specific size

    class Meta:
        unique_together = ['product', 'name']

    def __str__(self):
        return f"{self.product.name} - {self.name}"

class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name="images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to='shop/images', default='')
    
    def __str__(self):
        return f"Image for {self.product.name}"
    
class ProductAttribute(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='attributes')
    attribute = models.CharField(max_length=50, blank=True, null=True)
    value = models.TextField(max_length=200,blank=True, null=True)


class Rating(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(default=0, choices=[(i, str(i)) for i in range(1, 6)])
    comment = models.CharField(max_length=100, blank=True)
    image = models.ImageField(upload_to='shop/images', blank=True, null=True)

    class Meta:
        unique_together = ('product', 'user')  # Ensure each user can only rate a product once

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

class Comment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name='comments', on_delete=models.CASCADE)
    text = models.CharField(max_length=100)
    published_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.text


class Repliess(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comment = models.ForeignKey(Comment, related_name='replies', on_delete=models.CASCADE)#very important is related name
    text = models.CharField(max_length=100)
    published_date = models.DateField(auto_now_add=True)

class Brand(models.Model):
    name = models.CharField(max_length=50)
    def __str__(self):
        return self.name
    
class Series(models.Model):
    name = models.CharField(max_length=50)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='series')
    category = models.ForeignKey('Category', on_delete=models.CASCADE, related_name='series')
    def __str__(self):
        return self.name

class Category(models.Model):
    name = models.CharField(max_length=50)
    def __str__(self):
        return self.name
    
class SubCategory(models.Model):
    name = models.CharField(max_length=50)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategories')
    def __str__(self):
        return self.name
    

class UseCase(models.Model):
    name = models.CharField(max_length=50)

    class Meta:
        verbose_name = 'Use Case'
        verbose_name_plural = 'Use Cases'

    def __str__(self):
        return self.name

class SkinType(models.Model):
    name = models.CharField(max_length=50)

    class Meta:
        verbose_name = 'Skin Type'
        verbose_name_plural = 'Skin Types'

    def __str__(self):
        return self.name

class Combo(models.Model):
    name = models.CharField(max_length=100)
    discount = models.FloatField(default=0)

    def __str__(self):
        return self.name

class Concern(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Banner(models.Model):
    name = models.CharField(max_length=200, help_text="Internal admin label for this banner")
    text = models.TextField(blank=True, null=True, help_text="The banner message shown to customers")
    link_text = models.CharField(max_length=100, blank=True, null=True, help_text="Optional call-to-action label, e.g. 'Shop Now'")
    link_url = models.CharField(max_length=500, blank=True, null=True, help_text="Optional link the CTA points to, e.g. /products")
    image = models.ImageField(upload_to='banners/', blank=True, null=True, help_text="Optional hero banner image. When set, it replaces the default home page hero.")
    image_alt = models.CharField(max_length=200, blank=True, null=True, help_text="Alt text for the hero banner image")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0, help_text="Lower numbers are shown first")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Banner'
        verbose_name_plural = 'Banners'
        ordering = ['display_order', 'name']

    def __str__(self):
        return self.name
