import dns.resolver
import requests
import whois
import socket
import ssl
import html
from datetime import datetime, timezone
from urllib.parse import urlparse

def get_domain():
    domain = input("\nEnter target domain (example.com): ").strip()
    if "://" in domain:
        domain = urlparse(domain).hostname or ""
    domain = domain.split("/")[0].split(":")[0].lower()

    if not domain or "." not in domain or any(c.isspace() for c in domain):
        print("Invalid domain!")
        return None

    return domain

def dns_lookup(domain):
    print("\n[+] DNS Enumeration")
    results = {}

    for record in ["A", "AAAA", "MX", "NS", "TXT"]:
        try:
            answers = dns.resolver.resolve(domain, record)
            results[record] = [str(answer) for answer in answers]
            print(f"{record}: {results[record]}")
        except Exception:
            results[record] = []
            print(f"{record}: No records found")

    return results

def whois_lookup(domain):
    print("\n[+] WHOIS Lookup")
    try:
        data = whois.whois(domain)
        result = {
            "registrar": str(data.registrar or "Not available"),
            "creation_date": str(data.creation_date or "Not available"),
            "expiration_date": str(data.expiration_date or "Not available"),
            "name_servers": str(data.name_servers or "Not available")
        }
    except Exception as error:
        result = {"error": str(error)}

    for key, value in result.items():
        print(f"{key}: {value}")

    return result

def security_headers(domain):
    print("\n[+] HTTP Security Headers")
    url = "https://" + domain
    headers_to_check = [
        "Content-Security-Policy",
        "Strict-Transport-Security",
        "X-Content-Type-Options",
        "X-Frame-Options",
        "Referrer-Policy",
        "Permissions-Policy"
    ]

    results = {}

    try:
        response = requests.get(url, timeout=10, allow_redirects=True)
        print("HTTP Status:", response.status_code)

        for header in headers_to_check:
            value = response.headers.get(header)
            results[header] = value or "Missing"
            print(f"{header}: {results[header]}")

    except requests.RequestException as error:
        results["error"] = str(error)
        print("Request error:", error)

    return results

def ssl_check(domain):
    print("\n[+] SSL Certificate Check")
    try:
        context = ssl.create_default_context()

        with socket.create_connection((domain, 443), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as secure_sock:
                cert = secure_sock.getpeercert()

        expiry = datetime.strptime(
            cert["notAfter"], "%b %d %H:%M:%S %Y %Z"
        ).replace(tzinfo=timezone.utc)

        days_left = (expiry - datetime.now(timezone.utc)).days

        result = {
            "issuer": str(cert.get("issuer")),
            "expires": str(expiry),
            "days_remaining": days_left
        }

        for key, value in result.items():
            print(f"{key}: {value}")

        return result

    except Exception as error:
        print("SSL error:", error)
        return {"error": str(error)}

def create_report(domain, dns_data, whois_data, headers_data, ssl_data):
    sections = {
        "DNS Enumeration": dns_data,
        "WHOIS Information": whois_data,
        "Security Headers": headers_data,
        "SSL Certificate": ssl_data
    }

    report = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Bug Bounty Recon Report</title>
<style>
body {{ font-family: Arial; background: #101820; color: white; padding: 25px; }}
h1 {{ color: #00ff99; }}
h2 {{ color: #00ccff; }}
pre {{ background: #202b36; padding: 15px; white-space: pre-wrap; }}
</style>
</head>
<body>
<h1>Bug Bounty Recon Report</h1>
<p>Target: {html.escape(domain)}</p>
<p>Generated: {datetime.now(timezone.utc).isoformat()}</p>
"""

    for title, data in sections.items():
        report += f"<h2>{html.escape(title)}</h2><pre>"
        report += html.escape(str(data))
        report += "</pre>"

    report += "</body></html>"

    filename = "bug_bounty_report.html"

    with open(filename, "w", encoding="utf-8") as file:
        file.write(report)

    print(f"\n[+] Report saved: {filename}")

def main():
    print("=" * 45)
    print("       BUG BOUNTY RECON TOOLKIT")
    print("=" * 45)
    print("Only scan domains you own or are authorized to test.")

    domain = get_domain()
    if not domain:
        return

    dns_data = dns_lookup(domain)
    whois_data = whois_lookup(domain)
    headers_data = security_headers(domain)
    ssl_data = ssl_check(domain)

    create_report(domain, dns_data, whois_data, headers_data, ssl_data)

if __name__ == "__main__":
    main()
