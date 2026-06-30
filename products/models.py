# kir to kale mani :)


from django.db import models


class ProductCategory(models.Model):
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)


class ProductsTags(models.Model):
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)


class Product(models.Model):
    tag = models.ManyToManyField(ProductsTags)
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT)
    name = models.CharField(max_length=255)
    price = models.PositiveIntegerField(default=0)
    quantity = models.PositiveIntegerField(default=0)
