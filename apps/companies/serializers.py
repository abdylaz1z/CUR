from rest_framework import serializers
from .models import Company, OrganizationUserProfile

class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = '__all__'

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationUserProfile
        fields = ('user', 'company', 'role')
