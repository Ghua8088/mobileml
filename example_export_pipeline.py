"""
Example: Exporting a scikit-learn Preprocessing Pipeline to MML
"""
import json
from sklearn.datasets import load_iris
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from mml import export
from mml.generators import inspect_bundle, validate_bundle

def main():
    print("1. Loading dataset and building scikit-learn Pipeline...")
    X, y = load_iris(return_X_y=True)

    pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('classifier', RandomForestClassifier(n_estimators=10, random_state=42))
    ])

    print("2. Training Pipeline (StandardScaler + RandomForestClassifier)...")
    pipeline.fit(X, y)

    print("3. Exporting Pipeline to 'iris_pipeline.mml'...")
    output_bundle = export(
        pipeline,
        output_path="iris_pipeline.mml",
        model_name="IrisPipeline",
        targets=["java", "swift", "c"],
        feature_names=["sepal_length", "sepal_width", "petal_length", "petal_width"],
        class_names=["setosa", "versicolor", "virginica"]
    )

    print(f"\nSuccessfully exported: {output_bundle}")

    print("\n4. Validating bundle integrity...")
    val_res = validate_bundle(output_bundle)
    print(f"Valid: {val_res['is_valid']}")

    print("\n5. Inspecting MML package metadata...")
    info = inspect_bundle(output_bundle)
    print(json.dumps(info["metadata"], indent=2))

if __name__ == "__main__":
    main()
