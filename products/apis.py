from functools import partial

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product, ProductCategory, ProductsTags
from products.permissions import IsAdminUserOrReadOnly
from products.serializer import (
    ProductCategoryInputModelSerializer,
    ProductCategoryOutputSerializer,
    ProductInputModelSerializer,
    ProductOutputModelSerializer,
    ProductTagInputModelSerializer,
    ProductTagOutputModelSerializer,
)


class ProductListCreateAPIView(APIView):
    permission_classes = (IsAdminUserOrReadOnly,)

    @extend_schema(
        responses={
            "200": ProductOutputModelSerializer(many=True),
        },
        summary="List all products",
        description="""
        Retrieve a list of all available products.

        This endpoint returns a collection of product objects with their
        complete public information. It is typically used to populate
        product listings, catalog pages, and product selection components
        in the frontend application.

        Permissions:
        - Public users can access this endpoint.
        - Administrative users can manage products through the corresponding
        create/update/delete endpoints.

        Response:
        - Returns an array of product objects.
        - Returns an empty array if no products exist.
        """,
    )
    def get(self, request: Request) -> Response:
        product = Product.objects.all()

        return Response(
            data=ProductOutputModelSerializer(instance=product, many=True).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=ProductInputModelSerializer,
        responses={
            "201": ProductOutputModelSerializer,
        },
        summary="Create a product",
        description="""
        Create a new product in the system.

        This endpoint allows administrators to add a new product by
        providing the required product information in the request body.

        The submitted data is validated before the product is created.
        Upon successful creation, the API returns the complete details
        of the newly created product.

        Permissions:
        - Administrator access required.

        Request Body:
        - Product information as defined by ProductInputModelSerializer.

        Responses:
        - 201 Created: Product successfully created.
        - 400 Bad Request: Validation failed for one or more fields.
        - 403 Forbidden: User does not have permission to create products.
        """,
    )
    def post(self, request: Request) -> Response:
        serializer = ProductInputModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = Product.objects.create(**serializer.validated_data)

        return Response(
            data=ProductOutputModelSerializer(instance=product).data,
            status=status.HTTP_201_CREATED,
        )


class ProductRetrieveUpdateDestroyAPIView(APIView):
    permission_classes = (IsAdminUserOrReadOnly,)

    @extend_schema(
        responses={
            "201": ProductOutputModelSerializer,
        },
        summary="Retrieve product details",
        description="""
        Retrieve a single product using its unique ID.

        Returns detailed information about the specified product.
        If the product does not exist, a 404 Not Found response is returned.

        Permissions:
        - Read access is available to all users.
        - Modification actions are restricted to admin users.
        """,
    )
    def get(self, request: Request, product_id: int) -> Response:
        product = Product.objects.get(id=product_id)

        if not product:
            raise NotFound("Product not found !")

        return Response(
            data=ProductOutputModelSerializer(instance=product).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=ProductInputModelSerializer,
        responses={
            "200": ProductOutputModelSerializer,
        },
        summary="Update an existing product by ID",
        description="""
        Updates a product using the provided product ID and request payload.

        This endpoint:
        - Validates the incoming request data.
        - Retrieves the target product.
        - Updates the provided fields.
        - Saves the changes to the database.
        - Returns the updated product details.

        Raises:
        - 404 Not Found if the product does not exist.
        - 400 Bad Request if the request data is invalid.

        Parameters:
        - product_id (int): The ID of the product to update.

        Response:
        - 200 OK: Updated product information.
        """,
    )
    def put(self, request: Request, product_id: int) -> Response:
        serializer = ProductInputModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = Product.objects.get(id=product_id)

        if not product:
            raise NotFound("Product not found !")

        validated_data = serializer.validated_data

        for key, value in validated_data.items():
            setattr(product, key, value)

        product.save(update_fields=validated_data.keys())

        return Response(
            data=ProductOutputModelSerializer(instance=product).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=ProductInputModelSerializer,
        responses={
            "200": ProductOutputModelSerializer,
        },
        summary="Partially update a product",
        description="""
        Partially updates an existing product by its ID.

        Only the fields provided in the request body will be updated.
        The endpoint validates the incoming data, applies the changes
        to the specified product, and returns the updated product details.

        Raises:
        - 404 Not Found: If the product with the given ID does not exist.
        - 400 Bad Request: If the request data fails validation.

        Parameters:
        - product_id (int): Unique identifier of the product to update.

        Response:
        - 200 OK: Updated product information.
        """,
    )
    def patch(self, request: Request, product_id: int) -> Response:
        serializer = ProductInputModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = Product.objects.filter(id=product_id).first()

        if not product:
            raise NotFound("Product not found !")

        validated = serializer.validated_data

        for key, value in validated.items():
            setattr(product, key, value)

        product.save(update_fields=validated.keys())

        return Response(
            data=ProductOutputModelSerializer(instance=product).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        summary="Delete a product",
        description="""
            Deletes an existing product by its ID.

            This endpoint permanently removes the specified product from
            the database.

            Raises:
            - 404 Not Found: If the product with the given ID does not exist.

            Parameters:
            - product_id (int): Unique identifier of the product to delete.

            Response:
            - 204 No Content: Product successfully deleted.
            """,
    )
    def delete(self, request: Request, product_id: int) -> Response:
        product = Product.objects.get(id=product_id)
        if not product:
            raise NotFound("Product not found !")

        product.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductCategoryListCreateAPIView(APIView):
    permission_classes = (IsAdminUserOrReadOnly,)

    @extend_schema(
        summary="List product categories",
        description="""
    Retrieves a list of all product categories.

    This endpoint returns all available product categories stored in the system.
    It is typically used for displaying category filters, dropdowns, or navigation menus.

    It does not modify any data.
    """,
        responses={
            200: ProductCategoryOutputSerializer(many=True),
        },
    )
    def get(self, request: Request) -> Response:
        product_categories = ProductCategory.objects.all()

        return Response(
            data=ProductCategoryOutputSerializer(
                instance=product_categories, many=True
            ).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=ProductCategoryInputModelSerializer,
        responses={
            "201": ProductCategoryOutputSerializer,
            "400": ProductCategoryInputModelSerializer,
        },
        summary="Create a product category",
        description="""
        Creates a new product category.

        Main behavior:
        - Validates the incoming request data.
        - Creates a new product category in the system using validated data.
        - Returns the created category in the response.

        Rules:
        - Only authorized users (based on permissions) can access this endpoint.

        Request Body:
        - All required fields defined in ProductCategoryInputModelSerializer.

        Response:
        - 201 Created: Returns the newly created product category.
        - 400 Bad Request: Returned when validation fails.

        Notes:
        - This is a create (POST) operation for product categories.
        """,
    )
    def post(self, request: Request) -> Response:
        serializer = ProductCategoryInputModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_category = ProductCategory.objects.create(**serializer.validated_data)

        return Response(
            data=ProductCategoryOutputSerializer(instance=product_category).data,
            status=status.HTTP_201_CREATED,
        )


class ProductCategoryRetrieveUpdateDestroyAPIView(APIView):
    permission_classes = (IsAdminUserOrReadOnly,)

    @extend_schema(
        request=None,
        responses={
            "200": ProductCategoryOutputSerializer,
            "404": "Not Found",
        },
        summary="Retrieve a product category",
        description="""
        Retrieves a single product category by its ID.

        Main behavior:
        - Fetches the product category using the provided product_category_id.
        - If found, returns the category details.
        - If not found, raises a 404 error.

        Rules:
        - The endpoint is accessible based on IsAdminUserOrReadOnly permissions.

        Parameters:
        - product_category_id (int): Unique identifier of the product category.

        Response:
        - 200 OK: Returns the product category details.
        - 404 Not Found: If the category does not exist.

        Notes:
        - This is a read-only GET endpoint.
        """,
    )
    def get(self, request: Request, product_category_id: int) -> Response:
        product_category = ProductCategory.objects.filter(
            id=product_category_id
        ).first()

        if not product_category:
            raise NotFound("your category does not exist !")

        return Response(
            data=ProductCategoryOutputSerializer(instance=product_category).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=ProductCategoryInputModelSerializer,
        responses={
            "201": ProductCategoryOutputSerializer,
            "400": ProductCategoryInputModelSerializer,
            "404": "Not Found",
        },
        summary="Update a product category",
        description="""
        Updates an existing product category by its ID.

        Main behavior:
        - Validates incoming request data using ProductCategoryInputModelSerializer.
        - Retrieves the product category by product_category_id.
        - If found, updates the provided fields only.
        - Saves the updated product category and returns the updated data.

        Rules:
        - Only provided fields are updated (full update behavior, not partial patch).
        - If the category does not exist, a 404 error is raised.

        Parameters:
        - product_category_id (int): Unique identifier of the product category.

        Request Body:
        - Fields defined in ProductCategoryInputModelSerializer.

        Response:
        - 201 Created: Returns the updated product category.
        - 400 Bad Request: If validation fails.
        - 404 Not Found: If the category does not exist.

        Notes:
        - This endpoint performs a full update (PUT behavior).
        """,
    )
    def put(self, request: Request, product_category_id: int) -> Response:
        serializer = ProductCategoryInputModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_category = ProductCategory.objects.filter(
            id=product_category_id
        ).first()
        if not product_category:
            raise NotFound("your category does not found !")

        validated_data = serializer.validated_data

        for key, value in validated_data.items():
            setattr(ProductCategory, key, value)

        product_category.save(update_fields=validated_data.keys())

        return Response(
            data=ProductCategoryOutputSerializer(instance=product_category).data,
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        request=ProductCategoryInputModelSerializer,
        responses={
            "200": ProductCategoryOutputSerializer,
            "400": ProductCategoryInputModelSerializer,
            "404": "Not Found",
        },
        summary="Partially update a product category",
        description="""
        Partially updates an existing product category by its ID.

        Main behavior:
        - Validates incoming request data.
        - Retrieves the product category using product_category_id.
        - Updates only the fields provided in the request body.
        - Saves and returns the updated category.

        Rules:
        - Only provided fields are updated (partial update behavior).
        - If the category does not exist, a 404 error is raised.

        Parameters:
        - product_category_id (int): Unique identifier of the product category.

        Request Body:
        - Only the fields included in ProductCategoryInputModelSerializer are updated.

        Response:
        - 200 OK: Returns the updated product category.
        - 400 Bad Request: If validation fails.
        - 404 Not Found: If the category does not exist.

        Notes:
        - This is a PATCH (partial update) endpoint.
        """,
    )
    def patch(self, request: Request, product_category_id: int) -> Response:
        serializer = ProductCategoryInputModelSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        product_category = ProductCategory.objects.filter(
            id=product_category_id
        ).first()
        if not product_category:
            raise NotFound("your category does not found !")

        validated_data = serializer.validated_data

        for key, value in validated_data.items():
            setattr(ProductCategory, key, value)

        product_category.save(update_fields=validated_data.keys())

        return Response(
            data=ProductCategoryOutputSerializer(instance=product_category).data,
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        request=None,
        responses={
            "204": "No Content",
            "404": "Not Found",
        },
        summary="Delete a product category",
        description="""
        Deletes an existing product category by its ID.

        Main behavior:
        - Retrieves the product category using product_category_id.
        - Deletes the category from the database.
        - Returns a 204 No Content response on success.

        Rules:
        - If the category does not exist, a 404 error is raised.

        Parameters:
        - product_category_id (int): Unique identifier of the product category to delete.

        Response:
        - 204 No Content: Successfully deleted the product category.
        - 404 Not Found: If the category does not exist.

        Notes:
        - This operation is irreversible.
        - The endpoint does not return any body content on success.
        """,
    )
    def delete(self, request: Request, product_category_id: int) -> Response:
        product_category = ProductCategory.objects.get(id=product_category_id)

        product_category.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductTagListCreatedAPIView(APIView):
    def get(self, request: Request) -> Response:
        tags = ProductsTags.objects.all()

        return Response(
            data=ProductTagOutputModelSerializer(instance=tags, many=True).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request: Request) -> Response:
        serializer = ProductTagInputModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        tag = ProductsTags.objects.create(**serializer.validated_data)

        return Response(
            data=ProductTagOutputModelSerializer(instance=tag).data,
            status=status.HTTP_201_CREATED,
        )


class ProductTagRetrieveUpdateDestroyAPIView(APIView):
    def get(self, request: Request, product_tag_id: int) -> Response:
        tags = ProductsTags.objects.filter(product_tag_id=id).first()

        if not tags:
            raise NotFound("Tags not found !")

        return Response(
            data=ProductTagOutputModelSerializer(instance=tags).data,
            status=status.HTTP_200_OK,
        )

    def put(self, request: Request, product_tag_id: int) -> Response:
        serializer = ProductTagInputModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_tag = ProductsTags.objects.filter(product_tag_id=id).first()

        if not product_tag:
            raise NotFound("Product tag not found !")

        validated_data = serializer.validated_data

        for key, value in validated_data.items():
            setattr(ProductsTags, key ,value)

        product_tag.save(update_fields=validated_data.key())

        return Response(
            data=ProductTagOutputModelSerializer(instance=product_tag).data,
            status=status.HTTP_201_CREATED
        )

    def patch(self, request: Request, product_tag_id: int) -> Response:
        serializer = ProductTagInputModelSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        product_tag = ProductsTags.objects.filter(product_tag_id=id).first()

        if not product_tag:
            raise NotFound("Product tag not found !")

        validated_data = serializer.validated_data

        for key, value in validated_data.items():
            setattr(ProductsTags, key ,value)

        product_tag.save(update_fields=validated_data.key())

        return Response(
            data=ProductTagOutputModelSerializer(instance=product_tag).data,
            status=status.HTTP_201_CREATED
        )

    def delete(self, request: Request, product_tag_id: int) -> Response:
        product_tag_name = ProductsTags.objects.get(product_tag_id=id)

        if not product_tag_name:
            raise NotFound("Product tag not found !")

        product_tag_name.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )

