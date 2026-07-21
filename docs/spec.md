# MML (Mobile ML) Package Specification v0.1

This document formalizes the **MML Container Specification (v0.1)**. An `.mml` file is a versioned, portable zip container designed for shipping on-device machine learning models, transpiled native source code, binary runtimes, and mobile platform bindings.

---

## 1. Zip Container Hierarchy

```text
model.mml
│
├── manifest.json       # Required: Package manifest, artifact index, hashes & metadata
├── metadata.json       # Required: ML model schema, feature definitions & tree statistics
└── artifacts/          # Required: Directory containing transpiled code & binary artifacts
    ├── java/
    │   └── Model.java
    ├── c/
    │   └── model.c
    └── python/
        └── model.py
```

---

## 2. Manifest File (`manifest.json`)

The `manifest.json` file describes bundle metadata, unique IDs, platform targets, dependencies, and SHA-256 artifact checksums.

### JSON Schema & Example

```json
{
  "spec_version": "0.1",
  "bundle_version": 1,
  "bundle_id": "9f3b1e70-a332-4d2b-b6c8-102ef192b451",
  "generator": "mml",
  "generator_version": "0.1.0",
  "model_name": "IrisClassifier",
  "created_at": "2026-07-22T00:00:00.000000+00:00",
  "targets": ["java", "c"],
  "dependencies": [],
  "artifacts": [
    {
      "target": "java",
      "kind": "generated-source",
      "mime_type": "text/x-java-source",
      "path": "artifacts/java/IrisClassifier.java",
      "sha256": "e27a627da6095e362362e8ed3e507e89392dbe890c4dfeb8511c0d5907669268",
      "size_bytes": 13260
    },
    {
      "target": "c",
      "kind": "generated-source",
      "mime_type": "text/x-csrc",
      "path": "artifacts/c/irisclassifier.c",
      "sha256": "78ae48e6bfae34ecbfaa8257e734b563ff2597e493ad5c14e4da73c8d7442631",
      "size_bytes": 14321
    }
  ]
}
```

### Manifest Key Requirements
- **`spec_version`** (*string*): Version of the MML spec format (e.g. `"0.1"`).
- **`bundle_id`** (*string*): UUID v4 uniquely identifying this bundle.
- **`targets`** (*array of strings*): List of target names included (e.g. `["java", "c"]`).
- **`dependencies`** (*array of objects*): Runtime dependency requirements (e.g. native libraries or SDKs).
- **`artifacts`** (*array of objects*): Index of files inside `artifacts/`. Each artifact MUST specify `target`, `kind`, `mime_type`, `path`, `sha256`, and `size_bytes`.

---

## 3. Metadata File (`metadata.json`)

The `metadata.json` file contains model-agnostic ML schema information for data validation and developer inspection.

### JSON Schema & Example

```json
{
  "model_name": "IrisClassifier",
  "model_type": "RandomForestClassifier",
  "feature_names": ["sepal_length", "sepal_width", "petal_length", "petal_width"],
  "class_names": ["setosa", "versicolor", "virginica"],
  "has_classification_targets": [0, 1, 2],
  "stats": {
    "n_features": 4,
    "n_classes": 3,
    "tree_count": 10,
    "generated_sizes": {
      "java": 13260,
      "c": 14321
    }
  }
}
```

---

## 4. Validation Rules

A valid `.mml` package MUST satisfy the following criteria:
1. Valid ZIP file readable without errors.
2. Contains `manifest.json` at root.
3. Contains `metadata.json` at root.
4. Every artifact listed in `manifest.json["artifacts"]` MUST exist at the relative `path` inside the zip.
5. Every artifact MUST match its recorded `sha256` digest and `size_bytes`.
