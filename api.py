import enum
import logging

logger = logging.getLogger("temperature-control")
logger.setLevel(logging.INFO)


class Zone(enum.Enum):
    LIVING_ROOM = "living_room"
    BEDROOM = "bedroom"
    KITCHEN = "kitchen"
    BATHROOM = "bathroom"
    OFFICE = "office"


TEMPERATURES = {
    Zone.LIVING_ROOM: 22,
    Zone.BEDROOM: 20,
    Zone.KITCHEN: 24,
    Zone.BATHROOM: 23,
    Zone.OFFICE: 21,
}