# Decide what may come in

Now An can see that the shape changed. Next she must decide what to do about it, and she should decide before the next surprise.

## A data contract

A **data contract** is a written rule about what must arrive:

- which fields
- which type each one has
- which ones must be filled
- what happens when a row breaks the rule

It can be a page that Tuan and An both agree on. It can also be code that checks each row.

## Four policies

| Policy | What it does | Cost |
| --- | --- | --- |
| **Evolve** | Accepts the change and adds it | Surprises get in |
| **Freeze** | Stops the whole load | No new data until someone fixes it |
| Drop the value | Keeps the row and leaves that value out | The value is lost |
| Drop the row | Leaves the row out | The row is lost, unless you keep it somewhere |

A usual choice for raw tables: new columns evolve, because an extra column rarely breaks a query. A wrong type either stops the load or goes to quarantine.

## Quarantine

**Quarantine** is a separate place for rows that break a rule. Each one is stored with a reason. The good rows still load.

![Twenty new rows reach a gate that asks whether amount is a number and listing_id is filled. Seventeen go to the bookings table. Three, highlighted, go to quarantine with their reasons.](../../images/stage6/contracts_and_quarantine/01_the_gate.png)

## Three rows at the gate

Run this in the course folder.

```bash
python - <<'EOF'
from source.api import load_day

rows = {row["id"]: row for row in load_day(4)}
for i in (575, 577, 583):
    row = rows[i]
    print(i, repr(row["amount"]), "listing_id =", row["listing_id"])
for text in ("2250000", "n/a"):
    try:
        print(int(text))
    except ValueError as error:
        print(error)
EOF
```

```text
575 '2250000' listing_id = 1
577 'n/a' listing_id = 6
583 450000 listing_id = None
2250000
invalid literal for int() with base 10: 'n/a'
```

- **575** has its amount as text. `int` reads it with no doubt about the meaning. Repair it and let it in.
- **577** has `n/a`. Nobody knows the amount. Set it aside.
- **583** has a good amount and no listing. `listing_id` must be filled, so set it aside. A load into `raw_bookings` would not complain about it.

Repair only what is certain. Do not turn `n/a` into 0. A 0 is a real number: it pulls down every average, and nobody can tell it from a free night.

## Count every row

Rows in must equal good plus bad. On day 4: 20 = 17 + 3. If the numbers do not add up, the gate dropped a row without saying so, and Linh's totals are short with no trace of why.

Someone must also look at the quarantine. Send the count to a person, ask Tuan about the cause, fix it, and load those rows again. A quarantine that nobody reads is a bin.

The gate only sorts rows. It does not fix the rename: a good row still says `night_count`, and `insert_bookings` does not read that name. You still need the steps from the last lesson.

## Common mistakes

- Replacing bad text with 0.
- Changing the dicts you were given. Build a new one with `{**row, "amount": amount}`. It copies the row and sets one value.
- Stopping at the first bad row, so the rows after it never load.
- Saving a bad row without the reason.

Press `n` and do the exercise.
