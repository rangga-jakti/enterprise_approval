import os
from celery import Celery
from app import create_app

flask_app = create_app(os.environ.get("FLASK_ENV", "development"))


def make_celery(app):
    celery = Celery(app.name)
    celery.conf.broker_url = app.config["CELERY_BROKER_URL"]
    celery.conf.result_backend = app.config["CELERY_RESULT_BACKEND"]

    # Task akan berjalan dalam Flask app context
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery


celery = make_celery(flask_app)
