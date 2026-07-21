from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from mml import export

def main():
    print("Training scikit-learn Iris classifier...")
    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=10, random_state=42).fit(X, y)

    print("Exporting model using mml.export()...")
    export(
        clf,
        "iris.mml",
        model_name="IrisClassifier",
        feature_names=["sepal_length", "sepal_width", "petal_length", "petal_width"],
        class_names=["setosa", "versicolor", "virginica"]
    )

if __name__ == "__main__":
    main()
