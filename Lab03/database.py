from types import MappingProxyType


class Database:
    """Singleton that registers tables and checks foreign-key references."""

    _instance = None

    def __new__(cls, name="mydb"):
        if cls._instance is None:
            instance = super().__new__(cls)
            instance.name = name
            instance._tables = {}
            cls._instance = instance
        return cls._instance

    @property
    def tables(self):
        return MappingProxyType(self._tables)

    def validate_schema(self, table):
        for column in table.columns.values():
            if column.foreign_key is None:
                continue
            target_name, target_column = column.foreign_key
            target = self._tables.get(target_name)
            if target is None or target_column not in target.columns:
                raise ValueError(f"Ціль FK не існує: {target_name}.{target_column}")

    def create_table_with_builder(self, table):
        if table.name in self._tables:
            raise ValueError(f"Таблиця {table.name} уже існує")
        self.validate_schema(table)
        table._database = self
        self._tables[table.name] = table
        return table

    def get_table(self, name):
        return self._tables[name]

    def drop_table(self, name):
        table = self.get_table(name)
        for source in self._tables.values():
            for column in source.columns.values():
                if column.foreign_key and column.foreign_key[0] == name:
                    raise ValueError(f"На таблицю {name} посилається {source.name}")
        del self._tables[name]
        table._database = None

    def validate_references(self, changed_table, candidate_rows):
        rows_by_table = {
            table.name: candidate_rows if table is changed_table else table.rows
            for table in self._tables.values()
        }
        for table in self._tables.values():
            for column in table.columns.values():
                if column.foreign_key is None:
                    continue
                target_name, target_column = column.foreign_key
                targets = [row[target_column] for row in rows_by_table[target_name]]
                for row in rows_by_table[table.name]:
                    value = row[column.name]
                    if value is not None and value not in targets:
                        raise ValueError(
                            f"Порушено FK {table.name}.{column.name}: "
                            f"{value!r} відсутнє в {target_name}.{target_column}"
                        )
