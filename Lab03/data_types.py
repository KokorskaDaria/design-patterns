from abc import ABC, abstractmethod
from datetime import date


class DataType(ABC):
    """Base class for types accepted by a column."""

    @abstractmethod
    def validate(self, value):
        raise NotImplementedError


class IntegerType(DataType):
    def validate(self, value):
        return type(value) is int


class StringType(DataType):
    def __init__(self, max_length=None):
        self.max_length = max_length

    def validate(self, value):
        return isinstance(value, str) and (
            self.max_length is None or len(value) <= self.max_length
        )


class BooleanType(DataType):
    def validate(self, value):
        return type(value) is bool


class DateType(DataType):
    def validate(self, value):
        return type(value) is date
