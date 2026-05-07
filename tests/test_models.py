"""
Tests for SSHForge Models
"""

import pytest
from datetime import datetime

from sshforge.models import (
    Server,
    Group,
    SSHConfig,
    ConnectionHistory,
    SSHForgeConfig,
    AuthType,
    ServerStatus,
)


class TestSSHConfig:
    """Tests for SSHConfig model"""
    
    def test_default_values(self):
        """Test default configuration values"""
        config = SSHConfig()
        assert config.port == 22
        assert config.auth_type == "key"
        assert config.key_path is None
        assert config.timeout == 10
        assert config.keepalive_interval == 30
        assert config.compression is True
    
    def test_to_dict(self):
        """Test serialization to dictionary"""
        config = SSHConfig(port=2222, key_path="~/.ssh/id_rsa")
        data = config.to_dict()
        
        assert data["port"] == 2222
        assert data["key_path"] == "~/.ssh/id_rsa"
    
    def test_from_dict(self):
        """Test deserialization from dictionary"""
        data = {
            "port": 2222,
            "auth_type": "password",
            "timeout": 30,
        }
        config = SSHConfig.from_dict(data)
        
        assert config.port == 2222
        assert config.auth_type == "password"
        assert config.timeout == 30


class TestServer:
    """Tests for Server model"""
    
    def test_default_values(self):
        """Test default server values"""
        server = Server(alias="test", host="192.168.1.1", user="admin")
        
        assert server.alias == "test"
        assert server.host == "192.168.1.1"
        assert server.user == "admin"
        assert server.status == "unknown"
        assert server.connect_count == 0
        assert server.tags == []
    
    def test_to_dict(self):
        """Test server serialization"""
        server = Server(
            alias="prod",
            host="prod.example.com",
            user="deploy",
            group="production",
            tags=["web", "api"],
        )
        data = server.to_dict()
        
        assert data["alias"] == "prod"
        assert data["host"] == "prod.example.com"
        assert data["user"] == "deploy"
        assert data["group"] == "production"
        assert data["tags"] == ["web", "api"]
    
    def test_from_dict(self):
        """Test server deserialization"""
        data = {
            "id": "abc123",
            "alias": "test",
            "host": "test.local",
            "user": "root",
            "config": {"port": 2222},
            "group": "dev",
            "tags": ["test"],
        }
        server = Server.from_dict(data)
        
        assert server.id == "abc123"
        assert server.alias == "test"
        assert server.host == "test.local"
        assert server.config.port == 2222
        assert server.group == "dev"
    
    def test_get_ssh_command(self):
        """Test SSH command generation"""
        server = Server(
            alias="test",
            host="192.168.1.1",
            user="admin",
            config=SSHConfig(port=2222, key_path="~/.ssh/id_rsa"),
        )
        cmd = server.get_ssh_command()
        
        assert "ssh" in cmd
        assert "-p" in cmd
        assert "2222" in cmd
        assert "-i" in cmd
        assert "~/.ssh/id_rsa" in cmd
        assert "admin@192.168.1.1" in cmd
    
    def test_update_timestamp(self):
        """Test timestamp update"""
        server = Server(alias="test", host="host", user="user")
        old_time = server.updated_at
        
        server.update_timestamp()
        
        assert server.updated_at != old_time


class TestGroup:
    """Tests for Group model"""
    
    def test_default_values(self):
        """Test default group values"""
        group = Group(name="production")
        
        assert group.name == "production"
        assert group.description is None
        assert group.servers == []
    
    def test_to_dict(self):
        """Test group serialization"""
        group = Group(
            name="staging",
            description="Staging servers",
            color="blue",
            servers=["server1", "server2"],
        )
        data = group.to_dict()
        
        assert data["name"] == "staging"
        assert data["description"] == "Staging servers"
        assert data["servers"] == ["server1", "server2"]
    
    def test_from_dict(self):
        """Test group deserialization"""
        data = {
            "name": "dev",
            "description": "Development servers",
            "color": "green",
        }
        group = Group.from_dict(data)
        
        assert group.name == "dev"
        assert group.description == "Development servers"
        assert group.color == "green"


class TestConnectionHistory:
    """Tests for ConnectionHistory model"""
    
    def test_default_values(self):
        """Test default history values"""
        history = ConnectionHistory(
            server_id="abc123",
            server_alias="test",
            connected_at="2024-01-01T12:00:00",
        )
        
        assert history.server_id == "abc123"
        assert history.disconnected_at is None
        assert history.duration_seconds is None
    
    def test_to_dict(self):
        """Test history serialization"""
        history = ConnectionHistory(
            server_id="abc123",
            server_alias="test",
            connected_at="2024-01-01T12:00:00",
            disconnected_at="2024-01-01T12:30:00",
            duration_seconds=1800,
            exit_code=0,
        )
        data = history.to_dict()
        
        assert data["server_id"] == "abc123"
        assert data["duration_seconds"] == 1800
        assert data["exit_code"] == 0


class TestSSHForgeConfig:
    """Tests for SSHForgeConfig model"""
    
    def test_default_values(self):
        """Test default config values"""
        config = SSHForgeConfig()
        
        assert config.data_dir == "~/.sshforge"
        assert config.default_timeout == 10
        assert config.max_history_records == 100
        assert config.auto_health_check is True
    
    def test_to_dict(self):
        """Test config serialization"""
        config = SSHForgeConfig(
            data_dir="/custom/path",
            default_timeout=30,
            theme="light",
        )
        data = config.to_dict()
        
        assert data["data_dir"] == "/custom/path"
        assert data["default_timeout"] == 30
        assert data["theme"] == "light"
