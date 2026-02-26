import socket
import requests
import json
import os
import sys
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

# --- CONFIG ---
MAX_THREADS = 40
TIMEOUT = 5


def normalize_url(url):
    url = url.strip()
    if not url:
        return None
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    return url


def resolve_reverse_hostname(ip):
    try:
        hostname, _, _ = socket.gethostbyaddr(ip)
        return hostname
    except socket.herror:
        return None


def check_working_ip(url):
    url = normalize_url(url)
    if not url:
        return None

    parsed = urlparse(url)
    domain = parsed.netloc

    result = {
        "original_url": url,
        "ip": None,
        "reverse_hostname": None,
        "verified_url": None,
        "status": "DOWN"
    }

    try:
        # Resolve domain → IP
        ip_addr = socket.gethostbyname(domain)
        result["ip"] = ip_addr

        # Reverse resolve IP → hostname
        reverse_host = resolve_reverse_hostname(ip_addr)
        result["reverse_hostname"] = reverse_host

        # Build verified URL if reverse hostname exists
        if reverse_host:
            verified_url = f"{parsed.scheme}://{reverse_host}"
            result["verified_url"] = verified_url
        else:
            result["verified_url"] = url

        # Test site response
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, timeout=TIMEOUT, verify=False, headers=headers)

        if response.status_code == 200:
            result["status"] = "UP"
            print(f"[LIVE] {ip_addr} ({reverse_host}) <- {url}")
            return result

    except (socket.error, requests.RequestException):
        pass

    return None


def main():
    if len(sys.argv) < 2:
        print("Usage: python script.py input.txt [output.json]")
        return

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else f"working_ips_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        urls = list(set(line.strip() for line in f if line.strip()))

    print(f"Testing {len(urls)} sites...")

    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        results = list(executor.map(check_working_ip, urls))

    working_list = [r for r in results if r is not None]

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(working_list, f, indent=4)

    print(f"\nFinished! Found {len(working_list)} working sites.")
    print(f"Results saved to {output_file}")


if __name__ == "__main__":
    requests.packages.urllib3.disable_warnings()
    main()