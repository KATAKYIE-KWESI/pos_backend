# Re-export from utils so apps can import from here directly
from utils.permissions import IsAdmin, IsManager, IsCashier

__all__ = ["IsAdmin", "IsManager", "IsCashier"]
