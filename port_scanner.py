import socket

target = input("Enter IP address: ")

print("\nScanning:", target)

for port in range(1, 101):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.2)

    result = s.connect_ex((target, port))

    if result == 0:
        print("Open Port:", port)

    s.close()

print("\nScan Completed!")
