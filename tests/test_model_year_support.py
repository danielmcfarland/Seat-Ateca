"""Checks that model-year filters and metrics in the signalset stay as intended."""
import json
from pathlib import Path

SIGNALSET = Path(__file__).parent.parent / 'signalsets' / 'v3' / 'default.json'


def load_commands():
    with open(SIGNALSET) as f:
        return json.load(f)['commands']


def is_debug(command, year):
    """Whether the command runs only in debug mode for the given model year."""
    if command.get('dbg'):
        return True
    f = command.get('dbgfilter')
    if not f:
        return False
    return (('to' in f and year <= f['to'])
            or year in f.get('years', [])
            or ('from' in f and year >= f['from']))


def command_name(command):
    return f"{command['hdr']} {' '.join(f'{k} {v}' for k, v in command['cmd'].items())}"


def test_2018_runs_every_command_2017_runs():
    """A command enabled on 2017 is enabled on 2018, unless its filter lists 2018 by name."""
    missing = [
        command_name(c) for c in load_commands()
        if not is_debug(c, 2017) and is_debug(c, 2018)
        and 2018 not in c.get('dbgfilter', {}).get('years', [])
    ]
    assert not missing, f"Enabled on 2017 but debug-only on 2018: {missing}"


def test_2018_battery_voltage_from_2a07():
    """ATECA_BAT_V_2A07 runs on 2018 and is connected to the battery voltage metric."""
    matches = [
        (c, s) for c in load_commands() for s in c['signals']
        if s['id'] == 'ATECA_BAT_V_2A07'
    ]
    assert len(matches) == 1
    command, signal = matches[0]
    assert not is_debug(command, 2018)
    assert signal.get('suggestedMetric') == 'starterBatteryVoltage'
    assert signal['fmt']['unit'] == 'volts'
