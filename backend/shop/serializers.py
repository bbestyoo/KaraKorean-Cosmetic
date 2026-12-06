from rest_framework import serializers
from .models import Product, Comment, Repliess, ProductImage, Rating, ProductAttribute, Variant, Size, UseCase, SkinType, Concern, Banner
from django.contrib.auth.models import User
from django.db.models import Sum

class ReplySerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField() #yo garexi i can define serializers for user by myself i.e. user ko kun attribute pathaune vanera
    comment = serializers.PrimaryKeyRelatedField(read_only=True)
    user_dp = serializers.SerializerMethodField()
    published_date = serializers.DateField(format='%Y-%m-%d', read_only=True)
    class Meta:
        model = Repliess
        fields = ['user', 'comment','text','published_date','user_dp']
    def get_user(self, obj):
        return obj.user.name
    
    def get_user_dp(self, obj):
        request = self.context.get('request')
        if obj.user.dp and request:
            return request.build_absolute_uri(f"/media/{obj.user.dp}")



class CommentSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField() #yo garexi i can define serializers for user by myself i.e. user ko kun attribute pathaune vanera
    product = serializers.PrimaryKeyRelatedField(read_only=True)
    replies = ReplySerializer(many=True, read_only=True)
    user_dp = serializers.SerializerMethodField()
    published_date = serializers.DateField(format='%Y-%m-%d', read_only=True)

    class Meta:
        model = Comment
        fields = '__all__'

    def get_user(self, obj):
        return obj.user.name
    
    def get_user_dp(self, obj):
        request = self.context.get('request')
        if obj.user.dp:
            return request.build_absolute_uri(f"/media/{obj.user.dp}")
    
class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'product']

class RatingSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField(read_only = True)
    product = serializers.PrimaryKeyRelatedField(read_only =True)
    user_dp = serializers.SerializerMethodField(read_only = True)
    
    class Meta:
        model = Rating
        fields = '__all__'

    def get_user(self, obj):
        return obj.user.name
    
    def get_user_dp(self, obj):
        request = self.context.get('request')
        if obj.user.dp and request:
            return request.build_absolute_uri(f"/media/{obj.user.dp}")
        
class ProductAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductAttribute
        fields = ['attribute', 'value']

class VariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Variant
        fields = ['id', 'name', 'additional_price']

class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ['id', 'name', 'price', 'stock', 'product']
    
class GetProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many = True, read_only = True)
    ratings = serializers.SerializerMethodField()
    category = serializers.StringRelatedField()
    usecases = serializers.SlugRelatedField(many=True, read_only=True, slug_field='name')
    variants = VariantSerializer(many=True, read_only=True)
    sizes = SizeSerializer(many=True, read_only=True)
    class Meta:
        model = Product
        fields = ['product_id','name','category','usecases','price','old_price', 'before_deal_price','images','ratings','variants','sizes','stock_count']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['stock_count'] = self._effective_stock(data)
        return data

    @staticmethod
    def _effective_stock(data):
        sizes = data.get('sizes')
        if sizes:
            return sum(size.get('stock', 0) for size in sizes)
        return data.get('stock_count', 0)

    def get_ratings(self,obj):
        request = self.context.get('request')
        stats = {}
        ratings = Rating.objects.filter(product=obj)
        if ratings.exists():
            total_ratings = ratings.count()
            #show how many stars ratings were rated acc to each star
            rating_dict = {1:0, 2:0, 3:0, 4:0, 5:0}
            for rating in ratings:
                rating_dict[rating.rating] += 1
            avg_rating = sum(rating.rating for rating in ratings) / len(ratings)
            avg_rating = round(avg_rating, 1)
            stats = {'total_ratings': total_ratings, 'rating_dict': rating_dict, 'avg_rating': avg_rating}
        else:
            stats = {'total_ratings': 0, 'rating_dict': {1:0, 2:0, 3:0, 4:0, 5:0}, 'avg_rating':0}
        serializer = RatingSerializer(ratings, many=True, context={'request': request})
        return {"stats":stats, "data":serializer.data}
    
    def get_brandName(self, obj):
        return obj.brand.name


class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many = True, read_only = True)
    brandName = serializers.SerializerMethodField()
    ratings = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    sub_category_name = serializers.SerializerMethodField()
    usecases = serializers.SlugRelatedField(many=True, slug_field='name', queryset=UseCase.objects.all(), required=False)
    skin_type = serializers.SlugRelatedField(many=True, slug_field='name', queryset=SkinType.objects.all(), required=False)
    concern = serializers.SlugRelatedField(many=True, slug_field='name', queryset=Concern.objects.all(), required=False)
    attributes = ProductAttributeSerializer(many=True, read_only=True)
    variants = VariantSerializer(many=True, read_only=True)
    sizes = SizeSerializer(many=True, read_only=True)
    published_date = serializers.DateField(format='%Y-%m-%d', read_only=True)
    class Meta:
        model = Product
        fields = '__all__'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['stock_count'] = self._effective_stock(data)
        return data

    @staticmethod
    def _effective_stock(data):
        sizes = data.get('sizes')
        if sizes:
            return sum(size.get('stock', 0) for size in sizes)
        return data.get('stock_count', 0)

    def to_internal_value(self, data):
        # Per-size stock is the single source of truth for a product that has
        # sizes, so a client-supplied stock_count must never overwrite it.
        instance = getattr(self, 'instance', None)
        if instance is not None and instance.sizes.exists():
            data = data.copy()
            data.pop('stock_count', None)
        return super().to_internal_value(data)

    def get_ratings(self,obj):
        request = self.context.get('request')
        stats = {}
        ratings = Rating.objects.filter(product=obj)
        if ratings.exists():
            total_ratings = ratings.count()
            #show how many stars ratings are rated acc to each star
            rating_dict = {1:0, 2:0, 3:0, 4:0, 5:0}
            for rating in ratings:
                rating_dict[rating.rating] += 1
            avg_rating = sum(rating.rating for rating in ratings) / len(ratings)
            avg_rating = round(avg_rating, 1)
            stats = {'total_ratings': total_ratings, 'rating_dict': rating_dict, 'avg_rating': avg_rating}
        else:
            stats = {'total_ratings': 0, 'rating_dict': {1:0, 2:0, 3:0, 4:0, 5:0}, 'avg_rating':0}
        serializer = RatingSerializer(ratings, many=True, context={'request': request})
        return {"stats":stats, "data":serializer.data}
    
    def get_brandName(self, obj):
        return obj.brand.name
    
    def get_category_name(self, obj):
        return obj.category.name if obj.category else None
    
    def get_sub_category_name(self, obj):
        return obj.sub_category.name if obj.sub_category else None

class UseCaseSerializer(serializers.ModelSerializer):

    class Meta:
        model = UseCase
        fields = '__all__'

class BannerSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = Banner
        fields = ['id', 'name', 'text', 'link_text', 'link_url', 'image', 'image_alt', 'display_order']

    def get_image(self, obj):
        if not obj.image:
            return None
        request = self.context.get('request')
        return request.build_absolute_uri(obj.image.url) if request else obj.image.url
