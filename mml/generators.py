import os
import json
import zipfile
import logging
from typing import Dict, Any, List
from mml.exceptions import InvalidBundleError
from mml.exporter import compute_sha256
from mml.exporters_registry import EXPORTER_REGISTRY

logger = logging.getLogger("mml")

CONFIG_FILENAME = "mml.config.json"

def load_project_config(target_dir: str) -> Dict[str, Any]:
    config_path = os.path.join(os.path.abspath(target_dir), CONFIG_FILENAME)
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not read {CONFIG_FILENAME}: {e}")
    return {"version": "0.1", "models": {}}

def save_project_config(target_dir: str, config: Dict[str, Any]):
    config_path = os.path.join(os.path.abspath(target_dir), CONFIG_FILENAME)
    tmp_path = f"{config_path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
    os.replace(tmp_path, config_path)

SUPPORTED_SPEC_VERSIONS = ["0.1", "1.0"]

def load_project_config(target_dir: str) -> Dict[str, Any]:
    config_path = os.path.join(os.path.abspath(target_dir), CONFIG_FILENAME)
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not read {CONFIG_FILENAME}: {e}")
    return {"version": "0.1", "models": {}}

def record_installed_model(target_dir: str, bundle_path: str, platform: str):
    try:
        info = inspect_bundle(bundle_path)
        manifest = info.get("manifest", {})
        metadata = info.get("metadata", {})
        model_name = manifest.get("model_name") or metadata.get("model_name", "Model")
        
        config = load_project_config(target_dir)
        models = config.get("models", {})
        
        model_entry = models.get(model_name, {
            "model_name": model_name,
            "bundle_id": manifest.get("bundle_id"),
            "generator_version": manifest.get("generator_version"),
            "platforms": []
        })
        
        if platform not in model_entry.get("platforms", []):
            model_entry.setdefault("platforms", []).append(platform)
            
        from datetime import datetime, timezone
        model_entry["updated_at"] = datetime.now(timezone.utc).isoformat()
        models[model_name] = model_entry
        config["models"] = models
        save_project_config(target_dir, config)
    except Exception as e:
        logger.warning(f"Failed to update {CONFIG_FILENAME}: {e}")


def inspect_bundle(bundle_path: str) -> Dict[str, Any]:
    """
    Reads and inspects manifest and metadata of an .mml mobile package.
    """
    if not os.path.isfile(bundle_path):
        raise FileNotFoundError(f"MML bundle file not found: {bundle_path}")

    try:
        with zipfile.ZipFile(bundle_path, "r") as zf:
            namelist = zf.namelist()
            
            # Support both new manifest.json split and fallback to metadata.json
            if "manifest.json" in namelist:
                manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
            elif "metadata.json" in namelist:
                manifest = json.loads(zf.read("metadata.json").decode("utf-8"))
            else:
                raise InvalidBundleError("Missing manifest.json or metadata.json in MML package bundle.")

            metadata = {}
            if "metadata.json" in namelist:
                metadata = json.loads(zf.read("metadata.json").decode("utf-8"))

            return {
                "manifest": manifest,
                "metadata": metadata,
                "zip_contents": namelist
            }
    except Exception as e:
        if isinstance(e, InvalidBundleError):
            raise
        raise InvalidBundleError(f"Corrupt or invalid MML zip archive: {e}") from e

def validate_bundle(bundle_path: str) -> Dict[str, Any]:
    """
    Validates bundle integrity, schema version, and artifact sha256 checksums.
    """
    info = inspect_bundle(bundle_path)
    manifest = info.get("manifest", {})
    
    spec_version = manifest.get("spec_version") or manifest.get("mml_version")
    if not spec_version:
        raise InvalidBundleError("Bundle manifest missing spec_version / mml_version field.")

    if str(spec_version) not in SUPPORTED_SPEC_VERSIONS:
        raise InvalidBundleError(f"Bundle was generated with an unsupported specification version ({spec_version}). Supported versions: {SUPPORTED_SPEC_VERSIONS}.")

    errors = []
    validated_artifacts = []

    with zipfile.ZipFile(bundle_path, "r") as zf:
        raw_artifacts = manifest.get("artifacts", {})
        if isinstance(raw_artifacts, dict):
            artifacts_list = list(raw_artifacts.values())
        elif isinstance(raw_artifacts, list):
            artifacts_list = raw_artifacts
        else:
            artifacts_list = []

        for art in artifacts_list:
            if isinstance(art, dict):
                path = art.get("path")
                expected_sha = art.get("sha256")
                
                if not path or path not in zf.namelist():
                    errors.append(f"Missing artifact file: {path}")
                    continue
                
                content_bytes = zf.read(path)
                actual_sha = compute_sha256(content_bytes)
                if expected_sha and actual_sha != expected_sha:
                    errors.append(f"Checksum mismatch for '{path}': expected {expected_sha}, got {actual_sha}")
                else:
                    validated_artifacts.append(path)

    is_valid = len(errors) == 0
    return {
        "is_valid": is_valid,
        "spec_version": spec_version,
        "bundle_version": manifest.get("bundle_version"),
        "validated_artifacts": validated_artifacts,
        "errors": errors
    }


    is_valid = len(errors) == 0
    return {
        "is_valid": is_valid,
        "spec_version": spec_version,
        "bundle_version": manifest.get("bundle_version"),
        "validated_artifacts": validated_artifacts,
        "errors": errors
    }

def list_supported_targets() -> List[str]:
    """Returns list of supported target exporters."""
    return list(EXPORTER_REGISTRY.keys())

def _find_android_package(target_dir: str):
    """
    Searches for MainApplication or MainActivity in native android source directories.
    Returns (package_dir, package_name, file_type, file_path) if found, else None.
    """
    target_dir = os.path.abspath(target_dir)
    search_roots = [
        os.path.join(target_dir, "android", "app", "src", "main", "java"),
        os.path.join(target_dir, "android", "app", "src", "main", "kotlin"),
        os.path.join(target_dir, "app", "src", "main", "java"),
        os.path.join(target_dir, "app", "src", "main", "kotlin"),
    ]
    
    for root in search_roots:
        if not os.path.exists(root):
            continue
        for dirpath, _, filenames in os.walk(root):
            for fname in filenames:
                if fname in ("MainApplication.java", "MainApplication.kt", "MainActivity.java", "MainActivity.kt"):
                    fpath = os.path.join(dirpath, fname)
                    with open(fpath, "r", encoding="utf-8") as f:
                        content = f.read()
                    for line in content.splitlines():
                        line_str = line.strip()
                        if line_str.startswith("package "):
                            pkg_name = line_str.replace("package ", "").replace(";", "").strip()
                            return dirpath, pkg_name, fname, fpath
    return None

def install_to_android(bundle_path: str, target_dir: str = ".") -> bool:
    from mml.platforms.android import AndroidPlatformInstaller
    return AndroidPlatformInstaller().install(bundle_path, target_dir)

def install_to_react_native(bundle_path: str, target_dir: str = ".") -> bool:
    from mml.platforms.react_native import ReactNativePlatformInstaller
    return ReactNativePlatformInstaller().install(bundle_path, target_dir)

def install_to_flutter(bundle_path: str, target_dir: str = ".") -> bool:
    from mml.platforms.flutter import FlutterPlatformInstaller
    return FlutterPlatformInstaller().install(bundle_path, target_dir)

def remove_from_project(model_target: str, target_dir: str = ".", dry_run: bool = False) -> Dict[str, List[str]]:
    """
    Safely removes a model from a target mobile app project across all platforms.
    """
    from mml.platforms.android import AndroidPlatformInstaller
    from mml.platforms.swift import SwiftPlatformInstaller
    from mml.platforms.react_native import ReactNativePlatformInstaller
    from mml.platforms.flutter import FlutterPlatformInstaller

    target_dir = os.path.abspath(target_dir)
    
    if model_target.endswith(".mml") and os.path.isfile(model_target):
        try:
            info = inspect_bundle(model_target)
            model_name = info.get("manifest", {}).get("model_name") or info.get("metadata", {}).get("model_name", "Model")
        except Exception:
            model_name = os.path.splitext(os.path.basename(model_target))[0]
    else:
        model_name = os.path.splitext(os.path.basename(model_target))[0]

    deleted_files = []
    modified_files = []

    for installer in [AndroidPlatformInstaller(), SwiftPlatformInstaller(), ReactNativePlatformInstaller(), FlutterPlatformInstaller()]:
        res = installer.remove(model_name, target_dir, dry_run=dry_run)
        deleted_files.extend(res.get("deleted_files", []))
        modified_files.extend(res.get("modified_files", []))


    # Clean up mml.config.json
    config_path = os.path.join(target_dir, CONFIG_FILENAME)
    if os.path.isfile(config_path):
        config = load_project_config(target_dir)
        models = config.get("models", {})
        if model_name in models:
            del models[model_name]
            config["models"] = models
            if not dry_run:
                if not models:
                    os.remove(config_path)
                    deleted_files.append(config_path)
                else:
                    save_project_config(target_dir, config)
                    modified_files.append(config_path)
            else:
                if not models:
                    deleted_files.append(config_path)
                else:
                    modified_files.append(config_path)

    # Deduplicate results list
    deleted_files = list(dict.fromkeys(deleted_files))
    modified_files = list(dict.fromkeys(modified_files))

    return {
        "deleted_files": deleted_files,
        "modified_files": modified_files
    }

from datetime import datetime, timezone

def list_installed_models(target_dir: str = ".") -> List[Dict[str, Any]]:
    """
    Lists all MML models installed in a target mobile project.
    """
    target_dir = os.path.abspath(target_dir)
    config = load_project_config(target_dir)
    config_models = config.get("models", {})

    models_dict = {}

    search_roots = [
        os.path.join(target_dir, "app", "src", "main", "java"),
        os.path.join(target_dir, "android", "app", "src", "main", "java"),
    ]

    for root in search_roots:
        if os.path.isdir(root):
            for dirpath, _, filenames in os.walk(root):
                if dirpath.replace("\\", "/").endswith("mml/generated"):
                    for fname in filenames:
                        if fname.endswith(".java") and fname != "MMLPackage.java" and not fname.endswith("Module.java"):
                            model_name = fname[:-5]
                            fpath = os.path.join(dirpath, fname)
                            mtime = os.path.getmtime(fpath)
                            
                            cfg_info = config_models.get(model_name, {})
                            installed_at = cfg_info.get("updated_at") or datetime.fromtimestamp(mtime, tz=timezone.utc).isoformat()

                            models_dict[model_name] = {
                                "name": model_name,
                                "java_path": fpath,
                                "installed_at": installed_at,
                                "bindings": ["java"]
                            }


    # Check React Native TS helpers
    rn_dir = os.path.join(target_dir, "src", "mml")
    if os.path.isdir(rn_dir):
        for fname in os.listdir(rn_dir):
            if fname.endswith(".ts"):
                mname = fname[:-3]
                if mname in models_dict:
                    if "react-native" not in models_dict[mname]["bindings"]:
                        models_dict[mname]["bindings"].append("react-native")
                    models_dict[mname]["rn_ts_path"] = os.path.join(rn_dir, fname)

    # Check Flutter Dart helpers
    flutter_dir = os.path.join(target_dir, "lib", "mml")
    if os.path.isdir(flutter_dir):
        for fname in os.listdir(flutter_dir):
            if fname.endswith(".dart"):
                mname_lower = fname[:-5]
                for mname, mdata in models_dict.items():
                    if mname.lower() == mname_lower:
                        if "flutter" not in mdata["bindings"]:
                            mdata["bindings"].append("flutter")
                        mdata["flutter_dart_path"] = os.path.join(flutter_dir, fname)

    return list(models_dict.values())





