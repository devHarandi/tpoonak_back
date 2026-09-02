# ---- تصویر بک‌اند جنگو ----
# پایتون ۳.۱۰ چون venv پروژه و pyc های سرور روی همین نسخه ساخته شده‌اند.
FROM python:3.10-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DJANGO_SETTINGS_MODULE=config.settings.base

# libpq برای psycopg2، netcat برای انتظار تا بالا آمدن دیتابیس
RUN apt-get update \
 && apt-get install -y --no-install-recommends libpq5 netcat-openbsd tzdata curl \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# لایه‌ی وابستگی‌ها جدا از کد تا کش داکر با هر تغییر کد باطل نشود
COPY delivery_system/requirements/ /app/requirements/
RUN pip install --upgrade pip && pip install -r /app/requirements/production.txt

COPY delivery_system/ /app/

# اجرای بدون root
RUN adduser --system --group --no-create-home app \
 && mkdir -p /app/config/media /app/staticfiles \
 && chown -R app:app /app

COPY deploy/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

USER app
EXPOSE 8000

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--threads", "2", \
     "--timeout", "60", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
