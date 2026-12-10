import requests
import html
import time
from datetime import datetime, timezone
from urllib.parse import urlparse

def analyze_website(url):
    print("\n[+] Sending HTTP Request...")

    start = time.perf_counter()

    try:
        response = requests.get(
            url,
            timeout=15,
            allow_redirects=True,
            headers={"User-Agent": "Portfolio-HTTP-Analyzer/1.0"}
        )

        elapsed = round(time.perf_counter() - start, 3)

        data = {
            "status": response.status_code,
            "final_url": response.url,
            "server": response.headers.get("Server", "Not disclosed"),
            "content_type": response.headers.get("Content-Type", "Unknown"),
            "content_length": len(response.content),
            "response_time": elapsed,
            "redirects": len(response.history),
            "headers": dict(response.headers)
        }

        print("\n[+] HTTP Analysis Results")
        print("Status Code:", data["status"])
        print("Final URL:", data["final_url"])
        print("Server:", data["server"])
        print("Content Type:", data["content_type"])
        print("Content Size:", data["content_length"], "bytes")
        print("Response Time:", data["response_time"], "seconds")
        print("Redirects:", data["redirects"])

        return data

    except requests.RequestException as error:
        print("[-] Request failed:", error)
        return None

def create_report(url, data):
    filename = "http_analyzer_report.html"

    with open(filename, "w", encoding="utf-8") as file:
        file.write("""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>HTTP Analyzer Report</title>
<style>
body {
    background: #101820;
    color: white;
    font-family: Arial;
    padding: 25px;
}
h1 { color: #00ff99; }
h2 { color: #00ccff; }
table {
    border-collapse: collapse;
    width: 100%;
}
th, td {
    border: 1px solid #555;
    padding: 10px;
    text-align: left;
    overflow-wrap: anywhere;
}
th { color: #00ccff; }
</style>
</head>
<body>
<h1>HTTP Request & Response Analyzer</h1>
""")

        file.write(f"<p>Target: {html.escape(url)}</p>")
        file.write(
            f"<p>Generated: {datetime.now(timezone.utc).isoformat()}</p>"
        )

        file.write("<h2>Response Information</h2><table>")

        for key, value in data.items():
            if key == "headers":
                continue

            file.write(
                f"<tr><th>{html.escape(key)}</th>"
                f"<td>{html.escape(str(value))}</td></tr>"
            )

        file.write("</table><h2>Response Headers</h2><table>")

        for key, value in data["headers"].items():
            file.write(
                f"<tr><th>{html.escape(str(key))}</th>"
                f"<td>{html.escape(str(value))}</td></tr>"
            )

        file.write("</table></body></html>")

    print(f"\n[+] Report saved: {filename}")

def main():
    print("=" * 45)
    print("    HTTP REQUEST & RESPONSE ANALYZER")
    print("=" * 45)

    url = input("\nEnter authorized website URL: ").strip()
    parsed = urlparse(url)

    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.username
        or parsed.password
    ):
        print("[-] Invalid URL.")
        return

    data = analyze_website(url)

    if data:
        create_report(url, data)
        print("\n[+] Analysis completed!")

if __name__ == "__main__":
    main()
