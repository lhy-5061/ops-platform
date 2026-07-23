import os


class Config:
    APP_NAME = os.getenv("APP_NAME", "ops-platform-api")
    APP_VERSION = os.getenv("APP_VERSION", "0.1.0")
