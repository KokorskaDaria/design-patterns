from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from data_types import DataType


@dataclass(frozen=True)
class Column:
    name: str
    data_type: DataType
    nullable: bool = True
    primary_key: bool = False
    foreign_key: tuple[str, str] | None = None

    def validate(self, value):
        if value is None:
            return self.nullable and not self.primary_key
        return self.data_type.validate(value)


class Row(Mapping):
    """Read-only mapping with a table-local row ID."""

    def __init__(self, data, row_id=None):
        self._data = MappingProxyType(dict(data))
        self._id = row_id

    @property
    def id(self):
        return self._id

    def __getitem__(self, column):
        return self._data[column]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)
