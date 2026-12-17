
# Quickstart

This guide walks you through your first tracked execution using maarg.

## 1. Import `track`

```python
from maarg import track
```

## 2. Track a function

Apply the `@track` decorator to any function you want to observe.

```python
@track
def calculate_total(price, quantity):
    return price * quantity

result = calculate_total(25, 4)
```

maarg automatically captures execution information, including:

- Function inputs
- Function output
- Execution duration
- Execution status
- Exceptions, when they occur

## 3. Track nested executions

maarg automatically establishes parent-child relationships when a tracked function calls another tracked function.

```python
@track
def calculate_total(price, quantity):
    subtotal = multiply(price, quantity)
    return add_tax(subtotal)

@track
def multiply(price, quantity):
    return price * quantity

@track
def add_tax(subtotal):
    return subtotal * 1.18

result = calculate_total(25, 4)
```

The executions of `multiply` and `add_tax` are associated with the parent execution of `calculate_total`.

## 4. Track asynchronous functions

maarg also supports asynchronous functions.

```python
import asyncio
from maarg import track

@track
async def fetch_data():
    await asyncio.sleep(1)
    return {"status": "success"}

async def main():
    result = await fetch_data()
    print(result)

asyncio.run(main())
```

The decorator tracks the awaited execution rather than merely recording coroutine creation.

## What's next?

Explore the [User Guide](../user-guide/tracking.md) to learn more about execution tracking and configuration.
