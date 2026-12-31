# mobileml (MML)

**Train in Python. One command. Call it in your app.**

`mobileml` turns a trained scikit-learn / XGBoost / LightGBM model into a
ready-to-call API inside your Android, iOS, React Native, or Flutter app —
with no glue code to write and no Python runtime on the device.

```bash
mml add iris_pipeline.mml
```

That is the whole integration step. `mml` detects your mobile project,
generates the native bindings, registers them with your app, and gives you a
typed function you can call directly:

```typescript
import { predictIrisPipeline } from './src/mml/IrisPipeline';

const scores = await predictIrisPipeline([5.1, 3.5, 1.4, 0.2]);
```

## Why

Putting a classical ML model into a mobile app usually means one of:

- shipping a heavy inference runtime (ONNX Runtime, LiteRT) for a model that
  is really just a few trees,
- embedding Python on-device and fighting native library walls, or
- hand-writing bridge code between generated model code and your app.

mobileml takes a different route. Under the hood it uses
[m2cgen](https://github.com/BayesWitnesses/m2cgen) to transpile your model —
including preprocessing steps like scalers and imputers — into native
C/Java/Swift source code. mobileml's job is everything around that: packaging
the model into a verified bundle, installing it into your project with one
command, and exposing it as a clean API in your app's language.

The result:

- **Zero coding to integrate** — commands in, API out
- **No on-device Python, no inference runtime** — the model is native code
- **Offline and private** — predictions never leave the device
- **Preprocessing included** — your `Pipeline` is compiled as one unit, so
  train/serve skew disappears

## Quickstart

### 1. Train and export in Python

```python
from sklearn.datasets import load_iris
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from mml import export

X, y = load_iris(return_X_y=True)
pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('clf', RandomForestClassifier(n_estimators=10, random_state=42))
]).fit(X, y)

export(
    pipeline,
    output_path="iris_pipeline.mml",
    model_name="IrisPipeline",
    targets=["java", "swift", "c"],
    feature_names=["sepal_length", "sepal_width", "petal_length", "petal_width"],
    class_names=["setosa", "versicolor", "virginica"]
)
```

### 2. Add it to your mobile project

```bash
cd your-mobile-project
mml add iris_pipeline.mml
```

`mml` detects whether your project is Android, iOS, React Native, or Flutter,
generates native bindings, patches the project registries
(`MainApplication.java` / `MainApplication.kt` / `MainActivity.kt`), and
creates the client helper you import.

### 3. Call it

React Native (TypeScript):

```typescript
import { predictIrisPipeline } from './src/mml/IrisPipeline';

const scores = await predictIrisPipeline([5.1, 3.5, 1.4, 0.2]);
```

Flutter (Dart):

```dart
import 'package:your_app/mml/irispipeline.dart';

final scores = await IrisPipeline.predict([5.1, 3.5, 1.4, 0.2]);
```

Native Android (Java):

```java
import com.mml.generated.IrisPipeline;

double[] scores = IrisPipeline.score(new double[]{5.1, 3.5, 1.4, 0.2});
```

Native iOS (Swift):

```swift
let scores = IrisPipeline.score([5.1, 3.5, 1.4, 0.2])
```

## CLI

| Command | What it does |
| :--- | :--- |
| `mml add <bundle>` | Install a model bundle into the current mobile project |
| `mml remove <model>` | Uninstall a model and unregister its bindings |
| `mml list` | List installed models and platform bindings |
| `mml verify <bundle>` | Check a bundle's SHA-256 integrity |
| `mml inspect <bundle>` | Show bundle metadata, targets, and size |
| `mml validate <bundle>` | Validate bundle structure against the spec |
| `mml list-targets` | List supported export targets |
| `mml doctor` | Check your environment and dependencies |

Bundles carry a manifest (`mml.config.json`) with SHA-256 verification, so
what you exported is exactly what got installed.

## Supported models

- scikit-learn estimators and preprocessing `Pipeline`s
  (`StandardScaler`, `MinMaxScaler`, `SimpleImputer`, `Normalizer`, …)
- XGBoost (`XGBRegressor`, `XGBClassifier`)
- LightGBM (`LGBMClassifier`, `LGBMRegressor`)

Model support ultimately follows what m2cgen can transpile. Neural networks
are out of scope — for those, ONNX Runtime / LiteRT / Core ML are the right
tools. mobileml is for the classical/tabular models that make up most
production ML and fit comfortably on a phone CPU.

## Install

mobileml is early. Install from source:

```bash
git clone https://github.com/Ghua8088/mobileml
cd mobileml
pip install -e .
```

## Status

This is an MVP being actively revived. The core loop — export, `mml add`,
call the API — works. Expect rough edges around project-structure variations
in React Native/Flutter templates, large ensembles (generated code grows with
model size), and categorical features. Issues and PRs with real project
layouts are especially welcome.

## License

MIT © ghua8088
