import multiprocessing
import os

# Server socket
bind = "unix:/run/gunicorn/paykdev.sock"
backlog = 2048

# Worker processes — 4 as specified
workers = 4
worker_class = "sync"
worker_connections = 1000
timeout = 60
keepalive = 2

# Logging
accesslog = "/var/log/gunicorn/paykdev_access.log"
errorlog = "/var/log/gunicorn/paykdev_error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Process naming
proc_name = "paykdev"

# Server mechanics
daemon = False
pidfile = "/run/gunicorn/paykdev.pid"
user = "www-data"
group = "www-data"
umask = "0002"
