import time
import gc
import ujson as json
import uasyncio as asyncio

import machine
import onewire
import ds18x20

from pepeunit_micropython_client.client import PepeunitClient
from pepeunit_micropython_client.enums import SearchTopicType, SearchScope

last_regulatory_time = 0
last_output_send_time = 0
last_fan_duty = 0
last_current_temp = 0.0
manual_override_until = 0
ds_sensor = None
rom = None
pwm = None


def init_sensor(client):
    global ds_sensor, rom
    ds_sensor = ds18x20.DS18X20(onewire.OneWire(machine.Pin(int(client.settings.PIN_DS18B20))))
    roms = ds_sensor.scan()
    if not roms:
        client.logger.critical('DS18B20 not found on the bus')
        raise RuntimeError('DS18B20 not found on the bus')
    rom = roms[0]


def init_pwm(client):
    global pwm
    pwm = machine.PWM(
        machine.Pin(int(client.settings.PIN_FAN), machine.Pin.OUT),
        freq=client.settings.PIN_FAN_PWM_FREQUENCY,
        duty_u16=client.settings.REGULATOR_DUTY_MIN
    )


def convert_temp_to_duty(client, x) -> int:
    temp_min = client.settings.REGULATOR_TEMP_MIN
    temp_max = client.settings.REGULATOR_TEMP_MAX
    duty_min = client.settings.REGULATOR_DUTY_MIN
    duty_max = client.settings.REGULATOR_DUTY_MAX

    if x < temp_min:
        return duty_min

    if x > temp_max:
        return duty_max

    y = ((x - temp_min) * (duty_max - duty_min)) / (temp_max - temp_min) + duty_min
    return int(round(y))


async def input_handler(client: PepeunitClient, msg):
    global pwm, last_fan_duty, manual_override_until

    parts = msg.topic.split('/')

    if len(parts) == 3:
        topic_name = await client.schema.find_topic_by_unit_node(
            parts[1],
            SearchTopicType.UNIT_NODE_UUID,
            SearchScope.INPUT
        )

        if topic_name == 'set_fan_state/pepeunit':
            new_state = json.loads(msg.payload)

            client.logger.debug(f'Get command: {str(new_state)}')

            duty = new_state['duty']
            sleep_sec = new_state['sleep']

            try:
                pwm.duty_u16(duty)
                last_fan_duty = duty
                manual_override_until = client.time_manager.get_epoch_ms() + sleep_sec * 1000
            except Exception as e:
                client.logger.error('Error setting fan duty: ' + str(e))

            await asyncio.sleep(sleep_sec)


async def output_handler(client: PepeunitClient):
    global last_regulatory_time
    global last_output_send_time
    global last_fan_duty
    global last_current_temp
    global manual_override_until

    current_time = client.time_manager.get_epoch_ms()
    in_manual_override = manual_override_until > 0 and current_time < manual_override_until

    if not in_manual_override and (current_time - last_regulatory_time) >= client.settings.REGULATOR_OPERATING_RANGE:
        gc.collect()
        try:
            ds_sensor.convert_temp()
            last_current_temp = ds_sensor.read_temp(rom)

            last_fan_duty = convert_temp_to_duty(client, last_current_temp)
            pwm.duty_u16(last_fan_duty)
        except Exception as e:
            client.logger.error('Error regulatory: ' + str(e))

        last_regulatory_time = current_time

    if (current_time - last_output_send_time) >= client.settings.PUBLISH_SEND_INTERVAL:
        await client.publish_to_topics('current_fan_speed_percentage/pepeunit', str(last_fan_duty))
        await client.publish_to_topics('current_temp/pepeunit', str(last_current_temp))

        client.logger.debug(f'temp: {str(last_current_temp)} duty: {str(last_fan_duty)}')

        last_output_send_time = current_time


async def main_async(client: PepeunitClient):
    client.set_mqtt_input_handler(input_handler)
    client.set_output_handler(output_handler)
    client.subscribe_all_schema_topics()

    init_sensor(client)
    init_pwm(client)

    await client.run_main_cycle()


if __name__ == '__main__':
    try:
        asyncio.run(main_async(client))
    except KeyboardInterrupt:
        raise
    except Exception as e:
        if pwm is not None:
            pwm.duty_u16(0)
        client.logger.critical(f"Error with reset: {str(e)}", file_only=True)
        client.restart_device()
