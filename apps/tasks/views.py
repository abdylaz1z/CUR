from rest_framework import viewsets, permissions, filters
from .models import Task
from .serializers import TaskSerializer
from django_filters.rest_framework import DjangoFilterBackend
from apps.users.permissions import IsAssignedDriverOrCompanyAdmin

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all().select_related('company')
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsAssignedDriverOrCompanyAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status','company']
    search_fields = ['title','description']
