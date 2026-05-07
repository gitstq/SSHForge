"""
SSHForge Connection Manager - SSH connection management
"""

import os
import sys
import subprocess
import signal
import time
from typing import Optional, List, Dict, Any
from datetime import datetime

from .models import Server, ConnectionHistory, SSHConfig


class ConnectionManager:
    """Manage SSH connections"""
    
    def __init__(self, forge):
        self.forge = forge
        self.active_connections: Dict[str, subprocess.Popen] = {}
    
    def connect(self, server: Server, command: Optional[str] = None, 
                interactive: bool = True) -> int:
        """
        Connect to a server
        
        Args:
            server: Server to connect to
            command: Optional command to execute
            interactive: Whether to run interactively
        
        Returns:
            Exit code of the SSH session
        """
        # Build SSH command
        ssh_cmd = server.get_ssh_command()
        
        if command:
            ssh_cmd.append(command)
        
        # Record connection start
        history = ConnectionHistory(
            server_id=server.id,
            server_alias=server.alias,
            connected_at=datetime.now().isoformat(),
        )
        
        start_time = time.time()
        exit_code = 0
        error_message = None
        
        try:
            if interactive:
                # Run interactively in terminal
                exit_code = self._run_interactive(ssh_cmd)
            else:
                # Run and capture output
                result = subprocess.run(
                    ssh_cmd,
                    capture_output=True,
                    text=True,
                    timeout=server.config.timeout
                )
                exit_code = result.returncode
                if result.stderr:
                    error_message = result.stderr
            
            # Update server stats
            server.connect_count += 1
            server.last_connected = datetime.now().isoformat()
            server.status = "online" if exit_code == 0 else "offline"
            self.forge._save_servers()
            
        except subprocess.TimeoutExpired:
            exit_code = -1
            error_message = "Connection timed out"
            server.status = "unreachable"
        except KeyboardInterrupt:
            exit_code = 130
            error_message = "Connection interrupted by user"
        except Exception as e:
            exit_code = -1
            error_message = str(e)
            server.status = "unreachable"
        
        # Record connection end
        end_time = time.time()
        history.disconnected_at = datetime.now().isoformat()
        history.duration_seconds = int(end_time - start_time)
        history.exit_code = exit_code
        history.error_message = error_message
        
        self.forge.add_history(history)
        
        return exit_code
    
    def _run_interactive(self, cmd: List[str]) -> int:
        """Run command interactively"""
        # Save original terminal settings
        import termios
        import tty
        
        old_settings = termios.tcgetattr(sys.stdin.fileno())
        
        try:
            # Create process
            proc = subprocess.Popen(
                cmd,
                stdin=sys.stdin,
                stdout=sys.stdout,
                stderr=sys.stderr,
                preexec_fn=os.setsid,
            )
            
            # Store active connection
            self.active_connections[str(proc.pid)] = proc
            
            # Wait for completion
            proc.wait()
            return proc.returncode
            
        finally:
            # Restore terminal settings
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_settings)
            
            # Remove from active connections
            if str(proc.pid) in self.active_connections:
                del self.active_connections[str(proc.pid)]
    
    def connect_with_jump(self, server: Server, jump_server: Server, 
                          command: Optional[str] = None) -> int:
        """
        Connect to a server through a jump host
        
        Args:
            server: Target server
            jump_server: Jump host server
            command: Optional command to execute
        
        Returns:
            Exit code
        """
        # Create a temporary server config with jump host
        temp_server = Server(
            alias=server.alias,
            host=server.host,
            user=server.user,
            config=SSHConfig(
                port=server.config.port,
                key_path=server.config.key_path,
                timeout=server.config.timeout,
                keepalive_interval=server.config.keepalive_interval,
                compression=server.config.compression,
                x11_forwarding=server.config.x11_forwarding,
                agent_forwarding=server.config.agent_forwarding,
                proxy_jump=f"{jump_server.user}@{jump_server.host}:{jump_server.config.port}",
            ),
            tags=server.tags,
            description=server.description,
        )
        
        return self.connect(temp_server, command)
    
    def copy_file(self, server: Server, local_path: str, remote_path: str,
                  direction: str = "upload") -> bool:
        """
        Copy file to/from server using SCP
        
        Args:
            server: Target server
            local_path: Local file path
            remote_path: Remote file path
            direction: "upload" or "download"
        
        Returns:
            True if successful
        """
        scp_cmd = ["scp"]
        
        # Port
        if server.config.port != 22:
            scp_cmd.extend(["-P", str(server.config.port)])
        
        # Identity file
        if server.config.key_path:
            scp_cmd.extend(["-i", server.config.key_path])
        
        # Timeout
        scp_cmd.extend(["-o", f"ConnectTimeout={server.config.timeout}"])
        
        # Recursive for directories
        scp_cmd.append("-r")
        
        # Compression
        if server.config.compression:
            scp_cmd.append("-C")
        
        # Source and destination
        remote = f"{server.user}@{server.host}:{remote_path}"
        
        if direction == "upload":
            scp_cmd.extend([local_path, remote])
        else:
            scp_cmd.extend([remote, local_path])
        
        try:
            result = subprocess.run(scp_cmd, capture_output=True, text=True)
            return result.returncode == 0
        except Exception:
            return False
    
    def execute_command(self, server: Server, command: str, 
                        timeout: int = 30) -> tuple:
        """
        Execute a command on a server and return output
        
        Args:
            server: Target server
            command: Command to execute
            timeout: Command timeout
        
        Returns:
            Tuple of (exit_code, stdout, stderr)
        """
        ssh_cmd = server.get_ssh_command()
        ssh_cmd.append(command)
        
        try:
            result = subprocess.run(
                ssh_cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return (result.returncode, result.stdout, result.stderr)
        except subprocess.TimeoutExpired:
            return (-1, "", "Command timed out")
        except Exception as e:
            return (-1, "", str(e))
    
    def tunnel(self, server: Server, local_port: int, remote_host: str, 
               remote_port: int) -> subprocess.Popen:
        """
        Create an SSH tunnel
        
        Args:
            server: Server to tunnel through
            local_port: Local port to bind
            remote_host: Remote host to connect to
            remote_port: Remote port to connect to
        
        Returns:
            Process handle for the tunnel
        """
        ssh_cmd = server.get_ssh_command()
        
        # Add tunnel options
        ssh_cmd.extend([
            "-N",  # No remote command
            "-L", f"{local_port}:{remote_host}:{remote_port}",
        ])
        
        proc = subprocess.Popen(
            ssh_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        
        return proc
    
    def port_forward(self, server: Server, local_port: int, 
                     remote_port: int) -> subprocess.Popen:
        """
        Create local port forwarding
        
        Args:
            server: Server to forward through
            local_port: Local port
            remote_port: Remote port on server
        
        Returns:
            Process handle
        """
        return self.tunnel(server, local_port, "localhost", remote_port)
    
    def kill_connection(self, pid: str) -> bool:
        """Kill an active connection"""
        if pid in self.active_connections:
            proc = self.active_connections[pid]
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
                return True
            except Exception:
                return False
        return False
    
    def list_active(self) -> List[Dict[str, Any]]:
        """List all active connections"""
        result = []
        for pid, proc in self.active_connections.items():
            result.append({
                "pid": pid,
                "status": "running" if proc.poll() is None else "finished",
                "return_code": proc.returncode,
            })
        return result
