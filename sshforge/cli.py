"""
SSHForge CLI - Command Line Interface
"""

import argparse
import sys
import os
from typing import Optional

from . import __version__
from .core import SSHForge
from .models import Server, SSHConfig, Group
from .manager import ConnectionManager
from .health import HealthChecker


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="sshforge",
        description="🔐 SSHForge - Lightweight SSH Connection Intelligent Management Engine CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  sshforge                    Launch TUI interface
  sshforge connect myserver   Connect to a server
  sshforge add prod-server --host 192.168.1.100 --user admin
  sshforge list               List all servers
  sshforge health             Check all servers health
  sshforge import             Import from ~/.ssh/config
  sshforge export --format json --output servers.json

For more information, visit: https://github.com/gitstq/SSHForge
        """
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )
    
    parser.add_argument(
        "-c", "--config-dir",
        help="Configuration directory path (default: ~/.sshforge)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Connect command
    connect_parser = subparsers.add_parser("connect", help="Connect to a server")
    connect_parser.add_argument("server", help="Server alias or ID")
    connect_parser.add_argument("--cmd", "-C", help="Command to execute")
    connect_parser.add_argument("--jump", "-J", help="Jump host alias")
    
    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new server")
    add_parser.add_argument("alias", help="Server alias")
    add_parser.add_argument("--host", "-H", required=True, help="Server host/IP")
    add_parser.add_argument("--user", "-u", help="SSH user (default: current user)")
    add_parser.add_argument("--port", "-p", type=int, default=22, help="SSH port (default: 22)")
    add_parser.add_argument("--key", "-k", help="SSH private key path")
    add_parser.add_argument("--group", "-g", help="Server group")
    add_parser.add_argument("--tags", "-t", help="Comma-separated tags")
    add_parser.add_argument("--description", "-d", help="Server description")
    add_parser.add_argument("--jump", "-J", help="Jump host alias")
    
    # Edit command
    edit_parser = subparsers.add_parser("edit", help="Edit a server")
    edit_parser.add_argument("server", help="Server alias or ID")
    edit_parser.add_argument("--host", "-H", help="Server host/IP")
    edit_parser.add_argument("--user", "-u", help="SSH user")
    edit_parser.add_argument("--port", "-p", type=int, help="SSH port")
    edit_parser.add_argument("--key", "-k", help="SSH private key path")
    edit_parser.add_argument("--group", "-g", help="Server group")
    edit_parser.add_argument("--tags", "-t", help="Comma-separated tags")
    edit_parser.add_argument("--description", "-d", help="Server description")
    
    # Remove command
    remove_parser = subparsers.add_parser("remove", aliases=["rm"], help="Remove a server")
    remove_parser.add_argument("server", help="Server alias or ID")
    remove_parser.add_argument("-f", "--force", action="store_true", help="Force removal without confirmation")
    
    # List command
    list_parser = subparsers.add_parser("list", aliases=["ls"], help="List servers")
    list_parser.add_argument("--group", "-g", help="Filter by group")
    list_parser.add_argument("--tag", "-t", help="Filter by tag")
    list_parser.add_argument("--status", "-s", help="Filter by status (online/offline/unknown)")
    list_parser.add_argument("--format", "-f", choices=["table", "json", "simple"], default="table", help="Output format")
    
    # Show command
    show_parser = subparsers.add_parser("show", help="Show server details")
    show_parser.add_argument("server", help="Server alias or ID")
    
    # Health command
    health_parser = subparsers.add_parser("health", help="Check server health")
    health_parser.add_argument("server", nargs="?", help="Server alias or ID (all if not specified)")
    health_parser.add_argument("--parallel", "-p", action="store_true", default=True, help="Check in parallel")
    health_parser.add_argument("--timeout", "-t", type=int, default=5, help="Connection timeout")
    
    # Import command
    import_parser = subparsers.add_parser("import", help="Import servers")
    import_parser.add_argument("--file", "-f", help="Import from file (JSON or SSH config)")
    import_parser.add_argument("--ssh-config", action="store_true", help="Import from ~/.ssh/config")
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export servers")
    export_parser.add_argument("--format", "-f", choices=["json", "ssh"], default="json", help="Export format")
    export_parser.add_argument("--output", "-o", help="Output file path")
    
    # Group commands
    group_parser = subparsers.add_parser("group", help="Manage groups")
    group_parser.add_argument("action", choices=["list", "add", "remove"], help="Group action")
    group_parser.add_argument("name", nargs="?", help="Group name")
    group_parser.add_argument("--description", "-d", help="Group description")
    group_parser.add_argument("--color", "-c", help="Group color")
    
    # Copy command
    copy_parser = subparsers.add_parser("copy", help="Copy files to/from server")
    copy_parser.add_argument("server", help="Server alias or ID")
    copy_parser.add_argument("source", help="Source path")
    copy_parser.add_argument("destination", help="Destination path")
    copy_parser.add_argument("--download", action="store_true", help="Download from server")
    
    # Exec command
    exec_parser = subparsers.add_parser("exec", help="Execute command on server")
    exec_parser.add_argument("server", help="Server alias or ID")
    exec_parser.add_argument("command", help="Command to execute")
    exec_parser.add_argument("--timeout", "-t", type=int, default=30, help="Command timeout")
    
    # Tunnel command
    tunnel_parser = subparsers.add_parser("tunnel", help="Create SSH tunnel")
    tunnel_parser.add_argument("server", help="Server alias or ID")
    tunnel_parser.add_argument("-L", dest="local_port", type=int, required=True, help="Local port")
    tunnel_parser.add_argument("-R", dest="remote_port", type=int, required=True, help="Remote port")
    
    # History command
    history_parser = subparsers.add_parser("history", help="Show connection history")
    history_parser.add_argument("server", nargs="?", help="Server alias or ID")
    history_parser.add_argument("--limit", "-l", type=int, default=20, help="Number of records")
    
    return parser


def cmd_connect(args, forge: SSHForge):
    """Handle connect command"""
    server = forge.get_server(args.server)
    if not server:
        print(f"❌ Server '{args.server}' not found", file=sys.stderr)
        return 1
    
    manager = ConnectionManager(forge)
    
    if args.jump:
        jump_server = forge.get_server(args.jump)
        if not jump_server:
            print(f"❌ Jump server '{args.jump}' not found", file=sys.stderr)
            return 1
        exit_code = manager.connect_with_jump(server, jump_server, args.cmd)
    else:
        exit_code = manager.connect(server, args.cmd)
    
    return exit_code


def cmd_add(args, forge: SSHForge):
    """Handle add command"""
    # Check if server already exists
    if forge.get_server(args.alias):
        print(f"❌ Server '{args.alias}' already exists", file=sys.stderr)
        return 1
    
    server = Server(
        alias=args.alias,
        host=args.host,
        user=args.user or os.environ.get("USER", "root"),
        config=SSHConfig(
            port=args.port,
            key_path=args.key,
            proxy_jump=args.jump,
        ),
        group=args.group,
        tags=args.tags.split(",") if args.tags else [],
        description=args.description,
    )
    
    if forge.add_server(server):
        print(f"✅ Server '{args.alias}' added successfully")
        return 0
    else:
        print(f"❌ Failed to add server '{args.alias}'", file=sys.stderr)
        return 1


def cmd_edit(args, forge: SSHForge):
    """Handle edit command"""
    server = forge.get_server(args.server)
    if not server:
        print(f"❌ Server '{args.server}' not found", file=sys.stderr)
        return 1
    
    if args.host:
        server.host = args.host
    if args.user:
        server.user = args.user
    if args.port:
        server.config.port = args.port
    if args.key:
        server.config.key_path = args.key
    if args.group is not None:
        server.group = args.group or None
    if args.tags:
        server.tags = args.tags.split(",")
    if args.description is not None:
        server.description = args.description or None
    
    if forge.update_server(server):
        print(f"✅ Server '{server.alias}' updated successfully")
        return 0
    else:
        print(f"❌ Failed to update server", file=sys.stderr)
        return 1


def cmd_remove(args, forge: SSHForge):
    """Handle remove command"""
    server = forge.get_server(args.server)
    if not server:
        print(f"❌ Server '{args.server}' not found", file=sys.stderr)
        return 1
    
    if not args.force:
        confirm = input(f"Delete server '{server.alias}'? [y/N]: ").strip().lower()
        if confirm != 'y':
            print("Cancelled")
            return 0
    
    if forge.remove_server(server.id):
        print(f"✅ Server '{server.alias}' removed")
        return 0
    else:
        print(f"❌ Failed to remove server", file=sys.stderr)
        return 1


def cmd_list(args, forge: SSHForge):
    """Handle list command"""
    servers = forge.list_servers(group=args.group, tag=args.tag)
    
    if args.status:
        servers = [s for s in servers if s.status == args.status]
    
    if not servers:
        print("No servers found")
        return 0
    
    if args.format == "json":
        import json
        print(json.dumps([s.to_dict() for s in servers], indent=2))
    elif args.format == "simple":
        for s in servers:
            print(f"{s.alias}\t{s.host}\t{s.user}")
    else:
        # Table format
        print(f"{'Alias':<20} {'Host':<25} {'User':<15} {'Port':<6} {'Status':<10} {'Group':<12}")
        print("-" * 95)
        for s in servers:
            status_color = "\033[32m" if s.status == "online" else ("\033[31m" if s.status == "offline" else "\033[33m")
            status_reset = "\033[0m"
            print(f"{s.alias:<20} {s.host:<25} {s.user:<15} {s.config.port:<6} {status_color}{s.status:<10}{status_reset} {s.group or '-':<12}")
    
    return 0


def cmd_show(args, forge: SSHForge):
    """Handle show command"""
    server = forge.get_server(args.server)
    if not server:
        print(f"❌ Server '{args.server}' not found", file=sys.stderr)
        return 1
    
    print(f"🔐 Server: {server.alias}")
    print(f"   Host:        {server.host}")
    print(f"   User:        {server.user}")
    print(f"   Port:        {server.config.port}")
    print(f"   Auth Type:   {server.config.auth_type}")
    
    if server.config.key_path:
        print(f"   Key Path:    {server.config.key_path}")
    if server.config.proxy_jump:
        print(f"   Jump Host:   {server.config.proxy_jump}")
    if server.group:
        print(f"   Group:       {server.group}")
    if server.tags:
        print(f"   Tags:        {', '.join(server.tags)}")
    if server.description:
        print(f"   Description: {server.description}")
    
    print(f"   Status:      {server.status}")
    print(f"   Connections: {server.connect_count}")
    if server.last_connected:
        print(f"   Last Seen:   {server.last_connected}")
    
    return 0


def cmd_health(args, forge: SSHForge):
    """Handle health command"""
    checker = HealthChecker(forge, timeout=args.timeout)
    
    if args.server:
        server = forge.get_server(args.server)
        if not server:
            print(f"❌ Server '{args.server}' not found", file=sys.stderr)
            return 1
        
        is_reachable, latency, message = checker.check_server(server)
        
        if is_reachable:
            print(f"✅ {server.alias}: ONLINE (latency: {latency:.1f}ms)")
        else:
            print(f"❌ {server.alias}: OFFLINE - {message}")
        
        return 0 if is_reachable else 1
    else:
        servers = forge.list_servers()
        print("🔍 Checking server health...\n")
        
        results = checker.check_all(servers, parallel=args.parallel)
        
        print(f"{'Server':<25} {'Status':<10} {'Latency':<12} {'Message'}")
        print("-" * 80)
        
        for server in servers:
            is_reachable, latency, message = results.get(server.id, (False, 0, "Unknown"))
            status = "✅ ONLINE" if is_reachable else "❌ OFFLINE"
            latency_str = f"{latency:.1f}ms" if is_reachable else "-"
            print(f"{server.alias:<25} {status:<10} {latency_str:<12} {message[:40] if message else ''}")
        
        online = sum(1 for r in results.values() if r[0])
        print(f"\n📊 Summary: {online}/{len(servers)} servers online")
        
        return 0


def cmd_import(args, forge: SSHForge):
    """Handle import command"""
    if args.file:
        count = forge.import_from_json(args.file)
        print(f"✅ Imported {count} servers from {args.file}")
    elif args.ssh_config:
        count = forge.import_from_ssh_config()
        print(f"✅ Imported {count} servers from ~/.ssh/config")
    else:
        # Default: import from SSH config
        count = forge.import_from_ssh_config()
        print(f"✅ Imported {count} servers from ~/.ssh/config")
    
    return 0


def cmd_export(args, forge: SSHForge):
    """Handle export command"""
    output = args.output or ("servers.json" if args.format == "json" else "ssh_config")
    
    if args.format == "json":
        forge.export_to_json(output)
    else:
        forge.export_to_ssh_config(output)
    
    print(f"✅ Exported servers to {output}")
    return 0


def cmd_group(args, forge: SSHForge):
    """Handle group command"""
    if args.action == "list":
        groups = forge.list_groups()
        if not groups:
            print("No groups found")
            return 0
        
        print(f"{'Name':<20} {'Description':<30} {'Servers'}")
        print("-" * 60)
        for g in groups:
            servers = forge.list_servers(group=g.name)
            print(f"{g.name:<20} {g.description or '-':<30} {len(servers)}")
    
    elif args.action == "add":
        if not args.name:
            print("❌ Group name required", file=sys.stderr)
            return 1
        
        group = Group(
            name=args.name,
            description=args.description,
            color=args.color,
        )
        
        if forge.add_group(group):
            print(f"✅ Group '{args.name}' created")
        else:
            print(f"❌ Group '{args.name}' already exists", file=sys.stderr)
            return 1
    
    elif args.action == "remove":
        if not args.name:
            print("❌ Group name required", file=sys.stderr)
            return 1
        
        if forge.remove_group(args.name):
            print(f"✅ Group '{args.name}' removed")
        else:
            print(f"❌ Group '{args.name}' not found", file=sys.stderr)
            return 1
    
    return 0


def cmd_copy(args, forge: SSHForge):
    """Handle copy command"""
    server = forge.get_server(args.server)
    if not server:
        print(f"❌ Server '{args.server}' not found", file=sys.stderr)
        return 1
    
    manager = ConnectionManager(forge)
    direction = "download" if args.download else "upload"
    
    if manager.copy_file(server, args.source, args.destination, direction):
        print(f"✅ File copied successfully")
        return 0
    else:
        print(f"❌ Failed to copy file", file=sys.stderr)
        return 1


def cmd_exec(args, forge: SSHForge):
    """Handle exec command"""
    server = forge.get_server(args.server)
    if not server:
        print(f"❌ Server '{args.server}' not found", file=sys.stderr)
        return 1
    
    manager = ConnectionManager(forge)
    exit_code, stdout, stderr = manager.execute_command(server, args.command, args.timeout)
    
    if stdout:
        print(stdout)
    if stderr:
        print(stderr, file=sys.stderr)
    
    return exit_code


def cmd_tunnel(args, forge: SSHForge):
    """Handle tunnel command"""
    server = forge.get_server(args.server)
    if not server:
        print(f"❌ Server '{args.server}' not found", file=sys.stderr)
        return 1
    
    manager = ConnectionManager(forge)
    proc = manager.port_forward(server, args.local_port, args.remote_port)
    
    print(f"✅ Tunnel created: localhost:{args.local_port} -> {server.host}:{args.remote_port}")
    print("Press Ctrl+C to stop...")
    
    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        print("\nTunnel closed")
    
    return 0


def cmd_history(args, forge: SSHForge):
    """Handle history command"""
    server_id = None
    if args.server:
        server = forge.get_server(args.server)
        if not server:
            print(f"❌ Server '{args.server}' not found", file=sys.stderr)
            return 1
        server_id = server.id
    
    history = forge.get_history(server_id=server_id, limit=args.limit)
    
    if not history:
        print("No history records found")
        return 0
    
    print(f"{'Server':<20} {'Connected':<20} {'Duration':<12} {'Status'}")
    print("-" * 70)
    
    for record in reversed(history):
        duration = f"{record.duration_seconds}s" if record.duration_seconds else "-"
        status = "✅" if record.exit_code == 0 else f"❌ ({record.exit_code})"
        print(f"{record.server_alias:<20} {record.connected_at[:19]:<20} {duration:<12} {status}")
    
    return 0


def main():
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    # Initialize SSHForge
    forge = SSHForge(config_dir=args.config_dir)
    
    # Handle commands
    if args.command == "connect":
        return cmd_connect(args, forge)
    elif args.command == "add":
        return cmd_add(args, forge)
    elif args.command == "edit":
        return cmd_edit(args, forge)
    elif args.command in ["remove", "rm"]:
        return cmd_remove(args, forge)
    elif args.command in ["list", "ls"]:
        return cmd_list(args, forge)
    elif args.command == "show":
        return cmd_show(args, forge)
    elif args.command == "health":
        return cmd_health(args, forge)
    elif args.command == "import":
        return cmd_import(args, forge)
    elif args.command == "export":
        return cmd_export(args, forge)
    elif args.command == "group":
        return cmd_group(args, forge)
    elif args.command == "copy":
        return cmd_copy(args, forge)
    elif args.command == "exec":
        return cmd_exec(args, forge)
    elif args.command == "tunnel":
        return cmd_tunnel(args, forge)
    elif args.command == "history":
        return cmd_history(args, forge)
    else:
        # No command - launch TUI
        from .tui import run_tui
        run_tui(forge)
        return 0


if __name__ == "__main__":
    sys.exit(main())
