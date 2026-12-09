from enum import StrEnum
from app.enums import Role

WS_TIMEOUT = 5  # the websocket polling rate in seconds


# TODO(bader):I want two kinds of DIRS constants, the one used with url_for inside Jinja2Templates, and the one used actually by the server to write and read files.
# TODO(bader): future: migrate to Path instead of str for file paths
class DIRS(StrEnum):
    # users
    DEFAULT_USER_IMAGE = "app/static/images/default/user.svg"
    DEFAULT_USER_IMAGE_FOLDER = "app/static/images/users"
    # users: for url_static
    DEFAULT_USER_IMAGE_URL = "images/default/user.svg"
    DEFAULT_USER_IMAGE_FOLDER_URL = "images/users"

    # devices
    DEFAULT_DEVICE_IMAGE = "app/static/images/default/device.png"
    DEFAULT_DEVICE_IMAGE_FOLDER = "app/static/images/devices"
    # devices: for url_static:
    DEFAULT_DEVICE_IMAGE_URL = "images/default/device.png"
    DEFAULT_DEVICE_IMAGE_FOLDER_URL = "images/devices"


ROLE_EMOJIS: dict[Role, str] = {
    Role.TECHNICIAN: "⚙",
    Role.ENGINEER: "⚙",
    Role.SUPERVISOR: "👁",
    Role.OPERATOR: "🖐",
    Role.INTERN: "👶",
    Role.ADMIN: "👨‍⚖️",
}
