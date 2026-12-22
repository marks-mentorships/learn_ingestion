## Hint 1

The keys of a dict work like a set: `row.keys() - expected.keys()`.

## Hint 2

`sorted(...)` turns the set into a list in a fixed order. For types use `isinstance(value, kind)`, and skip values that are None.

## Hint 3

`added` is `sorted(row.keys() - expected.keys())`, and `missing` is the same the other way round. For `changed`:

```python
"changed": sorted(
    name for name, kind in expected.items()
    if row.get(name) is not None and not isinstance(row[name], kind)
)
```
