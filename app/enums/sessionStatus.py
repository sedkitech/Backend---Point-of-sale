from .base import OurBaseEnum


class SessionStatus(OurBaseEnum):
    Opened = "Opened"
    Paused = "Paused"
    Continued = "Continued"
    Closed = "Closed"
