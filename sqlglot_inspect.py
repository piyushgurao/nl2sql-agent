import sqlglot
from sqlglot import exp
sql = "SELECT address,city,pincode FROM addresses WHERE state = 'Karnataka'; SELECT name , age FROM users WHERE age>20"

# tree = sqlglot.parse(sql, read="postgres")

# for table in tree.find_all(exp.Table):
    # print(table.name)

# print(tree)

# for column in tree.find_all(exp.Column):
#     print(column.name)
    
# _FORBIDDEN_NAMES = [
#     "Insert", "Update", "Delete", "Drop", "Create", "Alter", "AlterTable",
#     "Command", "Merge", "TruncateTable", "Into", "Lock", "Copy",
# ]

# FORBIDDEN_NODES = tuple(
#     getattr(exp, n) for n in _FORBIDDEN_NAMES if hasattr(exp, n)
# )

# for i in FORBIDDEN_NODES:
#     print(i)
tree = [s for s in sqlglot.parse(sql, read="postgres") if s is not None]
# print(len(tree))
# print(tree[0])
# print(tree[1])
for i in tree[0].walk():
    print(i)
