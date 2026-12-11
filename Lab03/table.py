from types import MappingProxyType

from models import Row


class Table:
    """In-memory table with validated, atomic row changes."""

    def __init__(self, name, columns):
        columns = tuple(columns)
        self.name = name
        self.columns = MappingProxyType({column.name: column for column in columns})
        if len(columns) != len(self.columns) or not columns:
            raise ValueError("Таблиця має містити колонки з унікальними назвами")
        self._primary_key = tuple(column.name for column in columns if column.primary_key)
        self._rows = {}
        self._next_id = 1
        self._database = None

    @property
    def rows(self):
        return tuple(self._rows.values())

    def __iter__(self):
        return iter(self._rows.values())

    def _check_columns(self, data):
        unknown = data.keys() - self.columns.keys()
        if unknown:
            raise ValueError(f"Невідомі колонки: {', '.join(sorted(unknown))}")

    def _make_row(self, data, row_id):
        self._check_columns(data)
        values = {}
        for name, column in self.columns.items():
            value = data.get(name)
            if not column.validate(value):
                raise ValueError(f"Недопустиме значення для {name}: {value!r}")
            values[name] = value
        return Row(values, row_id)

    def _commit_rows(self, rows):
        if self._primary_key:
            keys = set()
            for row in rows.values():
                key = tuple(row[column] for column in self._primary_key)
                if key in keys:
                    raise ValueError(f"Дубль первинного ключа: {key!r}")
                keys.add(key)
        if self._database is not None:
            self._database.validate_references(self, rows.values())
        elif rows and any(column.foreign_key for column in self.columns.values()):
            raise ValueError("Зареєструй таблицю в базі перед додаванням рядків із FK")
        self._rows = rows

    def insert(self, row_data):
        row = self._make_row(row_data, self._next_id)
        self._commit_rows({**self._rows, row.id: row})
        self._next_id += 1
        return row

    def read(self, row_id):
        return self._rows[row_id]

    def update(self, row_id, changes):
        current = self.read(row_id)
        row = self._make_row({**current, **changes}, row_id)
        self._commit_rows({**self._rows, row_id: row})
        return row

    def delete(self, row_id):
        rows = self._rows.copy()
        deleted = rows.pop(row_id)
        self._commit_rows(rows)
        return deleted
