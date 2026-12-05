# ----------------------------------------------------------------------------
# FILE: relay_api/wsgi.py
# ----------------------------------------------------------------------------
"""Development entrypoint. For production use gunicorn:
    gunicorn --workers 1 --threads 4 --bind 0.0.0.0:5000 relay_api.wsgi:app
(one process only: multiple workers would fight over the single I2C bus)
"""
from relay_api import create_app

app = create_app()

if __name__ == "__main__":
    # threaded=True lets concurrent requests share one I2C bus via the lock.
    app.run(host="0.0.0.0", port=5000, threaded=True)
