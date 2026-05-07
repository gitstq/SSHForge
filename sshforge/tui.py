"""
SSHForge TUI - Terminal User Interface
"""

import os
import sys
import time
from typing import Optional, List, Dict, Any
from datetime import datetime

# Simple TUI without external dependencies
try:
    import curses
    HAS_CURSES = True
except ImportError:
    HAS_CURSES = False


class Colors:
    """ANSI color codes"""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    
    # Background colors
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    
    # Status colors
    ONLINE = GREEN
    OFFLINE = RED
    UNKNOWN = YELLOW


class SimpleTUI:
    """Simple terminal UI without curses dependency"""
    
    def __init__(self, forge):
        self.forge = forge
        self.selected_index = 0
        self.servers: List = []
        self.filtered_servers: List = []
        self.search_query = ""
        self.current_group = None
        self.show_help = False
        self.message = ""
        self.message_type = "info"
        self.running = True
    
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def print_header(self):
        """Print application header"""
        width = self.get_terminal_width()
        
        # Title
        title = "🔐 SSHForge - SSH Connection Manager"
        print(f"{Colors.BOLD}{Colors.CYAN}{title.center(width)}{Colors.RESET}")
        print(f"{Colors.DIM}{'─' * width}{Colors.RESET}")
        
        # Status bar
        servers = self.forge.list_servers()
        online = sum(1 for s in servers if s.status == "online")
        offline = sum(1 for s in servers if s.status == "offline")
        unknown = sum(1 for s in servers if s.status == "unknown")
        
        status_bar = f"📊 {len(servers)} servers | {Colors.GREEN}●{Colors.RESET} {online} online | {Colors.RED}●{Colors.RESET} {offline} offline | {Colors.YELLOW}●{Colors.RESET} {unknown} unknown"
        print(status_bar)
        
        # Search bar
        if self.search_query:
            print(f"{Colors.YELLOW}🔍 Search: {self.search_query}{Colors.RESET}")
        
        print(f"{Colors.DIM}{'─' * width}{Colors.RESET}")
    
    def print_server_list(self):
        """Print server list"""
        self.servers = self.forge.list_servers(group=self.current_group)
        
        # Apply search filter
        if self.search_query:
            query = self.search_query.lower()
            self.filtered_servers = [
                s for s in self.servers
                if query in s.alias.lower() or 
                   query in s.host.lower() or
                   query in s.user.lower() or
                   any(query in t.lower() for t in s.tags)
            ]
        else:
            self.filtered_servers = self.servers
        
        if not self.filtered_servers:
            print(f"\n{Colors.DIM}No servers found. Press 'a' to add a new server.{Colors.RESET}")
            return
        
        # Print column headers
        print(f"\n{Colors.BOLD}{'#':<4} {'Status':<8} {'Alias':<20} {'Host':<25} {'User':<15} {'Group':<12}{Colors.RESET}")
        print(f"{Colors.DIM}{'─' * 90}{Colors.RESET}")
        
        for i, server in enumerate(self.filtered_servers):
            # Status indicator
            if server.status == "online":
                status = f"{Colors.GREEN}● online{Colors.RESET}"
            elif server.status == "offline":
                status = f"{Colors.RED}● offline{Colors.RESET}"
            else:
                status = f"{Colors.YELLOW}● unknown{Colors.RESET}"
            
            # Highlight selected
            if i == self.selected_index:
                line = f"{Colors.BG_BLUE}{Colors.WHITE}"
            else:
                line = ""
            
            # Format line
            alias = server.alias[:18] + ".." if len(server.alias) > 20 else server.alias
            host = server.host[:23] + ".." if len(server.host) > 25 else server.host
            user = server.user[:13] + ".." if len(server.user) > 15 else server.user
            group = server.group[:10] + ".." if server.group and len(server.group) > 12 else (server.group or "-")
            
            print(f"{line}{i+1:<4} {status:<17} {alias:<20} {host:<25} {user:<15} {group:<12}{Colors.RESET}")
    
    def print_server_details(self):
        """Print selected server details"""
        if not self.filtered_servers:
            return
        
        server = self.filtered_servers[self.selected_index]
        
        print(f"\n{Colors.DIM}{'─' * 90}{Colors.RESET}")
        print(f"{Colors.BOLD}📋 Server Details:{Colors.RESET}")
        print(f"  Alias:       {Colors.CYAN}{server.alias}{Colors.RESET}")
        print(f"  Host:        {server.host}")
        print(f"  User:        {server.user}")
        print(f"  Port:        {server.config.port}")
        print(f"  Auth Type:   {server.config.auth_type}")
        
        if server.config.key_path:
            print(f"  Key Path:    {server.config.key_path}")
        
        if server.config.proxy_jump:
            print(f"  Jump Host:   {server.config.proxy_jump}")
        
        if server.tags:
            print(f"  Tags:        {', '.join(server.tags)}")
        
        if server.description:
            print(f"  Description: {server.description}")
        
        print(f"  Connections: {server.connect_count}")
        if server.last_connected:
            print(f"  Last Seen:   {server.last_connected}")
    
    def print_help(self):
        """Print help panel"""
        print(f"\n{Colors.BOLD}⌨️  Keyboard Shortcuts:{Colors.RESET}")
        print(f"  {Colors.CYAN}↑/k{Colors.RESET}      Move up")
        print(f"  {Colors.CYAN}↓/j{Colors.RESET}      Move down")
        print(f"  {Colors.CYAN}Enter/c{Colors.RESET}  Connect to server")
        print(f"  {Colors.CYAN}a{Colors.RESET}        Add new server")
        print(f"  {Colors.CYAN}e{Colors.RESET}        Edit server")
        print(f"  {Colors.CYAN}d{Colors.RESET}        Delete server")
        print(f"  {Colors.CYAN}/{Colors.RESET}        Search servers")
        print(f"  {Colors.CYAN}g{Colors.RESET}        Filter by group")
        print(f"  {Colors.CYAN}h{Colors.RESET}        Health check")
        print(f"  {Colors.CYAN}i{Colors.RESET}        Import from ~/.ssh/config")
        print(f"  {Colors.CYAN}x{Colors.RESET}        Export servers")
        print(f"  {Colors.CYAN}r{Colors.RESET}        Refresh list")
        print(f"  {Colors.CYAN}?{Colors.RESET}        Toggle help")
        print(f"  {Colors.CYAN}q{Colors.RESET}        Quit")
    
    def print_footer(self):
        """Print footer with actions"""
        print(f"\n{Colors.DIM}{'─' * 90}{Colors.RESET}")
        print(f"{Colors.BOLD}Actions:{Colors.RESET} [c]onnect [a]dd [e]dit [d]elete [/]search [h]ealth [?]help [q]uit")
        
        if self.message:
            if self.message_type == "error":
                color = Colors.RED
            elif self.message_type == "success":
                color = Colors.GREEN
            else:
                color = Colors.YELLOW
            print(f"\n{color}{self.message}{Colors.RESET}")
    
    def get_terminal_width(self) -> int:
        """Get terminal width"""
        try:
            return os.get_terminal_size().columns
        except Exception:
            return 80
    
    def get_terminal_height(self) -> int:
        """Get terminal height"""
        try:
            return os.get_terminal_size().lines
        except Exception:
            return 24
    
    def show_message(self, message: str, msg_type: str = "info"):
        """Show a message"""
        self.message = message
        self.message_type = msg_type
    
    def clear_message(self):
        """Clear the message"""
        self.message = ""
    
    def move_up(self):
        """Move selection up"""
        if self.selected_index > 0:
            self.selected_index -= 1
    
    def move_down(self):
        """Move selection down"""
        if self.selected_index < len(self.filtered_servers) - 1:
            self.selected_index += 1
    
    def connect_selected(self):
        """Connect to selected server"""
        if not self.filtered_servers:
            return
        
        server = self.filtered_servers[self.selected_index]
        self.clear_screen()
        print(f"{Colors.CYAN}Connecting to {server.alias} ({server.host})...{Colors.RESET}\n")
        
        # Run connection
        from .manager import ConnectionManager
        manager = ConnectionManager(self.forge)
        exit_code = manager.connect(server)
        
        print(f"\n{Colors.DIM}Session ended with exit code: {exit_code}{Colors.RESET}")
        input(f"\n{Colors.YELLOW}Press Enter to continue...{Colors.RESET}")
    
    def add_server_interactive(self):
        """Add a new server interactively"""
        self.clear_screen()
        print(f"{Colors.BOLD}➕ Add New Server{Colors.RESET}\n")
        
        try:
            alias = input("Alias (required): ").strip()
            if not alias:
                self.show_message("Alias is required", "error")
                return
            
            host = input("Host/IP (required): ").strip()
            if not host:
                self.show_message("Host is required", "error")
                return
            
            user = input(f"User [{os.environ.get('USER', 'root')}]: ").strip()
            if not user:
                user = os.environ.get('USER', 'root')
            
            port = input("Port [22]: ").strip()
            port = int(port) if port else 22
            
            key_path = input("SSH Key Path [~/.ssh/id_rsa]: ").strip()
            if not key_path:
                key_path = None
            
            group = input("Group: ").strip() or None
            
            tags = input("Tags (comma-separated): ").strip()
            tags = [t.strip() for t in tags.split(',')] if tags else []
            
            description = input("Description: ").strip() or None
            
            # Create server
            from .models import Server, SSHConfig
            server = Server(
                alias=alias,
                host=host,
                user=user,
                config=SSHConfig(
                    port=port,
                    key_path=key_path,
                ),
                group=group,
                tags=tags,
                description=description,
            )
            
            if self.forge.add_server(server):
                self.show_message(f"Server '{alias}' added successfully", "success")
            else:
                self.show_message(f"Server '{alias}' already exists", "error")
                
        except KeyboardInterrupt:
            self.show_message("Cancelled", "info")
        except Exception as e:
            self.show_message(f"Error: {str(e)}", "error")
    
    def edit_server_interactive(self):
        """Edit selected server"""
        if not self.filtered_servers:
            return
        
        server = self.filtered_servers[self.selected_index]
        self.clear_screen()
        print(f"{Colors.BOLD}✏️  Edit Server: {server.alias}{Colors.RESET}\n")
        
        try:
            host = input(f"Host [{server.host}]: ").strip()
            if host:
                server.host = host
            
            user = input(f"User [{server.user}]: ").strip()
            if user:
                server.user = user
            
            port = input(f"Port [{server.config.port}]: ").strip()
            if port:
                server.config.port = int(port)
            
            key_path = input(f"SSH Key Path [{server.config.key_path or ''}]: ").strip()
            if key_path:
                server.config.key_path = key_path
            
            group = input(f"Group [{server.group or ''}]: ").strip()
            server.group = group or None
            
            tags = input(f"Tags [{', '.join(server.tags)}]: ").strip()
            if tags:
                server.tags = [t.strip() for t in tags.split(',')]
            
            description = input(f"Description [{server.description or ''}]: ").strip()
            server.description = description or None
            
            if self.forge.update_server(server):
                self.show_message(f"Server '{server.alias}' updated", "success")
            else:
                self.show_message("Failed to update server", "error")
                
        except KeyboardInterrupt:
            self.show_message("Cancelled", "info")
        except Exception as e:
            self.show_message(f"Error: {str(e)}", "error")
    
    def delete_server_interactive(self):
        """Delete selected server"""
        if not self.filtered_servers:
            return
        
        server = self.filtered_servers[self.selected_index]
        
        confirm = input(f"Delete server '{server.alias}'? [y/N]: ").strip().lower()
        if confirm == 'y':
            if self.forge.remove_server(server.id):
                self.show_message(f"Server '{server.alias}' deleted", "success")
                if self.selected_index >= len(self.filtered_servers):
                    self.selected_index = max(0, self.selected_index - 1)
            else:
                self.show_message("Failed to delete server", "error")
    
    def health_check_all(self):
        """Run health check on all servers"""
        self.show_message("Running health check...", "info")
        
        from .health import HealthChecker
        checker = HealthChecker(self.forge)
        results = checker.check_all(self.filtered_servers)
        
        online = sum(1 for r in results.values() if r[0])
        offline = len(results) - online
        
        self.show_message(f"Health check complete: {online} online, {offline} offline", "success")
    
    def import_ssh_config(self):
        """Import from SSH config"""
        count = self.forge.import_from_ssh_config()
        self.show_message(f"Imported {count} servers from ~/.ssh/config", "success")
    
    def export_servers(self):
        """Export servers"""
        self.clear_screen()
        print(f"{Colors.BOLD}📤 Export Servers{Colors.RESET}\n")
        print("1. Export to JSON")
        print("2. Export to SSH config format")
        
        choice = input("\nChoice [1]: ").strip() or "1"
        
        if choice == "1":
            path = input("Output path [./sshforge_export.json]: ").strip() or "./sshforge_export.json"
            content = self.forge.export_to_json(path)
            self.show_message(f"Exported to {path}", "success")
        elif choice == "2":
            path = input("Output path [./ssh_config_export]: ").strip() or "./ssh_config_export"
            content = self.forge.export_to_ssh_config(path)
            self.show_message(f"Exported to {path}", "success")
    
    def search_interactive(self):
        """Enter search mode"""
        self.search_query = ""
        self.clear_screen()
        self.print_header()
        print(f"\n{Colors.YELLOW}Search (press Enter to finish, Esc to cancel):{Colors.RESET} ", end="", flush=True)
        
        # Simple search input
        try:
            self.search_query = input()
        except KeyboardInterrupt:
            self.search_query = ""
    
    def run(self):
        """Run the TUI main loop"""
        import tty
        import termios
        
        old_settings = termios.tcgetattr(sys.stdin)
        
        try:
            tty.setcbreak(sys.stdin.fileno())
            
            while self.running:
                self.clear_screen()
                self.print_header()
                self.print_server_list()
                
                if self.show_help:
                    self.print_help()
                else:
                    self.print_server_details()
                
                self.print_footer()
                
                # Read single keypress
                char = sys.stdin.read(1)
                
                if char == '\x1b':  # Escape sequence
                    char2 = sys.stdin.read(1)
                    if char2 == '[':
                        char3 = sys.stdin.read(1)
                        if char3 == 'A':  # Up arrow
                            self.move_up()
                        elif char3 == 'B':  # Down arrow
                            self.move_down()
                    else:
                        # Escape key - clear search
                        self.search_query = ""
                
                elif char == 'q':
                    self.running = False
                
                elif char == 'k' or char == '↑':
                    self.move_up()
                
                elif char == 'j' or char == '↓':
                    self.move_down()
                
                elif char == '\r' or char == '\n' or char == 'c':
                    self.connect_selected()
                
                elif char == 'a':
                    # Restore terminal for input
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                    self.add_server_interactive()
                    tty.setcbreak(sys.stdin.fileno())
                
                elif char == 'e':
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                    self.edit_server_interactive()
                    tty.setcbreak(sys.stdin.fileno())
                
                elif char == 'd':
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                    self.delete_server_interactive()
                    tty.setcbreak(sys.stdin.fileno())
                
                elif char == '/':
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                    self.search_interactive()
                    tty.setcbreak(sys.stdin.fileno())
                
                elif char == 'h':
                    self.health_check_all()
                
                elif char == 'i':
                    self.import_ssh_config()
                
                elif char == 'x':
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                    self.export_servers()
                    tty.setcbreak(sys.stdin.fileno())
                
                elif char == 'r':
                    self.clear_message()
                    self.forge._load_servers()
                
                elif char == '?':
                    self.show_help = not self.show_help
                
                elif char == 'g':
                    # Group filter
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                    groups = self.forge.list_groups()
                    if groups:
                        print(f"\n{Colors.BOLD}Groups:{Colors.RESET}")
                        for i, g in enumerate(groups):
                            print(f"  {i+1}. {g.name}")
                        choice = input("Select group (0 for all): ").strip()
                        if choice == '0':
                            self.current_group = None
                        elif choice.isdigit() and int(choice) <= len(groups):
                            self.current_group = groups[int(choice)-1].name
                    tty.setcbreak(sys.stdin.fileno())
        
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
            self.clear_screen()


def run_tui(forge):
    """Run the TUI"""
    if not HAS_CURSES:
        # Fall back to simple TUI
        tui = SimpleTUI(forge)
        tui.run()
        return
    
    # Use curses-based TUI if available
    tui = SimpleTUI(forge)
    tui.run()
