import requests
import html
from datetime import datetime, timezone
from urllib.parse import urlparse, urljoin

PATHS = [
    "robots.txt",
    "sitemap.xml",
    "admin/",
    "login/",
    "dashboard/",
    "uploads/",
    "images/",
    "assets/",
    "backup/",
    "api/",
    ".well-known/security.txt",
    "favicon.ico"
]

results = []

def check_path(base_url, path):
    url = urljoin(base_url, path)

    try:
        response = requests.get(
            url,
            timeout=8,
            allow_redirects=False,
            headers={"User-Agent": "Portfolio-Directory-Checker/1.0"}
        )

        result = {
            "path": path,
            "status": response.status_code,
            "url": url
        }

        results.append(result)

        print(f"[+] {path:<35} Status: {response.status_code}")

    except requests.RequestException as error:
        print(f"[-] {path}: Error - {error}")

def create_report(base_url):
    filename = "directory_finder_report.html"

    with open(filename, "w", encoding="utf-8") as file:
        file.write("""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Directory Finder Report</title>
<style>
body {
    background: #101820;
    color: white;
    font-family: Arial;
    padding: 25px;
}
h1 { color: #00ff99; }
table {
    border-collapse: collapse;
    width: 100%;
}
th, td {
    border: 1px solid #555;
    padding: 10px;
    text-align: left;
}
th { color: #00ccff; }
</style>
</head>
<body>
<h1>Web Directory Finder Report</h1>
""")

        file.write(f"<p>Target: {html.escape(base_url)}</p>")
        file.write(
            f"<p>Generated: {datetime.now(timezone.utc).isoformat()}</p>"
        )
        file.write(
            "<table><tr><th>Path</th><th>Status</th><th>URL</th></tr>"
        )

        for item in results:
            file.write(
                "<tr>"
                f"<td>{html.escape(item['path'])}</td>"
                f"<td>{item['status']}</td>"
                f"<td>{html.escape(item['url'])}</td>"
                "</tr>"
            )

        file.write("</table></body></html>")

    print(f"\n[+] Report saved: {filename}")

def main():
    print("=" * 45)
    print("       WEB DIRECTORY & FILE FINDER")
    print("=" * 45)
    print("Only test websites you own or have permission to test.")

    target = input("\nEnter authorized website URL: ").strip()

    parsed = urlparse(target)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        print("[-] Invalid URL. Include https:// or http://")
        return

    if parsed.username or parsed.password:
        print("[-] URLs containing credentials are not allowed.")
        return

    base_url = target.rstrip("/") + "/"

    print(f"\n[+] Target: {base_url}")
    print(f"[+] Checking {len(PATHS)} common paths...\n")

    for path in PATHS:
        check_path(base_url, path)

    print("\n[+] Scan completed!")
    print(f"[+] Paths checked: {len(PATHS)}")
    print(f"[+] HTTP responses received: {len(results)}")

    create_report(base_url)

if __name__ == "__main__":
    main()
