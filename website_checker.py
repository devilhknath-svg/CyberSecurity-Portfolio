import requests
import time

url = input("Enter website URL: ")

if not url.startswith(("http://", "https://")):
    url = "https://" + url

try:
    start = time.time()

    response = requests.get(url, timeout=10)

    end = time.time()

    print("\nWebsite:", url)
    print("Status Code:", response.status_code)
    print("Response Time:", round(end-start, 2), "seconds")

    if response.status_code == 200:
        print("Website is working!")
    else:
        print("Website responded with an issue.")

except requests.RequestException as e:
    print("Error:", e)
