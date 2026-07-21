from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BasePlatformInstaller(ABC):
    """Abstract base class for platform-specific installers."""

    @property
    @abstractmethod
    def platform_name(self) -> str:
        """Unique identifier of platform (e.g. 'android', 'react-native', 'flutter')."""
        pass

    @abstractmethod
    def install(self, bundle_path: str, target_dir: str = ".") -> bool:
        """Installs model bundle into target mobile project."""
        pass

    @abstractmethod
    def remove(self, model_name: str, target_dir: str = ".", dry_run: bool = False) -> Dict[str, List[str]]:
        """Removes model files and unlinks references from target mobile project."""
        pass
