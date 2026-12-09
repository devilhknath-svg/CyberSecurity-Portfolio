import requests
import csv
from datetime import datetime
import time

url = input("Enter website URL: ")

if not url.startswith(("http://", "https://")):
    url = "https://" + url

try:
    start = time.time()
    response = requests.get(url, timeout=15)
    end = time.time()

    status = response.status_code
    speed = round(end - start, 2)

    print("\n===== WEBSITE REPORT =====")
    print("Website:", url)
    print("Status:", status)
    print("Response Time:", speed, "seconds")

    with open("website_report.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Website", "Status", "Response Time", "Date"])
        writer.writerow([
            url,
            status,
            speed,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ])

    print("\nReport saved: website_report.csv")

except requests.RequestException as e:
    print("Connection Error:", e)
