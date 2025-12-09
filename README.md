# Fan Regulator ds18b20

Parameter | Implementation
-- | --
Description | Регулирует обороты вентилятора в зависимости от температуры. Публикует текущую температуру и скважность. Позволяет включить вентилятор на `N` секунд по команде
Lang | `Micropython`
Hardware | `esp32`, `ds18b20`, `4pin fan`, `резистор 4.7кОм`, `wires`
Firmware | [ESP32_GENERIC-v1.26.1-PEPEUNIT-v1.0.0.bin](https://git.pepemoss.com/pepe/pepeunit/libs/pepeunit_micropython_client/-/package_files/52/download)
Stack | `pepeunit_micropython_client`
Version | 1.0.0
License | AGPL v3 License
Authors | Ivan Serebrennikov <admin@silberworks.com>

## Schema

<div align="center"><img align="center" src="https://i.ibb.co/QQJ6h70/schema-fan-4pin-unit.png"></div>

## Files

1. [Документация `4Pin` вентилятора](https://www.delta-fan.com/products/ffb1212eh.html)

## Physical IO

- `client.settings.PWM_FAN_PIN` - Управление скважностью для работы Вентилятора
- `client.settings.DS18B20_PIN_NUM` - Цифровое значение температуры от датчика `ds18b20`

## Env variable assignment

1. `WIFI_SSID` - Имя сети WiFi
2. `WIFI_PASS` - Пароль от сети WiFi
3. `PWM_FAN_PIN` - Номер `Pin` отвечающий за управляющее воздействие на Вентилятор
4. `DS18B20_PIN_NUM` - Номер `Pin` отвечающий за получение данных от датчика `ds18b20`
5. `REGULATOR_OPERATING_RANGE` - Частота работы регулятора в миллисекундах
6. `PUBLISH_SEND_INTERVAL` - Частота публикации данных в `current_fan_speed_percentage/pepeunit` и `current_temp/pepeunit` в секундах
7. `DUTY_MIN` - Минимальная скважность `PWM 16bit`, которую можно установить
8. `DUTY_MAX` - Максимальная скважность `PWM 16bit`, которую можно установить
9. `TEMP_MIN` - Температура в градусах цельсия, ниже которой скважность будет `DUTY_MIN`
10. `TEMP_MAX` - Температура в градусах цельсия, выше которой скважность будет соответствовать `DUTY_MAX`

## Assignment of Device Topics

- `set_fan_state/pepeunit` - Принимает в качестве значения `json` - `{"sleep": 15, "duty": 65535}`, где `sleep` сообщаяет в течении скольки секунд вентилятор будут включен со скважностью `duty`
- `current_fan_speed_percentage/pepeunit` - Текущее значение скважности в текстовом формате - `8192`
- `current_temp/pepeunit` - Текущая температура в текстовом формате - `27.5`

## Work algorithm

1. Подключение к `WiFi`
2. Инициализация клиета `pepeunit_micropython_client`
3. Инициализация датчика `ds18b20` и `PWM`
4. Запуск основного цикла
5. Каждые `PUBLISH_SEND_INTERVAL` секунд публикуются сообщения в `current_fan_speed_percentage/pepeunit` и `current_temp/pepeunit`
6. Каждые `REGULATOR_OPERATING_RANGE` миллисекунд регулятор линейно преобразует температуру в скважность, по алгоритму из функции `main.py` `def convert_temp_to_duty`. Вычисленное значение устанавливается для Вентилятора как целевое
7. При получении команды из `set_fan_state/pepeunit`, скважность `duty` устанавливается как целевая для Вентилятора и устройство засыпает на `sleep` секунд

## Installation

1. Установите образ `Micropython` указанный в `firmware` на `esp32`, как это сделано в [руководстве](https://micropython.org/download/ESP32_GENERIC/)
2. Создайте `Unit` в `Pepeunit`
3. Установите переменные окружения в `Pepeunit`
4. Скачайте архив c программой из `Pepeunit`
5. Распакуйте архив в дирректорию
6. Загрузите файлы из дирреткории на физическое устройство, например командой: `ampy -p /dev/ttyUSB0 -b 115200 put ./ .`
7. Запустить устройство нажатием кнопки `reset`
