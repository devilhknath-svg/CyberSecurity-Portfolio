import socket
import threading
import html
from datetime import datetime, timezone

results = []
lock = threading.Lock()

COMMON_PORTS = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    445: "SMB",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    8080: "HTTP-Proxy"
}

def scan_port(target, port):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            connection = sock.connect_ex((target, port))

            if connection == 0:
                service = COMMON_PORTS.get(port, "Unknown")

                try:
                    service = socket.getservbyport(port)
                except OSError:
                    pass

                result = {
                    "port": port,
                    "status": "Open",
                    "service": service
                }

                with lock:
                    results.append(result)

                print(f"[+] Port {port}: OPEN | Service: {service}")

    except socket.error:
        pass

def main():
    print("=" * 45)
    print("       ADVANCED PORT SCANNER")
    print("=" * 45)
    print("Use only on systems you own or have permission to test.")

    target = input("\nEnter target hostname/IP: ").strip()

    try:
        target_ip = socket.gethostbyname(target)
        print(f"\n[+] Target IP: {target_ip}")
    except socket.gaierror:
        print("[-] Invalid hostname or DNS lookup failed.")
        return

    print("\nChoose scan mode:")
    print("1. Common ports")
    print("2. Custom port range")

    choice = input("Enter choice (1/2): ").strip()

    if choice == "1":
        ports = list(COMMON_PORTS.keys())

    elif choice == "2":
        try:
            start = int(input("Start port (1-65535): "))
            end = int(input("End port (1-65535): "))

            if not (1 <= start <= end <= 65535):
                print("[-] Invalid port range.")
                return

            if end - start > 2000:
                print("[-] Maximum 2000 ports per scan.")
                return

            ports = range(start, end + 1)

        except ValueError:
            print("[-] Enter valid numbers.")
            return

    else:
        print("[-] Invalid choice.")
        return

    print("\n[+] Scanning started...\n")

    threads = []

    for port in ports:
        thread = threading.Thread(
            target=scan_port,
            args=(target_ip, port)
        )
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    results.sort(key=lambda item: item["port"])

    print("\n" + "=" * 45)
    print("              SCAN RESULTS")
    print("=" * 45)

    if not results:
        print("No open ports found.")
    else:
        for item in results:
            print(
                f"Port {item['port']} | "
                f"{item['status']} | "
                f"{item['service']}"
            )

    filename = "advanced_port_report.html"

    with open(filename, "w", encoding="utf-8") as file:
        file.write("""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Advanced Port Scan Report</title>
<style>
body { background:#101820; color:white; font-family:Arial; padding:25px; }
h1 { color:#00ff99; }
table { border-collapse:collapse; width:100%; }
th,td { border:1px solid #555; padding:10px; text-align:left; }
th { color:#00ccff; }
</style>
</head>
<body>
<h1>Advanced Port Scan Report</h1>
""")
        file.write(f"<p>Target: {html.escape(target_ip)}</p>")
        file.write(
            f"<p>Generated: {datetime.now(timezone.utc).isoformat()}</p>"
        )
        file.write("<table><tr><th>Port</th><th>Status</th><th>Service</th></tr>")

        for item in results:
            file.write(
                f"<tr><td>{item['port']}</td>"
                f"<td>{html.escape(item['status'])}</td>"
                f"<td>{html.escape(item['service'])}</td></tr>"
            )

        file.write("</table></body></html>")

    print(f"\n[+] HTML report saved: {filename}")
    print("[+] Scan completed!")

if __name__ == "__main__":
    main()
