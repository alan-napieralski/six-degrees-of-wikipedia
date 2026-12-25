from typing import Any


def find_by_value(dictionary: dict[Any, Any], value):
    return next((key for key, v in dictionary.items() if v == value), None)
