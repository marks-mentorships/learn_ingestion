## Hint 1

Never open the final path for writing. Open a file next to it.

## Hint 2

`path.with_name(path.name + ".tmp")` gives the temporary name. `path.parent.mkdir(parents=True, exist_ok=True)` makes the folder.

## Hint 3

```python
# inside the with block on the .tmp file
for row in rows:
    f.write(json.dumps(row, ensure_ascii=False) + "\n")
    count += 1

# after the with block has closed the file
os.replace(tmp, path)
```
