from rest_framework import viewsets, permissions
from .models import Team
from .serializers import TeamSerializer
from apps.users.permissions import IsCompanyAdminOrReadOnly

class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [permissions.IsAuthenticated, IsCompanyAdminOrReadOnly]
