"""
Tests for SSHForge Core
"""

import pytest
import tempfile
import shutil
import os
import json
from pathlib import Path

from sshforge.core import SSHForge
from sshforge.models import Server, Group, SSHConfig


class TestSSHForge:
    """Tests for SSHForge core"""
    
    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for testing"""
        tmpdir = tempfile.mkdtemp()
        yield tmpdir
        shutil.rmtree(tmpdir, ignore_errors=True)
    
    @pytest.fixture
    def forge(self, temp_dir):
        """Create SSHForge instance with temp directory"""
        return SSHForge(config_dir=temp_dir)
    
    def test_initialization(self, forge):
        """Test SSHForge initialization"""
        assert forge.config is not None
        assert forge.servers == {}
        assert forge.groups == {}
        assert forge.history == []
    
    def test_add_server(self, forge):
        """Test adding a server"""
        server = Server(
            alias="test-server",
            host="192.168.1.100",
            user="admin",
        )
        
        result = forge.add_server(server)
        
        assert result is True
        assert "test-server" in forge.servers
        assert len(forge.servers) == 2  # ID + alias
    
    def test_add_duplicate_server(self, forge):
        """Test adding duplicate server"""
        server1 = Server(alias="test", host="192.168.1.1", user="admin")
        server2 = Server(alias="test", host="192.168.1.2", user="root")
        
        forge.add_server(server1)
        result = forge.add_server(server2)
        
        assert result is False
    
    def test_get_server(self, forge):
        """Test getting a server"""
        server = Server(alias="my-server", host="192.168.1.1", user="admin")
        forge.add_server(server)
        
        retrieved = forge.get_server("my-server")
        
        assert retrieved is not None
        assert retrieved.alias == "my-server"
        assert retrieved.host == "192.168.1.1"
    
    def test_remove_server(self, forge):
        """Test removing a server"""
        server = Server(alias="to-remove", host="192.168.1.1", user="admin")
        forge.add_server(server)
        
        result = forge.remove_server("to-remove")
        
        assert result is True
        assert forge.get_server("to-remove") is None
    
    def test_list_servers(self, forge):
        """Test listing servers"""
        servers = [
            Server(alias="server1", host="192.168.1.1", user="admin"),
            Server(alias="server2", host="192.168.1.2", user="root"),
            Server(alias="server3", host="192.168.1.3", user="user", group="prod"),
        ]
        
        for s in servers:
            forge.add_server(s)
        
        all_servers = forge.list_servers()
        assert len(all_servers) == 3
    
    def test_list_servers_by_group(self, forge):
        """Test filtering servers by group"""
        forge.add_server(Server(alias="s1", host="h1", user="u1", group="prod"))
        forge.add_server(Server(alias="s2", host="h2", user="u2", group="prod"))
        forge.add_server(Server(alias="s3", host="h3", user="u3", group="dev"))
        
        prod_servers = forge.list_servers(group="prod")
        
        assert len(prod_servers) == 2
    
    def test_list_servers_by_tag(self, forge):
        """Test filtering servers by tag"""
        forge.add_server(Server(alias="s1", host="h1", user="u1", tags=["web", "api"]))
        forge.add_server(Server(alias="s2", host="h2", user="u2", tags=["db"]))
        forge.add_server(Server(alias="s3", host="h3", user="u3", tags=["web"]))
        
        web_servers = forge.list_servers(tag="web")
        
        assert len(web_servers) == 2
    
    def test_add_group(self, forge):
        """Test adding a group"""
        group = Group(name="production", description="Production servers")
        
        result = forge.add_group(group)
        
        assert result is True
        assert "production" in forge.groups
    
    def test_remove_group(self, forge):
        """Test removing a group"""
        group = Group(name="temp")
        forge.add_group(group)
        
        result = forge.remove_group("temp")
        
        assert result is True
        assert "temp" not in forge.groups
    
    def test_export_to_json(self, forge, temp_dir):
        """Test exporting to JSON"""
        forge.add_server(Server(alias="s1", host="192.168.1.1", user="admin"))
        
        output_path = os.path.join(temp_dir, "export.json")
        content = forge.export_to_json(output_path)
        
        assert os.path.exists(output_path)
        
        # Verify content
        with open(output_path, 'r') as f:
            data = json.load(f)
        
        assert "servers" in data
        assert len(data["servers"]) == 1
    
    def test_import_from_json(self, forge, temp_dir):
        """Test importing from JSON"""
        # Create test JSON file
        json_path = os.path.join(temp_dir, "import.json")
        data = {
            "servers": [
                {
                    "alias": "imported1",
                    "host": "10.0.0.1",
                    "user": "admin",
                },
                {
                    "alias": "imported2",
                    "host": "10.0.0.2",
                    "user": "root",
                }
            ],
            "groups": []
        }
        
        with open(json_path, 'w') as f:
            json.dump(data, f)
        
        count = forge.import_from_json(json_path)
        
        assert count == 2
        assert forge.get_server("imported1") is not None
        assert forge.get_server("imported2") is not None


class TestSSHConfigImport:
    """Tests for SSH config import"""
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory"""
        tmpdir = tempfile.mkdtemp()
        yield tmpdir
        shutil.rmtree(tmpdir, ignore_errors=True)
    
    @pytest.fixture
    def forge(self, temp_dir):
        """Create SSHForge instance"""
        return SSHForge(config_dir=temp_dir)
    
    def test_import_from_ssh_config(self, forge, temp_dir):
        """Test importing from SSH config file"""
        # Create test SSH config
        config_path = os.path.join(temp_dir, "config")
        config_content = """
Host server1
    HostName 192.168.1.10
    User admin
    Port 22

Host server2
    HostName 192.168.1.20
    User root
    Port 2222
    IdentityFile ~/.ssh/id_rsa2
"""
        with open(config_path, 'w') as f:
            f.write(config_content)
        
        count = forge.import_from_ssh_config(config_path)
        
        assert count == 2
        assert forge.get_server("server1") is not None
        assert forge.get_server("server2") is not None
