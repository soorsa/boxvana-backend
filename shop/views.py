from django.shortcuts import render
from rest_framework import viewsets, generics, status
from rest_framework.filters import OrderingFilter, SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import AllowAny, IsAuthenticated,IsAdminUser
from .serializers import *

# Create your views here.
class ProductApiSet(viewsets.ModelViewSet):
    # queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    lookup_field = "slug"
    filterset_fields = ["title", "category__slug", "price", "tag", "events"]
    search_fields = ["title", "description"]
    ordering_fields = ["title", "create_at", "price"]
    def get_queryset(self):
        user = self.request.user
        # Check if the user is authenticated and is staff (or a superuser)
        if user and user.is_authenticated and user.is_staff:
            return Product.objects.all()
        
        # Otherwise, only return active products for regular users or guests
        return Product.objects.filter(is_active=True)
    
    def get_permissions(self):
        if self.action in ["list", "retrieve",]:
            return [AllowAny()]
        return [IsAuthenticated(),IsAdminUser()]
    
class CategoryApiSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    lookup_field = "slug"
    filterset_fields = ["title"]
    # ordering_fields = ["created_at", "duration", "interest_rate"]
    def get_permissions(self):
        if self.action in ["list", "retrieve",]:
            return [AllowAny()]
        return [IsAuthenticated(),IsAdminUser()]
    
class EventApiSet(viewsets.ModelViewSet):
    queryset = Events.objects.all()
    serializer_class = EventSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    lookup_field = "slug"
    filterset_fields = ["title"]
    # ordering_fields = ["created_at", "duration", "interest_rate"]
    def get_permissions(self):
        if self.action in ["list", "retrieve",]:
            return [AllowAny()]
        return [IsAuthenticated(),IsAdminUser()]
    
class OrderApiSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    lookup_field = "id"
    # filterset_fields = [""]
    # ordering_fields = ["created_at", "duration", "interest_rate"]
    def get_permissions(self):
        if self.action in ["list", "retrieve",]:
            return [AllowAny()]
        return [IsAuthenticated(),IsAdminUser()]
    
class VendorApiSet(viewsets.ModelViewSet):
    queryset = Store.objects.all()
    serializer_class = StoreSerializers
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    lookup_field = "id"
    # filterset_fields = [""]
    # ordering_fields = ["created_at", "duration", "interest_rate"]
    def get_permissions(self):
        if self.action in ["list", "retrieve",]:
            return [AllowAny()]
        return [IsAuthenticated(),IsAdminUser()]
    
