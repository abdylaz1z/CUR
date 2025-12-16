import graphene
from graphene_django import DjangoObjectType
from apps.companies.models import Company
from apps.iot.models import IoTDevice

class CompanyType(DjangoObjectType):
    class Meta:
        model = Company
        fields = '__all__'

class IoTDeviceType(DjangoObjectType):
    class Meta:
        model = IoTDevice
        fields = '__all__'

class Query(graphene.ObjectType):
    companies = graphene.List(CompanyType)
    devices = graphene.List(IoTDeviceType)

    def resolve_companies(self, info):
        return Company.objects.all()

    def resolve_devices(self, info):
        return IoTDevice.objects.all()

class Mutation(graphene.ObjectType):
    pass

schema = graphene.Schema(query=Query, mutation=Mutation)
