from rest_framework import viewsets, permissions, filters
from .models import Route
from .serializers import RouteSerializer
from django_filters.rest_framework import DjangoFilterBackend
from apps.users.permissions import IsCompanyAdminOrReadOnly

class RouteViewSet(viewsets.ModelViewSet):
    queryset = Route.objects.all()
    serializer_class = RouteSerializer
    permission_classes = [permissions.IsAuthenticated, IsCompanyAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['company']
    search_fields = ['name']
