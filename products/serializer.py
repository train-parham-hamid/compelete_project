
from attr import field, fields
from rest_framework import serializers

from products.models import Product, ProductCategory, ProductsTags


class ProductCategoryInputModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCategory
        fields = ("name", "is_active")


class ProductCategoryOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCategory
        fields = ("id", "name", "is_active")


class ProductTagOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductsTags
        fields = "__all__"


class ProductInputModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("name", "price", "quantity", "category")


class ProductOutputModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("id", "name", "price", "quantity", "category", "tags")

    category = ProductCategoryOutputSerializer()
    tags = serializers.SerializerMethodField()

    def get_tags(self, obj: Product) -> ProductTagOutputSerializer:
        tags = obj.tag.all()
        return ProductTagOutputSerializer(instance=tags, many=True).data

class ProductTagInputModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductsTags
        fields = "__all__"

class ProductTagOutputModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductsTags
        fields = "__all__"
