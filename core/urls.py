from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('apps.companies.urls')),
    path('api/', include('apps.iot.urls')),
    path('api/', include('apps.tasks.urls')),
    path('api/', include('apps.routes.urls')),
    path('api/', include('apps.teams.urls')),
    path('api/', include('apps.notifications.urls')),
]

# GraphQL endpoint: register GraphQLView if graphene_django is available
try:
    from graphene_django.views import GraphQLView
    urlpatterns += [
        path('graphql/', GraphQLView.as_view(graphiql=True)),
    ]
except Exception:
    # graphene_django not installed or incompatible; skip GraphQL route
    pass

urlpatterns += [
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('service-worker.js', TemplateView.as_view(template_name='service-worker.js', content_type='application/javascript')),
    path('', TemplateView.as_view(template_name='index.html')),
]
