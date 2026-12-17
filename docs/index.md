
<p align="center">
  <img class="maarg-home-logo-light"
       src="assets/maarg_logo.svg"
       alt="maarg logo"
       width="220">
  <img class="maarg-home-logo-dark"
       src="assets/maarg_logo_dark.svg"
       alt="maarg logo"
       width="220">
</p>

# MAARG

## See what your Python application actually does

Lightweight execution tracking and observability for Python applications.

Capture inputs, outputs, execution time, failures, and nested runs with a simple decorator.

[Get Started](getting-started/installation.md){ .md-button .md-button--primary }
[View on GitHub](https://github.com/Moazzam-Matin/maarg){ .md-button }

---

## Understand your application's execution

When applications grow, understanding what happens inside individual function calls becomes harder.

maarg gives you visibility into execution without requiring you to manually instrument every function.

### Automatic execution tracking

Track function inputs, outputs, execution time, and failures using a simple decorator.

### Async and nested execution

Follow asynchronous function calls and understand how nested executions relate to one another.

### Local-first storage

Store execution records in SQLite without requiring an external database or observability service.

---

## Get started in minutes

Install maarg:

```bash
pip install maarg
```

Track a function:

```python
from maarg import track

@track
def process_data(value):
    return value * 2

result = process_data(10)
```

That's it. maarg captures the execution automatically.

---

## Built for Python developers

maarg is designed to provide useful execution visibility while keeping your application code simple.

- Minimal setup
- No mandatory runtime dependencies
- SQLite storage
- Sync and async execution tracking
- Automatic parent-child execution relationships

---

## Explore maarg

- [Getting Started](getting-started/installation.md)
- [User Guide](user-guide/tracking.md)
- [API Reference](api-reference/index.md)
- [Examples](examples/index.md)

---

<p align="center">
  Built for developers who want to understand their applications better.
</p>
