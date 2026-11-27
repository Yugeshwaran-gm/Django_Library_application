import socket

from django.contrib.staticfiles.management.commands.runserver import (
    Command as StaticfilesRunserverCommand,
)


def _is_port_available(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        return sock.connect_ex((host, port)) != 0


def _find_available_port(host: str = "127.0.0.1", start_port: int = 8000, end_port: int = 8099) -> int | None:
    for port in range(start_port, end_port + 1):
        if _is_port_available(host, port):
            return port
    return None


class Command(StaticfilesRunserverCommand):
    """Runserver command that falls back to the next free port if 8000 is occupied."""

    def handle(self, *args, **options):
        if not options.get("addrport"):
            default_host = self.default_addr
            default_port = int(self.default_port)
            if not _is_port_available(default_host, default_port):
                fallback_port = _find_available_port(default_host, default_port + 1)
                if fallback_port is not None:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Port {default_port} is already in use; starting on {default_host}:{fallback_port}."
                        )
                    )
                    options["addrport"] = f"{default_host}:{fallback_port}"
        super().handle(*args, **options)
