"""
SSHForge Health Checker - Server health monitoring
"""

import socket
import subprocess
import time
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from .models import Server, ServerStatus


class HealthChecker:
    """Check server health and connectivity"""
    
    def __init__(self, forge, timeout: int = 5):
        self.forge = forge
        self.timeout = timeout
        self._results_cache: Dict[str, Tuple[bool, float, str]] = {}
        self._last_check: Dict[str, float] = {}
    
    def check_server(self, server: Server, use_cache: bool = True,
                     cache_ttl: int = 60) -> Tuple[bool, float, str]:
        """
        Check if a server is reachable
        
        Args:
            server: Server to check
            use_cache: Whether to use cached results
            cache_ttl: Cache time-to-live in seconds
        
        Returns:
            Tuple of (is_reachable, latency_ms, message)
        """
        # Check cache
        if use_cache and server.id in self._results_cache:
            last_check = self._last_check.get(server.id, 0)
            if time.time() - last_check < cache_ttl:
                return self._results_cache[server.id]
        
        # Try TCP connection first (faster)
        is_reachable, latency = self._tcp_check(server)
        
        if is_reachable:
            message = f"Server is reachable (latency: {latency:.1f}ms)"
            server.status = "online"
        else:
            # Try SSH banner check
            is_reachable, latency, message = self._ssh_banner_check(server)
            if is_reachable:
                server.status = "online"
            else:
                server.status = "offline"
        
        result = (is_reachable, latency, message)
        self._results_cache[server.id] = result
        self._last_check[server.id] = time.time()
        
        return result
    
    def _tcp_check(self, server: Server) -> Tuple[bool, float]:
        """Check TCP connectivity"""
        start_time = time.time()
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            result = sock.connect_ex((server.host, server.config.port))
            sock.close()
            
            latency = (time.time() - start_time) * 1000
            return (result == 0, latency)
            
        except socket.gaierror:
            return (False, 0)
        except socket.timeout:
            return (False, self.timeout * 1000)
        except Exception:
            return (False, 0)
    
    def _ssh_banner_check(self, server: Server) -> Tuple[bool, float, str]:
        """Check SSH banner"""
        start_time = time.time()
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            sock.connect((server.host, server.config.port))
            
            # Try to receive SSH banner
            banner = sock.recv(1024).decode('utf-8', errors='ignore')
            sock.close()
            
            latency = (time.time() - start_time) * 1000
            
            if banner.startswith('SSH-'):
                return (True, latency, f"SSH server: {banner.strip()}")
            else:
                return (False, latency, "Port open but no SSH banner")
                
        except socket.gaierror as e:
            return (False, 0, f"DNS resolution failed: {str(e)}")
        except socket.timeout:
            return (False, self.timeout * 1000, "Connection timed out")
        except ConnectionRefusedError:
            return (False, 0, "Connection refused")
        except Exception as e:
            return (False, 0, str(e))
    
    def check_all(self, servers: Optional[List[Server]] = None,
                  parallel: bool = True, max_workers: int = 10) -> Dict[str, Tuple[bool, float, str]]:
        """
        Check health of all servers
        
        Args:
            servers: List of servers to check (all if None)
            parallel: Whether to check in parallel
            max_workers: Maximum parallel workers
        
        Returns:
            Dict mapping server ID to health check result
        """
        if servers is None:
            servers = self.forge.list_servers()
        
        results = {}
        
        if parallel:
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_server = {
                    executor.submit(self.check_server, server, False): server
                    for server in servers
                }
                
                for future in as_completed(future_to_server):
                    server = future_to_server[future]
                    try:
                        results[server.id] = future.result()
                    except Exception as e:
                        results[server.id] = (False, 0, str(e))
        else:
            for server in servers:
                results[server.id] = self.check_server(server, False)
        
        # Save updated server statuses
        self.forge._save_servers()
        
        return results
    
    def get_server_info(self, server: Server) -> Dict:
        """
        Get detailed server information via SSH
        
        Args:
            server: Server to query
        
        Returns:
            Dict with server information
        """
        info = {
            "hostname": None,
            "os": None,
            "kernel": None,
            "uptime": None,
            "cpu": None,
            "memory": None,
            "disk": None,
        }
        
        # Commands to gather info
        commands = {
            "hostname": "hostname",
            "os": "cat /etc/os-release 2>/dev/null | grep PRETTY_NAME | cut -d'\"' -f2 || uname -s",
            "kernel": "uname -r",
            "uptime": "uptime -p 2>/dev/null || uptime",
            "cpu": "nproc",
            "memory": "free -h | grep Mem | awk '{print $2}'",
            "disk": "df -h / | tail -1 | awk '{print $2}'",
        }
        
        try:
            # Build SSH command
            ssh_cmd = server.get_ssh_command()
            
            for key, cmd in commands.items():
                try:
                    full_cmd = ssh_cmd + [cmd]
                    result = subprocess.run(
                        full_cmd,
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    if result.returncode == 0:
                        info[key] = result.stdout.strip()
                except Exception:
                    pass
                    
        except Exception:
            pass
        
        return info
    
    def ping_check(self, server: Server, count: int = 3) -> Tuple[bool, float, float]:
        """
        Ping a server
        
        Args:
            server: Server to ping
            count: Number of ping packets
        
        Returns:
            Tuple of (success, avg_latency_ms, packet_loss_percent)
        """
        try:
            # Use system ping command
            cmd = ["ping", "-c", str(count), "-W", str(self.timeout), server.host]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=count * self.timeout + 5)
            
            if result.returncode == 0:
                # Parse latency from output
                import re
                match = re.search(r'rtt min/avg/max/mdev = [\d.]+/([\d.]+)/', result.stdout)
                if match:
                    latency = float(match.group(1))
                else:
                    latency = 0
                
                # Parse packet loss
                match = re.search(r'(\d+)% packet loss', result.stdout)
                if match:
                    loss = float(match.group(1))
                else:
                    loss = 0
                
                return (True, latency, loss)
            else:
                return (False, 0, 100)
                
        except Exception:
            return (False, 0, 100)
    
    def clear_cache(self):
        """Clear health check cache"""
        self._results_cache.clear()
        self._last_check.clear()
    
    def get_status_summary(self, servers: Optional[List[Server]] = None) -> Dict[str, int]:
        """
        Get summary of server statuses
        
        Args:
            servers: List of servers (all if None)
        
        Returns:
            Dict with count of each status
        """
        if servers is None:
            servers = self.forge.list_servers()
        
        summary = {
            "online": 0,
            "offline": 0,
            "unknown": 0,
            "total": len(servers),
        }
        
        for server in servers:
            status = server.status.lower()
            if status in summary:
                summary[status] += 1
            else:
                summary["unknown"] += 1
        
        return summary
