# MML (Mobile Machine Learning)

> **Zero-dependency, cross-platform Machine Learning models for Android, iOS, React Native, and Flutter.**

`mml` automates exporting, compiling, and integrating Machine Learning models (`scikit-learn`, `XGBoost`, `LightGBM`, and preprocessing `Pipeline`s) into mobile apps with **0ms latency, zero native dependencies, and 100% on-device CPU execution**.

---

##  Key Features

- **Cross-Platform Support**: Native Android (Java/Kotlin), iOS (Swift), React Native (TypeScript/Java/Swift bridge), and Flutter (Dart/MethodChannel).
- **Multi-Framework Models**: Train in `scikit-learn` (`RandomForest`, `DecisionTree`), `XGBoost` (`XGBRegressor`), `LightGBM` (`LGBMClassifier`), or export entire `Pipeline`s.
- **Embedded Preprocessing Engine**: Automatically compiles `StandardScaler`, `MinMaxScaler`, `SimpleImputer`, and `Normalizer` directly into C/Java/Swift code.
- **Full CLI Tooling**: `mml add`, `mml remove`, `mml list`, `mml verify`, `mml inspect`, `mml validate`, `mml list-targets`.
- **Cryptographic Verification**: SHA-256 bundle verification, manifest tracking (`mml.config.json`), and duplicate bridge prevention.

---

##  Installation

```bash
pip install -e .
```

---

## Quickstart Guide

### 1. Train & Export Model from Python

```python
from sklearn.datasets import load_iris
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from mml import export

# 1. Train a Preprocessing Pipeline
X, y = load_iris(return_X_y=True)
pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('clf', RandomForestClassifier(n_estimators=10, random_state=42))
]).fit(X, y)

# 2. Export to portable .mml bundle
export(
    pipeline,
    output_path="iris_pipeline.mml",
    model_name="IrisPipeline",
    targets=["java", "swift", "c"],
    feature_names=["sepal_length", "sepal_width", "petal_length", "petal_width"],
    class_names=["setosa", "versicolor", "virginica"]
)
```

---

### 2. Integrate into Mobile Project via CLI

Navigate to your mobile project directory (Android, iOS, React Native, or Flutter) and run:

```bash
mml add iris_pipeline.mml
```

`mml` automatically detects the mobile framework, generates native code bindings, patches package registries (Java `MainApplication.java`, Kotlin `MainApplication.kt`, or Flutter `MainActivity.kt`), and creates client helper wrappers!

---

## Mobile Usage Examples

### React Native (TypeScript)

```typescript
import { predictIrisPipeline } from './src/mml/IrisPipeline';

// Call 100% on-device native ML model asynchronously with 0ms cloud latency!
const scores = await predictIrisPipeline([5.1, 3.5, 1.4, 0.2]);
console.log('Prediction Scores:', scores);
```

### Flutter (Dart)

```dart
import 'package:your_app/mml/irispipeline.dart';

// Invoke native ML model MethodChannel
final scores = await IrisPipeline.predict([5.1, 3.5, 1.4, 0.2]);
print('Prediction Scores: $scores');
```

### Native Android (Java)

```java
import com.mml.generated.IrisPipeline;

double[] input = new double[]{5.1, 3.5, 1.4, 0.2};
double[] scores = IrisPipeline.score(input);
```

### Native iOS (Swift)

```swift
import Foundation

let input = [5.1, 3.5, 1.4, 0.2]
let scores = IrisPipeline.score(input)
```

---

## CLI Command Reference

| Command | Description | Example |
| :--- | :--- | :--- |
| `mml add` | Automatically installs model bundle to mobile project | `mml add iris.mml` |
| `mml remove` | Safely uninstalls model files and unregisters packages | `mml remove IrisPipeline` |
| `mml list` | Lists all installed models and platform bindings | `mml list --project-dir ./app` |
| `mml verify` | Runs SHA-256 cryptographic verification | `mml verify iris.mml` |
| `mml inspect` | Inspects package metadata, targets, and size stats | `mml inspect iris.mml` |
| `mml validate` | Validates bundle structure against spec schema | `mml validate iris.mml` |
| `mml list-targets` | Lists all supported target exporters | `mml list-targets` |

---

## License

MIT License © ghua8088
