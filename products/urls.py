from django.urls import path

from products.apis import (
    ProductCategoryListCreateAPIView,
    ProductCategoryRetrieveUpdateDestroyAPIView,
    ProductListCreateAPIView,
    ProductRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path(
        route="",
        view=ProductListCreateAPIView.as_view(),
        name="product-list-create",
    ),
    path(
        route="category/",
        view=ProductCategoryListCreateAPIView.as_view(),
        name="product-category-list-create",
    ),
    path(
        route="<int:product_id>/",
        view=ProductRetrieveUpdateDestroyAPIView.as_view(),
        name="product-update-delete-retrieve",
    ),
    path(
        route="category/<int:product_category_id>/",
        view=ProductCategoryRetrieveUpdateDestroyAPIView.as_view(),
        name="product-category-update-delete-retrieve",
    ),
]
