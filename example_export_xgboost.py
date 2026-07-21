"""
Example: Exporting an XGBoost Model to MML
"""
import json
import xgboost as xgb
from sklearn.datasets import load_iris
from mml import export
from mml.generators import inspect_bundle, validate_bundle

def main():
    print("1. Loading dataset for XGBoost...")
    X, y = load_iris(return_X_y=True)

    print("2. Training XGBoost model (XGBRegressor)...")
    model = xgb.XGBRegressor(
        n_estimators=10,
        max_depth=3,
        learning_rate=0.1,
        random_state=42
    ).fit(X, y)

    print("3. Exporting XGBoost model to 'xgb_model.mml'...")
    output_bundle = export(
        model,
        output_path="xgb_model.mml",
        model_name="XGBRegressorModel",
        targets=["java", "swift", "c"],
        feature_names=["sepal_length", "sepal_width", "petal_length", "petal_width"]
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
