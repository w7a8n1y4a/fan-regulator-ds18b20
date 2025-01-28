# Wifi 4pin PWM вентилятор

## Description
- Регулирует обороты вентилятора в зависимости от температуры, чем больше температура тем больше обороты.
- Публикует текущую температуру и скважность.
- Позволяет включить вентилятор на `N` секунд по команде.

## Software platform
- [Micropython v1.24.1](https://micropython.org/download/ESP32_GENERIC/)

## Firmware format
Интерпритируемый

## Hardware platform
- `esp32` (требуется >= `1МБ` `flash` памяти)

## Required physical components
- микроконтроллер `esp32`
- `PWM` `4pin` вентилятор, например `FFB1212EH`
- датчик температуры `DS18B20`
- `1х` резистор `4.7кОм`
- провода

## Operating Scheme
![img](https://i.ibb.co/QQJ6h70/schema-fan-4pin-unit.png)

## Physical IO
- `machine.Pin(0)` настроен на отдачу `PWM` сигнала c частотой `10000Гц` и разрешением `16бит`
- `machine.Pin(4)` настроен на получение цифрового значения температуры от датчика `DS18B20`
 
## env_example.json

```json
{   
    "PEPEUNIT_URL": "unit.example.com",
    "PEPEUNIT_APP_PREFIX": "/pepeunit",
    "PEPEUNIT_API_ACTUAL_PREFIX": "/api/v1",
    "HTTP_TYPE": "https",
    "MQTT_URL": "emqx.example.com",
    "MQTT_PORT": 1883,
    "PEPEUNIT_TOKEN": "jwt_token",
    "SYNC_ENCRYPT_KEY": "32_bit_encrypt_key",
    "SECRET_KEY": "32_bit_secret_key",
    "PING_INTERVAL": 30,
    "STATE_SEND_INTERVAL": 300,
    "WIFI_SSID": "My_Perfect_Wifi_SSID",
    "WIFI_PASS": "Strong_Password",
    "PUBLISH_SEND_INTERVAL": 1,
    "TEMP_MIN": 30,
    "TEMP_MAX": 60,
    "DUTY_MIN": 8192,
    "DUTY_MAX": 65535
}
```

### Env variable assignment
1. `WIFI_SSID` - имя сети `WiFi` в которой будет работать устройство
1. `WIFI_PASS` - пароль от сети `WiFI` в которой будет работать устройство
1. `PUBLISH_SEND_INTERVAL` - частота публикации данных в `current_fan_speed_percentage/pepeunit` и `current_temp/pepeunit` указывать нужно в секундах
1. `DUTY_MIN` - минимальная скважность `PWM 16bit`, которую можно установить 
1. `DUTY_MAX` - максимальная скважность `PWM 16bit`, которую можно установить 
1. `TEMP_MIN` - температура в градусах цельсия, ниже которой скважность будет `DUTY_MIN`
1. `TEMP_MAX` - температура в градусах цельсия, выше которой скважность будет соответствовать `DUTY_MAX`

## schema_example.json

```json
{
    "input_base_topic": [
        "update/pepeunit",
        "schema_update/pepeunit"
    ],
    "output_base_topic": [
        "state/pepeunit"
    ],
    "input_topic": [
        "set_fan_state/pepeunit"
    ],
    "output_topic": [
        "current_fan_speed_percentage/pepeunit",
        "current_temp/pepeunit"
    ]
}
```

### Assignment of Device Topics
- `input` `set_fan_state/pepeunit` - принимает в качестве значения `json` - `{"sleep": 15, "duty": 65535}`, где `sleep` сообщаяет в течении скольки секунд вентилятор будут включен со скважностью `duty`
- `output` `current_fan_speed_percentage/pepeunit` - текущее значение скважности в текстовом формате - `8192`
- `output` `current_temp/pepeunit` - текущая температура в текстовом формате - `27.5`

## Work algorithm
Алгоритм работы с момента нажатия кнопки включения:
1. Подключение к `WiFI`
1. Инициализация датчика `DS18B20`
1. Подключение к `MQTT Брокеру`
1. Каждые `PUBLISH_SEND_INTERVAL` секунд публикуются сообщения в `current_fan_speed_percentage/pepeunit` и `current_temp/pepeunit`
1. Каждую секунду температура линейно преобразуется в скважность выхода, по следующему алгоритму:
    ```python
        def convert_temp_to_duty(x) -> int:
        temp_min = settings.TEMP_MIN
        temp_max = settings.TEMP_MAX
        duty_min = settings.DUTY_MIN
        duty_max = settings.DUTY_MAX
        
        if x < temp_min:
            return 8192
        
        if x > temp_max:
            return 65532
        
        y = ((x - temp_min) * (duty_max - duty_min)) / (temp_max - temp_min) + duty_min
        return int(round(y))
    ```

Алгоритм работы в момент получения сообщения из `set_fan_state/pepeunit`
1. Устройство получает сообщение формата `{"sleep": 15, "duty": 65535}`
1. Устанавливается скважность равная `duty`
1. Устойство засыпает на `sleep` секунд