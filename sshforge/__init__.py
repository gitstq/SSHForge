"""
SSHForge - Lightweight SSH Connection Intelligent Management Engine CLI
轻量级SSH连接智能管理引擎CLI

A zero-dependency SSH connection manager with TUI interface, 
smart grouping, health checks, and multi-format export support.
"""

__version__ = "1.0.0"
__author__ = "SSHForge Team"
__description__ = "Lightweight SSH Connection Intelligent Management Engine CLI"

from .core import SSHForge
from .models import Server, Group, SSHConfig
from .manager import ConnectionManager
from .health import HealthChecker
from .tui import run_tui

__all__ = [
    "SSHForge",
    "Server", 
    "Group",
    "SSHConfig",
    "ConnectionManager",
    "HealthChecker",
    "run_tui",
]
