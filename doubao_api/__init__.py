# doubao_api 包初始化文件

from .core import DoubaoAPI
from .config import load_config

__version__ = "1.0.0"
__all__ = ["DoubaoAPI", "load_config"]
