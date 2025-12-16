# Логистический хаб — demo

Краткие инструкции для запуска локально (dev):

- Установите зависимости: pip install -r requirements.txt
- Создайте файл `.env` на основе примера (SECRET_KEY, DEBUG, DATABASE_URL)
- Запустите postgres и redis (docker-compose up -d)
- Выполните миграции: python manage.py migrate
- Создайте демо-данные: python manage.py shell -c "import scripts.seed_demo as s; s.run()"
- Запустите сервер: python manage.py runserver

JWT / WebSocket:
- Получить JWT: POST /api/token/ с JSON {"username": "admin", "password": "adminpass"} -> вернёт access token
- Подключиться к WebSocket с токеном: ws://localhost:8000/ws/iot/telemetry/?token=<ACCESS_TOKEN>&company=1
- Или запустить симулятор: python scripts/iot_simulator.py 1 (если запускаете локально, используйте токен-передачу вручную)

Email / SMTP:
- По умолчанию используется консольный backend (письма выводятся в stdout) — удобно для разработки.
- Для production задайте в `.env`:
	- EMAIL_HOST
	- EMAIL_PORT
	- EMAIL_HOST_USER
	- EMAIL_HOST_PASSWORD
	- EMAIL_USE_TLS (true/false)
	- DEFAULT_FROM_EMAIL

	WebPush (browser push):
	- Сгенерируйте VAPID-ключи (пример с pywebpush):
		```python
		from pywebpush import generate_vapid_key
		print(generate_vapid_key())
		```
	- Поместите `WEBPUSH_VAPID_PUBLIC` и `WEBPUSH_VAPID_PRIVATE` в `.env`.
	- Клиент (браузер) запросит разрешение и подпишется, затем API `/api/push-subscriptions/` сохранит подписку.

При создании `Notification` автоматически будет отправлено письмо пользователю, если у него задан адрес электронной почты.

Celery (background tasks):
- Для надежной отправки писем и фоновых задач используется Celery с Redis как брокером.
- Запуск локально (если установлены зависимости):
	- celery -A core worker -l info
	- celery -A core beat -l info
- В docker-compose добавлены сервисы `worker` и `beat`. Запустите с:
	- docker-compose up -d --build

Для production рекомендую использовать Docker + Gunicorn + Nginx и подключить PostGIS для геоданных.
