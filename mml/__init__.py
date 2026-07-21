"""
MML - Mobile ML Integration Library & CI/CD Python API
"""
import os
from typing import Dict, Any, List, Optional
from mml.exporter import export
from mml.generators import (
    inspect_bundle as inspect,
    validate_bundle as validate,
    list_installed_models as list_models,
    remove_from_project as remove,
    install_to_android,
    install_to_react_native,
    install_to_flutter,
)
from mml.detector import detect_project_type, ProjectType

__version__ = "0.1.0"

def add(bundle_path: str, target_dir: str = ".", platform: str = "auto") -> bool:
    """
    Programmatically integrates an MML model bundle into a target mobile project.
    Ideal for Python CI/CD build scripts and automated pipelines.
    """
    bundle_path = os.path.abspath(bundle_path)
    target_dir = os.path.abspath(target_dir)

    if platform == "auto":
        ptype = detect_project_type(target_dir)
    else:
        pmap = {
            "android": ProjectType.ANDROID,
            "ios": ProjectType.IOS,
            "react-native": ProjectType.REACT_NATIVE,
            "flutter": ProjectType.FLUTTER,
        }
        ptype = pmap.get(platform.lower(), ProjectType.UNKNOWN)

    if ptype == ProjectType.REACT_NATIVE:
        return install_to_react_native(bundle_path, target_dir)
    elif ptype == ProjectType.FLUTTER:
        return install_to_flutter(bundle_path, target_dir)
    else:
        return install_to_android(bundle_path, target_dir)

def verify(bundle_path: str) -> bool:
    """
    Programmatically verifies an MML model bundle's integrity and checksums.
    Returns True if valid, False otherwise.
    """
    res = validate(bundle_path)
    return res.get("is_valid", False)

__all__ = [
    "export",
    "add",
    "remove",
    "verify",
    "validate",
    "inspect",
    "list_models",
    "install_to_android",
    "install_to_react_native",
    "install_to_flutter",
    "__version__",
]
