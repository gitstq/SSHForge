"""
SSHForge Core - Main application core
"""

from typing import Dict, List, Optional, Any
from pathlib import Path
import json
import os
import shutil

from .models import Server, Group, SSHForgeConfig, ConnectionHistory, SSHConfig


class SSHForge:
    """Main SSHForge application class"""
    
    def __init__(self, config_dir: Optional[str] = None):
        self.config_dir = Path(config_dir or "~/.sshforge").expanduser()
        self.config_file = self.config_dir / "config.json"
        self.servers_file = self.config_dir / "servers.json"
        self.groups_file = self.config_dir / "groups.json"
        self.history_file = self.config_dir / "history.json"
        
        self.config: SSHForgeConfig = SSHForgeConfig()
        self.servers: Dict[str, Server] = {}
        self.groups: Dict[str, Group] = {}
        self.history: List[ConnectionHistory] = []
        
        self._ensure_config_dir()
        self._load_all()
    
    def _ensure_config_dir(self):
        """Ensure configuration directory exists"""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Set secure permissions
        os.chmod(self.config_dir, 0o700)
    
    def _load_all(self):
        """Load all configuration and data"""
        self._load_config()
        self._load_servers()
        self._load_groups()
        self._load_history()
    
    def _load_config(self):
        """Load application configuration"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.config = SSHForgeConfig.from_dict(data)
            except (json.JSONDecodeError, KeyError):
                self.config = SSHForgeConfig()
    
    def _save_config(self):
        """Save application configuration"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config.to_dict(), f, indent=2, ensure_ascii=False)
        os.chmod(self.config_file, 0o600)
    
    def _load_servers(self):
        """Load servers configuration"""
        if self.servers_file.exists():
            try:
                with open(self.servers_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.servers = {
                    s["id"]: Server.from_dict(s) 
                    for s in data.get("servers", [])
                }
                # Also index by alias
                for server in self.servers.values():
                    self.servers[server.alias] = server
            except (json.JSONDecodeError, KeyError):
                self.servers = {}
    
    def _save_servers(self):
        """Save servers configuration"""
        # Only save unique servers by ID
        unique_servers = {s.id: s for s in self.servers.values() if hasattr(s, 'id')}
        data = {
            "servers": [s.to_dict() for s in unique_servers.values()]
        }
        with open(self.servers_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.chmod(self.servers_file, 0o600)
    
    def _load_groups(self):
        """Load groups configuration"""
        if self.groups_file.exists():
            try:
                with open(self.groups_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.groups = {
                    g["name"]: Group.from_dict(g)
                    for g in data.get("groups", [])
                }
            except (json.JSONDecodeError, KeyError):
                self.groups = {}
    
    def _save_groups(self):
        """Save groups configuration"""
        data = {
            "groups": [g.to_dict() for g in self.groups.values()]
        }
        with open(self.groups_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _load_history(self):
        """Load connection history"""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.history = [
                    ConnectionHistory.from_dict(h) 
                    for h in data.get("history", [])
                ]
            except (json.JSONDecodeError, KeyError):
                self.history = []
    
    def _save_history(self):
        """Save connection history"""
        # Keep only last N records
        max_records = self.config.max_history_records
        self.history = self.history[-max_records:]
        
        data = {
            "history": [h.to_dict() for h in self.history]
        }
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    # Server Management
    def add_server(self, server: Server) -> bool:
        """Add a new server"""
        if server.alias in self.servers:
            return False
        
        self.servers[server.id] = server
        self.servers[server.alias] = server
        self._save_servers()
        return True
    
    def update_server(self, server: Server) -> bool:
        """Update an existing server"""
        if server.id not in self.servers:
            return False
        
        # Remove old alias if changed
        old_server = self.servers[server.id]
        if old_server.alias != server.alias:
            if old_server.alias in self.servers:
                del self.servers[old_server.alias]
        
        server.update_timestamp()
        self.servers[server.id] = server
        self.servers[server.alias] = server
        self._save_servers()
        return True
    
    def remove_server(self, server_id: str) -> bool:
        """Remove a server by ID or alias"""
        if server_id not in self.servers:
            return False
        
        server = self.servers[server_id]
        
        # Remove from both ID and alias indexes
        if server.id in self.servers:
            del self.servers[server.id]
        if server.alias in self.servers:
            del self.servers[server.alias]
        
        self._save_servers()
        return True
    
    def get_server(self, identifier: str) -> Optional[Server]:
        """Get a server by ID or alias"""
        return self.servers.get(identifier)
    
    def list_servers(self, group: Optional[str] = None, tag: Optional[str] = None) -> List[Server]:
        """List all servers, optionally filtered"""
        # Get unique servers by ID
        unique_servers = {s.id: s for s in self.servers.values() if hasattr(s, 'id')}
        servers = list(unique_servers.values())
        
        if group:
            servers = [s for s in servers if s.group == group]
        
        if tag:
            servers = [s for s in servers if tag in s.tags]
        
        return sorted(servers, key=lambda s: s.alias)
    
    # Group Management
    def add_group(self, group: Group) -> bool:
        """Add a new group"""
        if group.name in self.groups:
            return False
        
        self.groups[group.name] = group
        self._save_groups()
        return True
    
    def update_group(self, group: Group) -> bool:
        """Update an existing group"""
        if group.name not in self.groups:
            return False
        
        self.groups[group.name] = group
        self._save_groups()
        return True
    
    def remove_group(self, name: str) -> bool:
        """Remove a group"""
        if name not in self.groups:
            return False
        
        del self.groups[name]
        self._save_groups()
        return True
    
    def list_groups(self) -> List[Group]:
        """List all groups"""
        return sorted(self.groups.values(), key=lambda g: g.name)
    
    # History Management
    def add_history(self, record: ConnectionHistory):
        """Add a connection history record"""
        self.history.append(record)
        self._save_history()
    
    def get_history(self, server_id: Optional[str] = None, limit: int = 50) -> List[ConnectionHistory]:
        """Get connection history"""
        history = self.history
        if server_id:
            history = [h for h in history if h.server_id == server_id]
        return history[-limit:]
    
    # Import/Export
    def import_from_ssh_config(self, config_path: Optional[str] = None):
        """Import servers from SSH config file"""
        config_path = Path(config_path or "~/.ssh/config").expanduser()
        if not config_path.exists():
            return 0
        
        imported = 0
        current_host = None
        current_config = {}
        
        with open(config_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                if line.lower().startswith('host '):
                    # Save previous host
                    if current_host and current_config.get('hostname'):
                        server = Server(
                            alias=current_host,
                            host=current_config['hostname'],
                            user=current_config.get('user', os.environ.get('USER', 'root')),
                            config=SSHConfig(
                                port=int(current_config.get('port', 22)),
                                key_path=current_config.get('identityfile'),
                                proxy_jump=current_config.get('proxyjump'),
                            )
                        )
                        if self.add_server(server):
                            imported += 1
                    
                    # Start new host
                    parts = line.split()
                    current_host = parts[1] if len(parts) > 1 else None
                    current_config = {}
                else:
                    # Parse host options
                    parts = line.split(None, 1)
                    if len(parts) == 2:
                        key = parts[0].lower()
                        value = parts[1]
                        current_config[key] = value
        
        # Save last host
        if current_host and current_config.get('hostname'):
            server = Server(
                alias=current_host,
                host=current_config['hostname'],
                user=current_config.get('user', os.environ.get('USER', 'root')),
                config=SSHConfig(
                    port=int(current_config.get('port', 22)),
                    key_path=current_config.get('identityfile'),
                    proxy_jump=current_config.get('proxyjump'),
                )
            )
            if self.add_server(server):
                imported += 1
        
        return imported
    
    def export_to_ssh_config(self, output_path: Optional[str] = None) -> str:
        """Export servers to SSH config format"""
        lines = ["# Generated by SSHForge", ""]
        
        unique_servers = {s.id: s for s in self.servers.values() if hasattr(s, 'id')}
        
        for server in sorted(unique_servers.values(), key=lambda s: s.alias):
            lines.append(f"Host {server.alias}")
            lines.append(f"    HostName {server.host}")
            lines.append(f"    User {server.user}")
            
            if server.config.port != 22:
                lines.append(f"    Port {server.config.port}")
            
            if server.config.key_path:
                lines.append(f"    IdentityFile {server.config.key_path}")
            
            if server.config.proxy_jump:
                lines.append(f"    ProxyJump {server.config.proxy_jump}")
            
            if server.config.proxy_command:
                lines.append(f"    ProxyCommand {server.config.proxy_command}")
            
            for key, value in server.custom_options.items():
                lines.append(f"    {key} {value}")
            
            lines.append("")
        
        content = "\n".join(lines)
        
        if output_path:
            output_file = Path(output_path).expanduser()
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'w') as f:
                f.write(content)
        
        return content
    
    def export_to_json(self, output_path: Optional[str] = None) -> str:
        """Export servers to JSON format"""
        unique_servers = {s.id: s for s in self.servers.values() if hasattr(s, 'id')}
        
        data = {
            "servers": [s.to_dict() for s in unique_servers.values()],
            "groups": [g.to_dict() for g in self.groups.values()],
            "exported_at": __import__('datetime').datetime.now().isoformat(),
        }
        
        content = json.dumps(data, indent=2, ensure_ascii=False)
        
        if output_path:
            output_file = Path(output_path).expanduser()
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'w') as f:
                f.write(content)
        
        return content
    
    def import_from_json(self, json_path: str) -> int:
        """Import servers from JSON file"""
        json_file = Path(json_path).expanduser()
        if not json_file.exists():
            return 0
        
        imported = 0
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for server_data in data.get("servers", []):
            server = Server.from_dict(server_data)
            if self.add_server(server):
                imported += 1
        
        for group_data in data.get("groups", []):
            group = Group.from_dict(group_data)
            self.add_group(group)
        
        return imported
