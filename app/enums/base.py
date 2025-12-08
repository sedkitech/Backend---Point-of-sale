from enum import Enum


class OurBaseEnum(Enum):

    @classmethod
    def get_possible_values(cls):
        return [val.value for val in cls]

    @classmethod
    def is_valid_enum_value(cls, input_value):
        for val in cls:
            if val.value.upper() == input_value.strip().upper():
                return val
        return None
