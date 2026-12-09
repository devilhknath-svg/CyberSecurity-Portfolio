import socket
import platform
import subprocess

print("===== NETWORK INFORMATION =====")

print("Computer Name:", socket.gethostname())

print("System:", platform.system())

print("Python Version:", platform.python_version())

try:
    ip = socket.gethostbyname(socket.gethostname())
    print("Local IP:", ip)
except Exception:
    print("IP not available")

print("\nNetwork Tool Completed!")
