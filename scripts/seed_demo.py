"""Запустить как: python manage.py runscript scripts.seed_demo (или python scripts/seed_demo.py с DJANGO_SETTINGS_MODULE)"""
import os
import django
import random
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE','core.settings')
django.setup()

from apps.users.models import User
from apps.companies.models import Company
from apps.iot.models import IoTDevice, Telemetry
from apps.routes.models import Route
from apps.teams.models import Team
from apps.tasks.models import Task

def run():
    print('Seeding demo data...')
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin','admin@example.com','adminpass')
        print('Created superuser admin')

    comp, _ = Company.objects.get_or_create(name='Demo Logistics', defaults={'description':'Demo company'})

    # create devices
    devices = []
    for i in range(3):
        dev, _ = IoTDevice.objects.get_or_create(identifier=f'DEV-{i+1}', defaults={'name':f'Device {i+1}', 'device_type':'gps','company':comp})
        devices.append(dev)
        # create telemetry
        for j in range(5):
            Telemetry.objects.create(device=dev, latitude=55.7 + random.random()*0.2, longitude=37.5 + random.random()*0.2, temperature=20+random.random()*5, humidity=40+random.random()*10)

    # teams
    team, _ = Team.objects.get_or_create(name='Student Team A')

    # tasks
    for t in range(5):
        Task.objects.create(title=f'Demo Task {t+1}', company=comp, status=random.choice(['pending','in_transit','delivered']))

    print('Done')

if __name__ == '__main__':
    run()
