import os
import zipfile
import pytest
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from mml import export
from mml.exceptions import UnsupportedModelError, InvalidBundleError
from mml.generators import inspect_bundle, validate_bundle

def test_export_iris_model_with_manifest_and_validation(tmp_path):
    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    output_file = str(tmp_path / "iris.mml")
    res_path = export(
        model=clf,
        output_path=output_file,
        model_name="IrisClassifier",
        targets=["java", "c"],
        feature_names=["sepal_length", "sepal_width", "petal_length", "petal_width"],
        class_names=["setosa", "versicolor", "virginica"]
    )

    assert os.path.exists(res_path)

    # 1. Test inspect
    info = inspect_bundle(res_path)
    manifest = info["manifest"]
    assert manifest["spec_version"] == "0.1"
    assert manifest["bundle_version"] == 1
    assert manifest["targets"] == ["java", "c"]
    assert "bundle_id" in manifest
    assert manifest["dependencies"] == []
    assert len(manifest["artifacts"]) == 2

    # 2. Test validate
    val_res = validate_bundle(res_path)
    assert val_res["is_valid"] is True
    assert len(val_res["validated_artifacts"]) == 2
    assert len(val_res["errors"]) == 0

def test_invalid_target_validation():
    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    with pytest.raises(ValueError) as exc_info:
        export(clf, "test.mml", targets=["banana"])
    assert "Unsupported export target 'banana'" in str(exc_info.value)

def test_install_to_react_native_and_flutter(tmp_path):
    from mml.generators import install_to_react_native, install_to_flutter

    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    output_file = str(tmp_path / "iris.mml")
    export(
        model=clf,
        output_path=output_file,
        model_name="IrisClassifier",
        targets=["java", "c"]
    )

    # Mock RN project
    rn_dir = tmp_path / "rn_app"
    java_pkg_dir = rn_dir / "android" / "app" / "src" / "main" / "java" / "com" / "testapp"
    java_pkg_dir.mkdir(parents=True)
    (java_pkg_dir / "MainApplication.java").write_text(
        "package com.testapp;\npublic class MainApplication {\n  protected List<ReactPackage> getPackages() {\n    return Arrays.<ReactPackage>asList();\n  }\n}"
    )
    (rn_dir / "package.json").write_text('{"dependencies": {"react-native": "^0.72.0"}}')

    install_to_react_native(output_file, str(rn_dir))
    assert (rn_dir / "src" / "mml" / "IrisClassifier.ts").exists()
    assert (java_pkg_dir / "IrisClassifierModule.java").exists()
    assert (java_pkg_dir / "MMLPackage.java").exists()
    assert "new MMLPackage()" in (java_pkg_dir / "MainApplication.java").read_text()

    # Mock Flutter project
    flutter_dir = tmp_path / "flutter_app"
    flutter_pkg_dir = flutter_dir / "android" / "app" / "src" / "main" / "kotlin" / "com" / "flutterapp"
    flutter_pkg_dir.mkdir(parents=True)
    (flutter_pkg_dir / "MainActivity.kt").write_text("package com.flutterapp\nclass MainActivity: FlutterActivity() {}")

    install_to_flutter(output_file, str(flutter_dir))
    assert (flutter_dir / "lib" / "mml" / "irisclassifier.dart").exists()
    assert "MethodChannel" in (flutter_pkg_dir / "MainActivity.kt").read_text()

def test_remove_from_project(tmp_path):
    from mml.generators import install_to_react_native, remove_from_project

    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    output_file = str(tmp_path / "iris.mml")
    export(model=clf, output_path=output_file, model_name="IrisClassifier", targets=["java", "c"])

    rn_dir = tmp_path / "rn_app"
    java_pkg_dir = rn_dir / "android" / "app" / "src" / "main" / "java" / "com" / "testapp"
    java_pkg_dir.mkdir(parents=True)
    (java_pkg_dir / "MainApplication.java").write_text(
        "package com.testapp;\npublic class MainApplication {\n  protected List<ReactPackage> getPackages() {\n    return Arrays.<ReactPackage>asList();\n  }\n}"
    )
    (rn_dir / "package.json").write_text('{"dependencies": {"react-native": "^0.72.0"}}')

    install_to_react_native(output_file, str(rn_dir))
    assert (rn_dir / "src" / "mml" / "IrisClassifier.ts").exists()

    # Dry run remove
    dry_res = remove_from_project("IrisClassifier", str(rn_dir), dry_run=True)
    assert len(dry_res["deleted_files"]) > 0
    assert (rn_dir / "src" / "mml" / "IrisClassifier.ts").exists()

    # Actual remove
    res = remove_from_project("IrisClassifier", str(rn_dir), dry_run=False)
    assert not (rn_dir / "src" / "mml" / "IrisClassifier.ts").exists()
    assert not (java_pkg_dir / "IrisClassifierModule.java").exists()
    assert not (java_pkg_dir / "MMLPackage.java").exists()
    assert "new MMLPackage()" not in (java_pkg_dir / "MainApplication.java").read_text()

def test_list_installed_models(tmp_path):
    from mml.generators import install_to_react_native, list_installed_models

    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    output_file = str(tmp_path / "iris.mml")
    export(model=clf, output_path=output_file, model_name="IrisClassifier", targets=["java", "c"])

    rn_dir = tmp_path / "rn_app"
    java_pkg_dir = rn_dir / "android" / "app" / "src" / "main" / "java" / "com" / "testapp"
    java_pkg_dir.mkdir(parents=True)
    (java_pkg_dir / "MainApplication.java").write_text("package com.testapp;\n")
    (rn_dir / "package.json").write_text('{"dependencies": {"react-native": "^0.72.0"}}')

    install_to_react_native(output_file, str(rn_dir))
    models = list_installed_models(str(rn_dir))
    assert len(models) == 1
    assert models[0]["name"] == "IrisClassifier"
    assert "react-native" in models[0]["bindings"]

def test_project_config_and_duplicate_prevention(tmp_path):
    from mml.generators import install_to_react_native, load_project_config

    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    output_file = str(tmp_path / "iris.mml")
    export(model=clf, output_path=output_file, model_name="IrisClassifier", targets=["java", "c"])

    rn_dir = tmp_path / "rn_app"
    java_pkg_dir = rn_dir / "android" / "app" / "src" / "main" / "java" / "com" / "testapp"
    java_pkg_dir.mkdir(parents=True)
    (java_pkg_dir / "MainApplication.java").write_text(
        "package com.testapp;\npublic class MainApplication {\n  protected List<ReactPackage> getPackages() {\n    return Arrays.<ReactPackage>asList();\n  }\n}"
    )
    (rn_dir / "package.json").write_text('{"dependencies": {"react-native": "^0.72.0"}}')

    # Add model first time
    install_to_react_native(output_file, str(rn_dir))
    config = load_project_config(str(rn_dir))
    assert "IrisClassifier" in config["models"]

    # Add model second time (duplicate check)
    install_to_react_native(output_file, str(rn_dir))
    
    # Check MMLPackage.java doesn't duplicate lines
    pkg_content = (java_pkg_dir / "MMLPackage.java").read_text()
    assert pkg_content.count("new IrisClassifierModule(") == 1

def test_kotlin_main_application_patching(tmp_path):
    from mml.generators import install_to_react_native, remove_from_project

    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    output_file = str(tmp_path / "iris.mml")
    export(model=clf, output_path=output_file, model_name="IrisClassifier", targets=["java", "c"])

    rn_dir = tmp_path / "rn_kt_app"
    kt_pkg_dir = rn_dir / "android" / "app" / "src" / "main" / "kotlin" / "com" / "testktapp"
    kt_pkg_dir.mkdir(parents=True)
    (kt_pkg_dir / "MainApplication.kt").write_text(
        "package com.testktapp\nclass MainApplication : Application(), ReactApplication {\n override fun getPackages(): List<ReactPackage> = PackageList(this).packages\n}"
    )
    (rn_dir / "package.json").write_text('{"dependencies": {"react-native": "^0.75.0"}}')

    install_to_react_native(output_file, str(rn_dir))
    kt_content = (kt_pkg_dir / "MainApplication.kt").read_text()
    assert "MMLPackage()" in kt_content

    remove_from_project("IrisClassifier", str(rn_dir))
    kt_content_after = (kt_pkg_dir / "MainApplication.kt").read_text()
    assert "MMLPackage()" not in kt_content_after

def test_swift_exporter_and_ios_platform(tmp_path):
    from mml.platforms.swift import SwiftPlatformInstaller
    from mml.detector import detect_project_type, ProjectType

    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    output_file = str(tmp_path / "iris_swift.mml")
    export(model=clf, output_path=output_file, model_name="IrisClassifier", targets=["swift", "java", "c"])

    info = inspect_bundle(output_file)
    assert "swift" in info["manifest"]["targets"]

    ios_dir = tmp_path / "ios_app"
    ios_dir.mkdir(parents=True)
    (ios_dir / "Podfile").write_text("platform :ios, '13.0'")
    
    assert detect_project_type(str(ios_dir)) == ProjectType.IOS


    installer = SwiftPlatformInstaller()
    installer.install(output_file, str(ios_dir))

    assert (ios_dir / "ios" / "MML" / "IrisClassifier.swift").exists() or (ios_dir / "MML" / "IrisClassifier.swift").exists()

    rem_res = installer.remove("IrisClassifier", str(ios_dir))
    assert len(rem_res["deleted_files"]) > 0

def test_xgboost_and_lightgbm_export(tmp_path):
    try:
        import xgboost as xgb
        from lightgbm import LGBMClassifier

        X, y = load_iris(return_X_y=True)

        # 1. XGBoost Regressor (supported by m2cgen)
        xgb_model = xgb.XGBRegressor(n_estimators=3, max_depth=2, random_state=42).fit(X, y)
        xgb_file = str(tmp_path / "xgb.mml")
        export(xgb_model, xgb_file, model_name="XGBIris", targets=["java", "swift", "c"])
        assert inspect_bundle(xgb_file)["manifest"]["model_name"] == "XGBIris"

        # 2. LightGBM Classifier
        lgb_clf = LGBMClassifier(n_estimators=3, max_depth=2, random_state=42, verbose=-1).fit(X, y)
        lgb_file = str(tmp_path / "lgb.mml")
        export(lgb_clf, lgb_file, model_name="LGBIris", targets=["java", "swift", "c"])
        assert inspect_bundle(lgb_file)["manifest"]["model_name"] == "LGBIris"
    except ImportError:
        pytest.skip("xgboost or lightgbm package not installed")


def test_pipeline_export_with_preprocessor(tmp_path):
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    X, y = load_iris(return_X_y=True)
    pipe = Pipeline([
        ('scaler', StandardScaler()),
        ('rf', RandomForestClassifier(n_estimators=5, random_state=42))
    ]).fit(X, y)

    pipe_file = str(tmp_path / "iris_pipeline.mml")
    export(pipe, pipe_file, model_name="IrisPipeline", targets=["c", "java", "swift", "python"])

    info = inspect_bundle(pipe_file)
    metadata = info["metadata"]
    assert metadata["is_pipeline"] is True
    assert "StandardScaler" in metadata["preprocessing_steps"]

    with zipfile.ZipFile(pipe_file, "r") as zf:
        c_code = zf.read("artifacts/c/irispipeline.c").decode("utf-8")
        assert "preprocess_features" in c_code
        assert "StandardScaler" in c_code

        java_code = zf.read("artifacts/java/IrisPipeline.java").decode("utf-8")
        assert "preprocess(input)" in java_code
        assert "StandardScaler" in java_code

        swift_code = zf.read("artifacts/swift/IrisPipeline.swift").decode("utf-8")
        assert "preprocess_features" in swift_code
        assert "StandardScaler" in swift_code

        py_code = zf.read("artifacts/python/irispipeline.py").decode("utf-8")
        assert "preprocess(input_vec)" in py_code
        assert "StandardScaler" in py_code

def test_advanced_pipeline_transformers(tmp_path):
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import Normalizer, RobustScaler, Binarizer

    X, y = load_iris(return_X_y=True)
    pipe = Pipeline([
        ('robust', RobustScaler()),
        ('norm', Normalizer(norm='l2')),
        ('bin', Binarizer(threshold=0.5)),
        ('rf', RandomForestClassifier(n_estimators=5, random_state=42))
    ]).fit(X, y)

    adv_file = str(tmp_path / "adv_pipeline.mml")
    export(pipe, adv_file, model_name="AdvPipeline", targets=["c", "java", "swift", "python"])

    with zipfile.ZipFile(adv_file, "r") as zf:
        c_code = zf.read("artifacts/c/advpipeline.c").decode("utf-8")
        assert "RobustScaler" in c_code
        assert "Normalizer" in c_code
        assert "Binarizer" in c_code

        java_code = zf.read("artifacts/java/AdvPipeline.java").decode("utf-8")
        assert "RobustScaler" in java_code
        assert "Normalizer" in java_code
        assert "Binarizer" in java_code

def test_python_cicd_api(tmp_path):
    import mml

    X, y = load_iris(return_X_y=True)
    clf = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    bundle_path = str(tmp_path / "cicd_model.mml")
    mml.export(clf, bundle_path, model_name="CICDModel")

    assert mml.verify(bundle_path) is True

    info = mml.inspect(bundle_path)
    assert info["manifest"]["model_name"] == "CICDModel"

    app_dir = tmp_path / "android_app"
    (app_dir / "app" / "src" / "main" / "java").mkdir(parents=True)
    (app_dir / "build.gradle").write_text("// gradle")

    assert mml.add(bundle_path, target_dir=str(app_dir)) is True
    models = mml.list_models(str(app_dir))
    assert len(models) == 1

    rem_res = mml.remove("CICDModel", target_dir=str(app_dir))
    assert len(rem_res["deleted_files"]) > 0

def test_c_ast_validation():
    from mml.ast_utils import validate_c_ast
    valid_c = "double score(const double* input) { return input[0] * 2.0; }"
    assert validate_c_ast(valid_c) is True

    invalid_c = "double score(const double* input) { return input[0] * ; }"
    try:
        validate_c_ast(invalid_c)
        assert False, "Should have raised SyntaxError on invalid C"
    except SyntaxError:
        pass

def test_doctor_parity_check(tmp_path):
    from mml.commands.doctor import DoctorCommand
    import argparse

    app_dir = tmp_path / "doctor_app"
    (app_dir / "app" / "src" / "main" / "java").mkdir(parents=True)
    (app_dir / "build.gradle").write_text("// gradle")

    cmd = DoctorCommand()
    args = argparse.Namespace(project_dir=str(app_dir))
    cmd.execute(args)










