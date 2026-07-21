import hashlib
import json
import zipfile
import os
import uuid
import logging
from datetime import datetime, timezone
from typing import Any, List, Optional, Union
from mml.exceptions import UnsupportedModelError, InvalidBundleError
from mml.exporters_registry import get_exporter, EXPORTER_REGISTRY

logger = logging.getLogger("mml")

SPEC_VERSION = "0.1"
BUNDLE_VERSION = 1

def compute_sha256(data: bytes) -> str:
    """Computes SHA-256 hash string of raw bytes."""
    return hashlib.sha256(data).hexdigest()

def export(
    model: Any,
    output_path: str = "model.mml",
    model_name: str = "Model",
    targets: Optional[Union[List[str], str]] = None,
    feature_names: Optional[List[str]] = None,
    class_names: Optional[List[str]] = None,
    dependencies: Optional[List[Any]] = None,
) -> str:
    """
    Exports an ML model into a portable .mml mobile package container with a versioned manifest,
    metadata, UUID v4 bundle_id, MIME types, and checksum-verified artifacts.
    """
    if targets is None:
        target_list = ["java", "swift", "c"]
    elif isinstance(targets, str):
        target_list = [targets.lower()]
    else:
        target_list = [t.lower() for t in targets]

    # Validate target list upfront
    exporters = [get_exporter(t) for t in target_list]

    from mml.pipeline_compiler import is_pipeline, extract_pipeline_steps
    transformers, estimator = extract_pipeline_steps(model)
    actual_model = estimator if is_pipeline(model) else model

    # Model statistics & structure inspection
    classes_list = []
    if hasattr(actual_model, "classes_"):
        classes_list = [x.item() if hasattr(x, "item") else x for x in getattr(actual_model, "classes_", [])]

    n_features = getattr(actual_model, "n_features_in_", None)
    if n_features is None and hasattr(actual_model, "n_features_"):
        n_features = getattr(actual_model, "n_features_")

    tree_count = None
    if hasattr(actual_model, "estimators_"):
        tree_count = len(getattr(actual_model, "estimators_", []))
    elif hasattr(actual_model, "booster_"):
        try:
            tree_count = actual_model.booster_.num_trees()
        except Exception:
            pass
    elif hasattr(actual_model, "get_booster"):
        try:
            tree_count = len(actual_model.get_booster().get_dump())
        except Exception:
            pass

    # Code generation using Exporter Registry
    zip_files_dict = {}
    artifact_manifest_records = []
    generated_sizes = {}
    generated_targets = []

    for exp in exporters:
        try:
            code_str = exp.generate_code(model, model_name)
            filename = exp.format_filename(model_name)
            zip_path = f"artifacts/{exp.target_name}/{filename}"
            
            raw_bytes = code_str.encode("utf-8")
            zip_files_dict[zip_path] = raw_bytes

            sha256_hash = compute_sha256(raw_bytes)
            byte_size = len(raw_bytes)

            artifact_manifest_records.append({
                "target": exp.target_name,
                "kind": exp.kind,
                "mime_type": exp.mime_type,
                "path": zip_path,
                "sha256": sha256_hash,
                "size_bytes": byte_size,
            })
            generated_sizes[exp.target_name] = byte_size
            generated_targets.append(exp.target_name)

        except Exception as e:
            logger.error(f"Failed to export target '{exp.target_name}': {e}")
            raise UnsupportedModelError(f"Model type '{type(model).__name__}' could not be converted for target '{exp.target_name}': {e}") from e

    import sys
    from mml import __version__
    created_at = datetime.now(timezone.utc).isoformat()
    bundle_id = str(uuid.uuid4())

    # Build dictionary artifact map
    artifacts_dict = {rec["target"]: rec for rec in artifact_manifest_records}

    # Detect training library & version
    mod_name = type(actual_model).__module__.split(".")[0]
    training_lib = mod_name
    try:
        import importlib
        pkg = importlib.import_module(mod_name)
        if hasattr(pkg, "__version__"):
            training_lib = f"{mod_name} {pkg.__version__}"
    except Exception:
        pass

    # 1. Separated Manifest file (manifest.json) - Package Management Specification v0.1
    manifest = {
        "spec_version": SPEC_VERSION,
        "bundle_version": BUNDLE_VERSION,
        "bundle_id": bundle_id,
        "generator": "mml",
        "generator_version": __version__,
        "model_name": model_name,
        "framework": mod_name,
        "algorithm": type(actual_model).__name__,
        "training_library": training_lib,
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "created_at": created_at,
        "targets": generated_targets,
        "dependencies": dependencies or [],
        "artifacts": artifacts_dict,
    }

    # 2. Separated Metadata file (metadata.json) - ML Schema Specification
    metadata = {
        "model_name": model_name,
        "model_type": type(actual_model).__name__,
        "is_pipeline": is_pipeline(model),
        "preprocessing_steps": [type(t).__name__ for t in transformers],
        "feature_names": feature_names or [],
        "class_names": class_names or [],
        "has_classification_targets": classes_list,
        "stats": {
            "n_features": n_features,
            "n_classes": len(classes_list) if classes_list else None,
            "tree_count": tree_count,
            "generated_sizes": generated_sizes,
        }
    }



    if not output_path.endswith(".mml"):
        output_path += ".mml"

    # Save to zip package
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("manifest.json", json.dumps(manifest, indent=2))
        zf.writestr("metadata.json", json.dumps(metadata, indent=2))
        for path_in_zip, content_bytes in zip_files_dict.items():
            zf.writestr(path_in_zip, content_bytes)

    logger.info(f"Successfully exported MML bundle ({bundle_id}): {os.path.abspath(output_path)}")
    return output_path
