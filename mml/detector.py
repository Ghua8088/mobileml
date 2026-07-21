import os
from enum import Enum, auto

class ProjectType(Enum):
    ANDROID = auto()
    IOS = auto()
    REACT_NATIVE = auto()
    FLUTTER = auto()
    UNKNOWN = auto()

def detect_project_type(target_dir: str = ".") -> ProjectType:
    """
    Detects whether target_dir is a Native Android, Native iOS, React Native, or Flutter project.
    """
    target_dir = os.path.abspath(target_dir)

    # Check Flutter (pubspec.yaml + android/ or ios/)
    if os.path.isfile(os.path.join(target_dir, "pubspec.yaml")):
        return ProjectType.FLUTTER

    # Check React Native (package.json)
    if os.path.isfile(os.path.join(target_dir, "package.json")):
        try:
            with open(os.path.join(target_dir, "package.json"), "r") as f:
                content = f.read()
                if "react-native" in content:
                    return ProjectType.REACT_NATIVE
        except Exception:
            pass

    # Check Native iOS (Podfile or *.xcodeproj in target_dir)
    if os.path.isfile(os.path.join(target_dir, "Podfile")):
        return ProjectType.IOS
    for fname in os.listdir(target_dir):
        if fname.endswith(".xcodeproj") or fname.endswith(".xcworkspace"):
            return ProjectType.IOS

    # Check Native Android (build.gradle / settings.gradle / app/)
    if (os.path.isfile(os.path.join(target_dir, "build.gradle")) or os.path.isfile(os.path.join(target_dir, "build.gradle.kts"))) and os.path.isdir(os.path.join(target_dir, "app")):
        return ProjectType.ANDROID

    # Check inside subdirectories android / ios if cwd is project root
    android_sub = os.path.join(target_dir, "android")
    if os.path.isdir(android_sub):
        if os.path.isfile(os.path.join(android_sub, "build.gradle")) or os.path.isfile(os.path.join(android_sub, "build.gradle.kts")):
            if os.path.isfile(os.path.join(target_dir, "package.json")):
                return ProjectType.REACT_NATIVE
            if os.path.isfile(os.path.join(target_dir, "pubspec.yaml")):
                return ProjectType.FLUTTER
            return ProjectType.ANDROID

    return ProjectType.UNKNOWN

