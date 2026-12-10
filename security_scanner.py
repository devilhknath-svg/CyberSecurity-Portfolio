
import requests
import ssl
import socket
import html
from datetime import datetime, timezone
from urllib.parse import urlparse

HEADERS = [
    "Content-Security-Policy",
    "Strict-Transport-Security",
    "X-Content-Type-Options",
    "X-Frame-Options",
    "Referrer-Policy",
    "Permissions-Policy"
]


def scan_website(url):
    if not url.startswith(("https://", "http://")):
        url = "https://" + url

    parsed = urlparse(url)
    host = parsed.hostname

    if not host:
        print("Invalid URL!")
        return

    results = []

    print("\n=== ADVANCED WEBSITE SECURITY SCANNER ===")
    print("Target:", url)

    try:
        response = requests.get(
            url,
            timeout=10,
            allow_redirects=True
        )

        print("\nHTTP Status:", response.status_code)
        print("Final URL:", response.url)

        results.append(("HTTP Status", response.status_code))
        results.append(("Final URL", response.url))

        server = response.headers.get("Server", "Hidden")
        print("Server:", server)
        results.append(("Server", server))

        print("\n--- SECURITY HEADERS ---")

        for header in HEADERS:
            if header in response.headers:
                status = "Present"
                print("[+] Present:", header)
            else:
                status = "Missing"
                print("[-] Missing:", header)

            results.append((header, status))

    except requests.RequestException as error:
        print("Website Error:", error)
        results.append(("Website Error", str(error)))

    print("\n--- SSL CERTIFICATE CHECK ---")

    if parsed.scheme == "https":
        try:
            port = parsed.port or 443
            context = ssl.create_default_context()

            with socket.create_connection(
                (host, port), timeout=10
            ) as sock:
                with context.wrap_socket(
                    sock, server_hostname=host
                ) as secure:
                    cert = secure.getpeercert()

            expiry = datetime.strptime(
                cert["notAfter"],
                "%b %d %H:%M:%S %Y %Z"
            ).replace(tzinfo=timezone.utc)

            days = (
                expiry - datetime.now(timezone.utc)
            ).days

            print("[+] SSL Certificate: Valid")
            print("Expiry:", expiry)
            print("Days Remaining:", days)

            results.append(("SSL Certificate", "Valid"))
            results.append(("Expiry Date", expiry))
            results.append(("Days Remaining", days))

        except Exception as error:
            print("SSL Error:", error)
            results.append(("SSL Certificate", "Check failed"))

    else:
        print("[!] HTTPS is not enabled")
        results.append(("SSL Certificate", "Not applicable"))

    print("\n--- GENERATING HTML REPORT ---")

    rows = ""

    for key, value in results:
        rows += (
            "<tr><td>" + html.escape(str(key)) +
            "</td><td>" + html.escape(str(value)) +
            "</td></tr>"
        )

    report = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">
    <title>Website Security Report</title>
    <style>
    body {{
        background: #101820;
        color: white;
        font-family: Arial;
        padding: 25px;
    }}
    h1 {{ color: #00ff99; }}
    table {{
        width: 100%;
        border-collapse: collapse;
    }}
    td {{
        border: 1px solid #555;
        padding: 12px;
    }}
    </style>
    </head>
    <body>
    <h1>Cyber Security Report</h1>
    <p>Target: {html.escape(url)}</p>
    <p>Scan Date: {datetime.now().astimezone()}</p>
    <table>{rows}</table>
    </body>
    </html>
    """

    with open(
        "security_report.html",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(report)

    print("[+] Report Saved: security_report.html")


if __name__ == "__main__":
    target = input("Enter authorized website URL: ")
    scan_website(target)

