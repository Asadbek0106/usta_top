# Django ishga tushganda Celery ilovasi ham yuklanadi: shunda @shared_task bilan yozilgan
# vazifalar shu ilovaga bog'lanadi va .delay() to'g'ri broker'ga yuboradi.
from .celery import app as celery_app

__all__ = ('celery_app',)
