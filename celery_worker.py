from app.tasks import celery, flask_app

# This file is the entry point for Celery worker
# Usage: celery -A celery_worker worker --loglevel=info

if __name__ == '__main__':
    with flask_app.app_context():
        celery.start()
