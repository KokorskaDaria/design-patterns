from models import Column
from table import Table


class TableBuilder:
    """Collects column definitions and constructs a table."""

    def __init__(self, name):
        self._name = name
        self._columns = []

    def add_column(
        self, name, data_type, *, nullable=True, primary_key=False, foreign_key=None
    ):
        self._columns.append(Column(name, data_type, nullable, primary_key, foreign_key))
        return self

    def build(self, db=None):
        table = Table(self._name, self._columns)
        if db is not None:
            db.validate_schema(table)
        return table


