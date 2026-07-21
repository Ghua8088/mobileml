from typing import Dict, Type
from mml.platforms.base import BasePlatformInstaller
from mml.platforms.android import AndroidPlatformInstaller
from mml.platforms.swift import SwiftPlatformInstaller
from mml.platforms.react_native import ReactNativePlatformInstaller
from mml.platforms.flutter import FlutterPlatformInstaller
from mml.detector import ProjectType

PLATFORM_REGISTRY: Dict[ProjectType, BasePlatformInstaller] = {
    ProjectType.ANDROID: AndroidPlatformInstaller(),
    ProjectType.IOS: SwiftPlatformInstaller(),
    ProjectType.REACT_NATIVE: ReactNativePlatformInstaller(),
    ProjectType.FLUTTER: FlutterPlatformInstaller(),
}

def get_platform_installer(project_type: ProjectType) -> BasePlatformInstaller:
    """Returns platform installer instance for a given ProjectType."""
    return PLATFORM_REGISTRY.get(project_type, AndroidPlatformInstaller())

__all__ = [
    "BasePlatformInstaller",
    "AndroidPlatformInstaller",
    "SwiftPlatformInstaller",
    "ReactNativePlatformInstaller",
    "FlutterPlatformInstaller",
    "PLATFORM_REGISTRY",
    "get_platform_installer",
]

