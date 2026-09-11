# Fan Regulator ds18b20

Parameter | Implementation
-- | --
Description | Регулирует обороты вентилятора в зависимости от температуры. Публикует текущую температуру и `16bit` скважность. Позволяет включить вентилятор на `N` секунд по команде с любой скважностью
Lang | `Micropython`
Hardware | `esp32`, `esp32c3`, `esp32s3`, `ds18b20`, `4pin fan`, `резистор 4.7кОм`, `wires`
Firmware | [RELEASE-1.3.0](https://git.pepemoss.com/pepe/pepeunit/libs/pepeunit_micropython_client/-/releases/1.3.0)
Stack | `pepeunit_micropython_client`
Version | 1.3.0
License | AGPL v3 License
Authors | Ivan Serebrennikov <admin@silberworks.com>

## Schema

<div align="center"><img align="center" src="https://minio.pepemoss.com/public-data/schema/schema_fan_4pin_unit.png"></div>

## Files

1. [Документация `4Pin PWM` вентилятора Delta](https://www.delta-fan.com/products/ffb1212eh.html)
2. [Документация `4Pin PWM` вентилятора Noctua](https://www.noctua.at/en/products/nf-f12-industrialppc-3000-pwm/specifications)

## Physical IO

Key | Description
-- | --
`client.settings.PIN_FAN` | Управление скважностью для работы Вентилятора
`client.settings.PIN_DS18B20` | Цифровое значение температуры от датчика `ds18b20`

## Env variable assignment

Variable | Description
-- | --
`PIN_FAN` | Номер `Pin` отвечающий за управляющее воздействие на Вентилятор
`PIN_FAN_PWM_FREQUENCY` | Частота `PWM` сигнала в герцах
`PIN_DS18B20` | Номер `Pin` отвечающий за получение данных от датчика `ds18b20`
`REGULATOR_OPERATING_RANGE` | Частота работы регулятора в миллисекундах
`REGULATOR_DUTY_MIN` | Минимальная скважность `PWM 16bit`, которую может установить регулятор
`REGULATOR_DUTY_MAX` | Максимальная скважность `PWM 16bit`, которую может установить регулятор
`REGULATOR_TEMP_MIN` | Температура в градусах цельсия, ниже которой скважность будет `REGULATOR_DUTY_MIN`
`REGULATOR_TEMP_MAX` | Температура в градусах цельсия, выше которой скважность будет соответствовать `REGULATOR_DUTY_MAX`
`PUBLISH_SEND_INTERVAL` | Частота публикации данных в `current_fan_speed_percentage/pepeunit` и `current_temp/pepeunit` в миллисекундах
`PUC_WIFI_SSID` | Имя сети `WiFi`
`PUC_WIFI_PASS` | Пароль от сети `WiFi`

## Assignment of Device Topics

Topic | Description
-- | --
`reset/pepeunit` | Базовая команда перезапуска устройства
`set_fan_state/pepeunit` | Принимает в качестве значения `json` - `{"sleep": 15, "duty": 65535}`, где `sleep` сообщаяет в течении скольки секунд вентилятор будут включен с `16 bit` скважностью `duty`
`current_fan_speed_percentage/pepeunit` | Текущее значение скважности в текстовом формате - `8192`
`current_temp/pepeunit` | Текущая температура в текстовом формате - `27.5`

## Work algorithm

1. Подключение к `WiFi`
2. Подключение к `MQTT` Брокеру
3. Инициализация датчика `ds18b20` и `PWM`
4. Запуск основного цикла
5. Каждые `PUBLISH_SEND_INTERVAL` миллисекунд публикуются сообщения в `current_fan_speed_percentage/pepeunit` и `current_temp/pepeunit`
6. Каждые `REGULATOR_OPERATING_RANGE` миллисекунд регулятор линейно преобразует температуру в скважность, по алгоритму из функции `main.py` `def convert_temp_to_duty`. Вычисленное значение устанавливается для Вентилятора как целевое
7. При получении команды из `set_fan_state/pepeunit`, скважность `duty` устанавливается как целевая для Вентилятора и устройство засыпает на `sleep` секунд, далее начинается цикл обычного регулирования
8. При получении команды из `reset/pepeunit` устройство перезапускается

## Installation

1. Установите образ `Micropython` указанный в `firmware` на `esp32`, как это сделано в [руководстве](https://micropython.org/download/ESP32_GENERIC/)
2. Создайте `Unit` в `Pepeunit`
3. Установите переменные окружения в `Pepeunit`
4. Скачайте архив c программой из `Pepeunit`
5. Распакуйте архив в директорию
6. Загрузите файлы из директории на физическое устройство, например командой: `ampy -p /dev/ttyUSB0 -b 115200 put ./ .`
7. Запустить устройство нажатием кнопки `reset`
