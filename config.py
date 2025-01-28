import json

class BaseConfig:
    """ Config variables """
    
    PEPEUNIT_URL = ''
    PEPEUNIT_APP_PREFIX = ''
    PEPEUNIT_API_ACTUAL_PREFIX = ''
    HTTP_TYPE = ''
    MQTT_URL = ''
    MQTT_PORT = 1883
    PEPEUNIT_TOKEN = ''
    SYNC_ENCRYPT_KEY = ''
    SECRET_KEY = ''
    PING_INTERVAL = 30
    STATE_SEND_INTERVAL = 300
    COMMIT_VERSION = ''
    WIFI_SSID = ''
    WIFI_PASS = ''
    PUBLISH_SEND_INTERVAL = 1
    TEMP_MIN = 30
    TEMP_MAX = 60
    DUTY_MIN = 8192
    DUTY_MAX = 65535

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

with open('env.json', 'r') as f:
    jsonenv = json.loads(f.read())

settings = BaseConfig(**jsonenv)
