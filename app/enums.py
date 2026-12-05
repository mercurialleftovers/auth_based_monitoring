from enum import StrEnum

"""
for near-future role-base authorization:
    Role enums must reflect a hierarchy and thus must be of type int, so that you can do things such as:
    if user.role > Role.TECHNICIAN:
        session.delete(devce)

    # for the front end, you can do:
    <select>
        <option value="{{Role.TECHNICIAN}}">{{str(Role.TECHNICIAN)}}</option>
    </select>
"""


class DeviceType(StrEnum):
    MOTOR = "MOTOR"
    AGITATOR = "AGITATOR"
    SURPRESSOR = "SURPRESSOR"
    COMPRESSOR = "COMPRESSOR"
    PUMP = "PUMP"


class Department(StrEnum):
    REACTIF = "REACTIF"
    COAGULATION = "COAGULATION"
    DECANTATION = "DECANTATION"
    BIOFOR = "BIOFOR"
    CHARBON_ACTIF = "CHARBON_ACTIF"
    OZONATION = "OZONATION"
    SURPRESSEURS = "SURPRESSEURS"
    PUMPS = "PUMPS"


class SensorType(StrEnum):
    THERMAL = "THERMAL"
    VIBRATION = "VIBRATION"


class Role(StrEnum):
    # TODO(bader): turn to int based, and look up how to get entry name as str for <select><option>stuff
    TECHNICIAN = "TECHNICIAN"
    ENGINEER = "ENGINEER"
    OPERATOR = "OPERATOR"
    INTERN = "INTERN"
    SUPERVISOR = "SUPERVISOR"
    ADMIN = "ADMIN"


class EventType(StrEnum):
    OVERHEAT = "OVERHEAT"
    VIBRATION = "VIBRATION"
    USER_LOGIN = "USER_LOGIN"
    USER_REGISTERED = "USER_REGISTERED"
    DEVICE_CONNECTED = "DEVICE_CONNECTED"
    DEVICE_REGISTERED = "DEVICE_REGISTERED"
