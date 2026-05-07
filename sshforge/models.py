"""
SSHForge Models - Data models for SSH connections
"""

from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
import json
import uuid


class AuthType(Enum):
    """Authentication type enumeration"""
    PASSWORD = "password"
    KEY = "key"
    AGENT = "agent"
    CERTIFICATE = "certificate"


class ServerStatus(Enum):
    """Server status enumeration"""
    UNKNOWN = "unknown"
    ONLINE = "online"
    OFFLINE = "offline"
    UNREACHABLE = "unreachable"


@dataclass
class SSHConfig:
    """SSH configuration settings"""
    port: int = 22
    auth_type: str = "key"
    key_path: Optional[str] = None
    password: Optional[str] = None  # Encrypted when stored
    timeout: int = 10
    keepalive_interval: int = 30
    compression: bool = True
    x11_forwarding: bool = False
    agent_forwarding: bool = True
    strict_host_key_checking: bool = True
    user_known_hosts_file: Optional[str] = None
    identity_file: Optional[str] = None
    proxy_command: Optional[str] = None
    proxy_jump: Optional[str] = None  # Jump host alias
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SSHConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class Server:
    """Server connection configuration"""
    alias: str
    host: str
    user: str
    config: SSHConfig = field(default_factory=SSHConfig)
    group: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    description: Optional[str] = None
    status: str = "unknown"
    last_connected: Optional[str] = None
    connect_count: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    
    # Custom SSH options
    custom_options: Dict[str, str] = field(default_factory=dict)
    
    # Command aliases
    command_aliases: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "alias": self.alias,
            "host": self.host,
            "user": self.user,
            "config": self.config.to_dict(),
            "group": self.group,
            "tags": self.tags,
            "description": self.description,
            "status": self.status,
            "last_connected": self.last_connected,
            "connect_count": self.connect_count,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "custom_options": self.custom_options,
            "command_aliases": self.command_aliases,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Server":
        config_data = data.get("config", {})
        if isinstance(config_data, dict):
            config = SSHConfig.from_dict(config_data)
        else:
            config = SSHConfig()
        
        return cls(
            id=data.get("id", str(uuid.uuid4())[:8]),
            alias=data["alias"],
            host=data["host"],
            user=data["user"],
            config=config,
            group=data.get("group"),
            tags=data.get("tags", []),
            description=data.get("description"),
            status=data.get("status", "unknown"),
            last_connected=data.get("last_connected"),
            connect_count=data.get("connect_count", 0),
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat()),
            custom_options=data.get("custom_options", {}),
            command_aliases=data.get("command_aliases", {}),
        )
    
    def get_ssh_command(self) -> List[str]:
        """Generate SSH command arguments"""
        cmd = ["ssh"]
        
        # Port
        if self.config.port != 22:
            cmd.extend(["-p", str(self.config.port)])
        
        # Identity file
        if self.config.key_path:
            cmd.extend(["-i", self.config.key_path])
        elif self.config.identity_file:
            cmd.extend(["-i", self.config.identity_file])
        
        # Timeout
        cmd.extend(["-o", f"ConnectTimeout={self.config.timeout}"])
        
        # Keepalive
        cmd.extend(["-o", f"ServerAliveInterval={self.config.keepalive_interval}"])
        cmd.extend(["-o", "ServerAliveCountMax=3"])
        
        # Compression
        if self.config.compression:
            cmd.extend(["-o", "Compression=yes"])
        
        # X11 forwarding
        if self.config.x11_forwarding:
            cmd.append("-X")
        
        # Agent forwarding
        if self.config.agent_forwarding:
            cmd.extend(["-o", "ForwardAgent=yes"])
        
        # Strict host key checking
        if not self.config.strict_host_key_checking:
            cmd.extend(["-o", "StrictHostKeyChecking=no"])
        
        # User known hosts file
        if self.config.user_known_hosts_file:
            cmd.extend(["-o", f"UserKnownHostsFile={self.config.user_known_hosts_file}"])
        
        # Proxy command
        if self.config.proxy_command:
            cmd.extend(["-o", f"ProxyCommand={self.config.proxy_command}"])
        
        # Proxy jump (jump host)
        if self.config.proxy_jump:
            cmd.extend(["-J", self.config.proxy_jump])
        
        # Custom options
        for key, value in self.custom_options.items():
            cmd.extend(["-o", f"{key}={value}"])
        
        # User@Host
        cmd.append(f"{self.user}@{self.host}")
        
        return cmd
    
    def update_timestamp(self):
        """Update the updated_at timestamp"""
        self.updated_at = datetime.now().isoformat()


@dataclass
class Group:
    """Server group for organization"""
    name: str
    description: Optional[str] = None
    color: Optional[str] = None  # Terminal color code
    icon: Optional[str] = None   # Emoji or icon
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    servers: List[str] = field(default_factory=list)  # Server IDs or aliases
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "color": self.color,
            "icon": self.icon,
            "created_at": self.created_at,
            "servers": self.servers,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Group":
        return cls(
            name=data["name"],
            description=data.get("description"),
            color=data.get("color"),
            icon=data.get("icon"),
            created_at=data.get("created_at", datetime.now().isoformat()),
            servers=data.get("servers", []),
        )


@dataclass
class ConnectionHistory:
    """Connection history record"""
    server_id: str
    server_alias: str
    connected_at: str
    disconnected_at: Optional[str] = None
    duration_seconds: Optional[int] = None
    exit_code: Optional[int] = None
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConnectionHistory":
        return cls(**data)


@dataclass
class SSHForgeConfig:
    """Application configuration"""
    data_dir: str = "~/.sshforge"
    default_timeout: int = 10
    health_check_interval: int = 60
    max_history_records: int = 100
    auto_health_check: bool = True
    theme: str = "dark"
    editor: str = "vim"
    pager: str = "less"
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SSHForgeConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
