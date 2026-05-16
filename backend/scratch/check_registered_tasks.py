
from app.worker import celery_app

print("Registered tasks:")
for task in celery_app.tasks:
    print(task)
