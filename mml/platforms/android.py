import os
import zipfile
import logging
from typing import Dict, Any, List
from mml.platforms.base import BasePlatformInstaller

logger = logging.getLogger("mml")

class AndroidPlatformInstaller(BasePlatformInstaller):
    platform_name = "android"

    def install(self, bundle_path: str, target_dir: str = ".") -> bool:
        from mml.generators import inspect_bundle, record_installed_model

        target_dir = os.path.abspath(target_dir)
        app_dir = os.path.join(target_dir, "app", "src", "main", "java")
        if not os.path.isdir(app_dir):
            app_dir = os.path.join(target_dir, "android", "app", "src", "main", "java")
            if not os.path.isdir(app_dir):
                os.makedirs(app_dir, exist_ok=True)

        from mml.generators import _find_android_package
        pkg_info = _find_android_package(target_dir)
        if pkg_info:
            pkg_dir, pkg_name, _, _ = pkg_info
            target_pkg_dir = os.path.join(pkg_dir, "mml", "generated")
            java_pkg_statement = f"package {pkg_name}.mml.generated;"
        else:
            target_pkg_dir = os.path.join(app_dir, "com", "mml", "generated")
            java_pkg_statement = "package com.mml.generated;"

        os.makedirs(target_pkg_dir, exist_ok=True)

        with zipfile.ZipFile(bundle_path, "r") as zf:
            info = inspect_bundle(bundle_path)
            manifest = info.get("manifest", {})
            metadata = info.get("metadata", {})
            model_name = manifest.get("model_name") or metadata.get("model_name", "Model")

            java_artifact_path = f"artifacts/java/{model_name}.java"
            if java_artifact_path not in zf.namelist():
                java_artifact_path = f"{model_name}.java"

            if java_artifact_path not in zf.namelist():
                logger.error(f"Java artifact for model {model_name} not found in bundle.")
                return False

            java_code = zf.read(java_artifact_path).decode("utf-8")
            if "package com.mml.generated;" in java_code and java_pkg_statement != "package com.mml.generated;":
                java_code = java_code.replace("package com.mml.generated;", java_pkg_statement)

            out_java_file = os.path.join(target_pkg_dir, f"{model_name}.java")

            with open(out_java_file, "w", encoding="utf-8") as out:
                out.write(java_code)

            logger.info(f"Installed Native Android Java model to: {out_java_file}")


        record_installed_model(target_dir, bundle_path, "android")
        return True

    def remove(self, model_name: str, target_dir: str = ".", dry_run: bool = False) -> Dict[str, List[str]]:
        deleted_files = []
        modified_files = []

        possible_java = [
            os.path.join(target_dir, "app", "src", "main", "java", "com", "mml", "generated", f"{model_name}.java"),
            os.path.join(target_dir, "android", "app", "src", "main", "java", "com", "mml", "generated", f"{model_name}.java"),
        ]
        for p in possible_java:
            if os.path.isfile(p):
                if not dry_run:
                    os.remove(p)
                deleted_files.append(p)
                logger.info(f"Removed Java model: {p}")

        return {"deleted_files": deleted_files, "modified_files": modified_files}
