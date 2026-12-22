def compare_shape(expected: dict[str, type], row: dict) -> dict[str, list[str]]:
    return {
        "added": sorted(row.keys() - expected.keys()),
        "missing": sorted(expected.keys() - row.keys()),
        "changed": sorted(
            name for name, kind in expected.items()
            if row.get(name) is not None and not isinstance(row[name], kind)
        ),
    }
