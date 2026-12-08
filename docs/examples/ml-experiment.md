# ML Experiment Tracking

maarg can track repeated model-training executions and help you compare their results.

This example uses a simple training function to demonstrate how to record parameters and metrics, retrieve executions, and select the best run.

## 1. Track model training

Use `@track` to record each execution.

```python
from maarg import track

@track(experiment="recommendation-models")
def train_model(learning_rate, epochs):
    # Replace this with your actual model-training logic.
    accuracy = 0.92 + (learning_rate * 0.5) - (epochs * 0.001)

    return {
        "accuracy": accuracy,
        "epochs_completed": epochs,
    }
```

Numeric values returned by the function are captured as metrics.

## 2. Run different configurations

Execute the function with different parameters.

```python
train_model(learning_rate=0.01, epochs=10)
train_model(learning_rate=0.02, epochs=15)
train_model(learning_rate=0.05, epochs=20)
```

Each execution is recorded as a separate run under the `recommendation-models` experiment.

## 3. Retrieve experiment runs

```python
from maarg import get_runs

runs = get_runs(experiment="recommendation-models")

print(f"Recorded runs: {len(runs)}")
```

## 4. Compare configurations

Use `compare()` to inspect the inputs and metrics across executions.

```python
from maarg import compare, display

comparison = compare(runs)
display(comparison)
```

## 5. Find the best model

Use `best_run()` to select the run with the highest accuracy.

```python
from maarg import best_run

best = best_run(
    runs,
    metric="accuracy",
    higher_is_better=True,
)

if best is not None:
    print("Best run:", best.run_id)
    print("Accuracy:", best.metrics["accuracy"])
    print("Parameters:", best.inputs)
```

You can also retrieve the top five runs:

```python
from maarg import top_n

top_runs = top_n(
    runs,
    metric="accuracy",
    n=5,
)

display(top_runs)
```

## What this example demonstrates

- Tracking repeated model-training executions.
- Recording model parameters as inputs.
- Capturing numeric outputs as metrics.
- Grouping executions under an experiment.
- Comparing model configurations.
- Selecting the best-performing run.

**Note:** This is a demonstration of execution tracking, not a complete ML experiment-management system. maarg records and queries executions; model training, dataset management, and model deployment remain the responsibility of your application.

---

[Back to Examples](index.md)
