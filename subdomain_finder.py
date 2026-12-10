
import dns.resolver
import requests
import html
from datetime import datetime

SUBDOMAINS = [
    "www", "mail", "ftp", "dev", "test",
    "api", "blog", "shop", "admin", "portal"
]


def find_subdomains(domain):

    domain = domain.strip().lower()

    if not domain or "/" in domain or "." not in domain:
        print("Invalid domain!")
        return

    print("\n=== PYTHON SUBDOMAIN FINDER ===")
    print("Target:", domain)

    results = []

    for sub in SUBDOMAINS:

        hostname = f"{sub}.{domain}"

        try:
            answers = dns.resolver.resolve(
                hostname, "A", lifetime=3
            )

            ip = ", ".join(str(a) for a in answers)

            print("\n[+] Found:", hostname, ip)

            live = "No HTTP response"

            try:
                response = requests.get(
                    f"https://{hostname}",
                    timeout=5
                )
                live = f"HTTPS {response.status_code}"

            except requests.RequestException:
                try:
                    response = requests.get(
                        f"http://{hostname}",
                        timeout=5
                    )
                    live = f"HTTP {response.status_code}"

                except requests.RequestException:
                    live = "No HTTP response"

            print("[HTTP]", hostname, live)

            results.append({
                "host": hostname,
                "ip": ip,
                "status": live
            })

        except (
            dns.resolver.NXDOMAIN,
            dns.resolver.NoAnswer,
            dns.resolver.LifetimeTimeout,
            dns.resolver.NoNameservers
        ):
            print("[-] Not found:", hostname)

        except Exception as error:
            print("[!] Error:", hostname, error)

    print("\n=== TXT RECORDS ===")

    txt_records = []

    try:
        answers = dns.resolver.resolve(
            domain, "TXT", lifetime=5
        )

        for record in answers:
            value = record.to_text()
            txt_records.append(value)
            print("[+] TXT:", value)

    except Exception:
        print("No TXT record found or lookup failed")

    rows = ""

    for item in results:
        rows += f"""
        <tr>
        <td>{html.escape(item['host'])}</td>
        <td>{html.escape(item['ip'])}</td>
        <td>{html.escape(item['status'])}</td>
        </tr>
        """

    txt_html = "".join(
        f"<li>{html.escape(record)}</li>"
        for record in txt_records
    )

    report = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">
    <title>Subdomain Security Report</title>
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
    td, th {{
        border: 1px solid #555;
        padding: 12px;
    }}
    </style>
    </head>
    <body>
    <h1>Subdomain Finder Report</h1>
    <p>Domain: {html.escape(domain)}</p>
    <p>Date: {datetime.now().astimezone()}</p>
    <table>
    <tr>
    <th>Subdomain</th>
    <th>IP Address</th>
    <th>HTTP Status</th>
    </tr>
    {rows}
    </table>
    <h2>TXT Records</h2>
    <ul>{txt_html}</ul>
    </body>
    </html>
    """

    with open(
        "subdomain_report.html",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(report)

    print("\n[+] Report saved: subdomain_report.html")


if __name__ == "__main__":
    target = input("Enter authorized domain: ")
    find_subdomains(target)

