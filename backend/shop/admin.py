from django.contrib import admin
from .models import Product, Comment, Repliess, ProductImage, Rating, Brand,Series, Category, SubCategory, ProductAttribute, Variant, Size, UseCase, Concern, SkinType, Combo, Banner
from import_export.admin import ImportExportModelAdmin
from .resources import ProductResource, ProductAttributeResource, ProductImageResource, BrandResource, SeriesResource, CategoryResource, SubCategoryResource
# Register your models here.

class VariantInline(admin.TabularInline):
    model = Variant
    extra = 0

class VariantAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    model = Variant
    resource_class = ProductAttributeResource

class SizeInline(admin.TabularInline):
    model = Size
    extra = 1
    fields = ['name', 'price', 'stock']

class SizeAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    model = Size
    resource_class = ProductAttributeResource


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0

class ProductImageAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    model = ProductImage
    resource_class = ProductImageResource

class RatingInLine(admin.TabularInline):
    model = Rating
    extra = 0

class BrandAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    model = Brand
    resource_class = ProductAttributeResource

class SeriesAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    model = Series
    resource_class = ProductAttributeResource

class CategoryAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    model = Category
    resource_class = ProductAttributeResource

class SubCategoryAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    model = SubCategory
    resource_class = ProductAttributeResource

class UseCaseAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    model = UseCase
    resource_class = ProductAttributeResource

class SkinTypeAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    model = SkinType 
    resource_class = ProductAttributeResource

class ComboAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    model = Combo 
    resource_class = ProductAttributeResource

class ConcernAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    model = Concern 
    resource_class = ProductAttributeResource

class ProductAttributeAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    model = ProductAttribute
    resource_class = ProductAttributeResource

class AttributeInline(admin.TabularInline):
    model = ProductAttribute
    extra = 0

class ProductsAdmin(ImportExportModelAdmin,admin.ModelAdmin):
    inlines = [SizeInline, ProductImageInline, RatingInLine, AttributeInline]
    resource_class = ProductResource

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        # A product with sizes tracks stock per size, so the product-level
        # count is disabled (it is kept in sync automatically by a signal).
        if db_field.name == 'stock_count' and request.resolver_match:
            object_id = request.resolver_match.kwargs.get('object_id')
            if object_id and Size.objects.filter(product_id=object_id).exists():
                kwargs['disabled'] = True
        return super().formfield_for_dbfield(db_field, request, **kwargs)


class BannerAdmin(admin.ModelAdmin):
    list_display = ['name', 'has_image', 'is_active', 'display_order', 'updated_at']
    list_editable = ['is_active', 'display_order']
    list_filter = ['is_active']
    search_fields = ['name', 'text']
    fields = ['name', 'text', 'link_text', 'link_url', 'image', 'image_alt', 'is_active', 'display_order']

    @admin.display(boolean=True, description='Hero image')
    def has_image(self, obj):
        return bool(obj.image)

admin.site.register(Product,ProductsAdmin)
admin.site.register(UseCase,UseCaseAdmin)
admin.site.register(Comment)
admin.site.register(Repliess)
admin.site.register(Brand, BrandAdmin)
admin.site.register(Variant, VariantAdmin)
admin.site.register(Size, SizeAdmin)
admin.site.register(ProductImage, ProductImageAdmin)
admin.site.register(Series,SeriesAdmin)
admin.site.register(Category,CategoryAdmin)
admin.site.register(SubCategory,SubCategoryAdmin)
admin.site.register(ProductAttribute, ProductAttributeAdmin)
admin.site.register(SkinType, SkinTypeAdmin)
admin.site.register(Combo, ComboAdmin)
admin.site.register(Concern, ConcernAdmin)
admin.site.register(Banner, BannerAdmin)
