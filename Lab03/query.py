import operator

from models import Row


class SimpleQuery:
    """Chainable filtering, sorting, projection and aggregation."""

    _operators = {
        "=": operator.eq,
        "!=": operator.ne,
        "<>": operator.ne,
        ">": operator.gt,
        ">=": operator.ge,
        "<": operator.lt,
        "<=": operator.le,
    }

    def __init__(self, table):
        self.table = table
        self.selected_columns = None
        self.filter_conditions = []
        self.sort_column = None
        self.sort_ascending = True

    def _check_column(self, column):
        if column not in self.table.columns:
            raise ValueError(f"Невідома колонка: {column}")

    def select(self, columns):
        columns = tuple(columns)
        for column in columns:
            self._check_column(column)
        self.selected_columns = columns
        return self

    def where(self, column, comparison, value):
        self._check_column(column)
        if comparison not in self._operators:
            raise ValueError(f"Невідомий оператор: {comparison}")
        self.filter_conditions.append((column, comparison, value))
        return self

    def order_by(self, column, ascending=True):
        self._check_column(column)
        self.sort_column = column
        self.sort_ascending = ascending
        return self

    def _matches(self, row):
        for column, comparison, expected in self.filter_conditions:
            actual = row[column]
            if comparison in ("<", "<=", ">", ">="):
                if actual is None or expected is None:
                    return False
            if not self._operators[comparison](actual, expected):
                return False
        return True

    def execute(self):
        rows = [row for row in self.table if self._matches(row)]
        if self.sort_column is not None:
            column = self.sort_column
            known = [row for row in rows if row[column] is not None]
            known.sort(key=lambda row: row[column], reverse=not self.sort_ascending)
            rows = known + [row for row in rows if row[column] is None]
        if self.selected_columns is not None:
            return [Row({name: row[name] for name in self.selected_columns}, row.id)
                    for row in rows]
        return rows

    def aggregate(self, function, column=None):
        function = function.upper()
        if function == "COUNT" and column is None:
            return sum(1 for row in self.table if self._matches(row))
        if function not in ("COUNT", "SUM", "AVG") or column is None:
            raise ValueError("Для SUM і AVG потрібно вказати колонку")
        self._check_column(column)
        values = [
            row[column] for row in self.table
            if row[column] is not None and self._matches(row)
        ]
        if function == "COUNT":
            return len(values)
        if any(type(value) not in (int, float) for value in values):
            raise ValueError("SUM і AVG приймають числові значення")
        if not values:
            return None
        total = sum(values)
        return total if function == "SUM" else total / len(values)


class JoinedTable:
    """Iterable inner join with qualified column names."""

    def __init__(self, left, right, left_column, right_column):
        if left_column not in left.columns or right_column not in right.columns:
            raise ValueError("Невідома колонка для INNER JOIN")
        self.left = left
        self.right = right
        self.left_column = left_column
        self.right_column = right_column
        self.name = f"{left.name}_{right.name}"
        self._left_alias = left.name
        self._right_alias = right.name if left.name != right.name else f"{right.name}_right"
        self.columns = {
            **{f"{self._left_alias}.{name}": column for name, column in left.columns.items()},
            **{f"{self._right_alias}.{name}": column for name, column in right.columns.items()},
        }

    def __iter__(self):
        row_id = 0
        for left_row in self.left:
            value = left_row[self.left_column]
            if value is None:
                continue
            for right_row in self.right:
                if value == right_row[self.right_column]:
                    data = {
                        **{f"{self._left_alias}.{name}": left_row[name] for name in left_row},
                        **{f"{self._right_alias}.{name}": right_row[name] for name in right_row},
                    }
                    row_id += 1
                    yield Row(data, row_id)
