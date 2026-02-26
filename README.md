# IP And Host Scanner

A lightweight multithreaded Python tool for validating website availability and performing DNS resolution.

## Description

CheckIP Host Scanner reads a list of domains or URLs from an input file, resolves each domain to its IP address, performs reverse DNS lookup (IP → hostname), and checks whether the website responds with an HTTP 200 status.

The tool uses concurrent threads for faster bulk processing and saves working results in a structured JSON output file.

## Features

- Multithreaded scanning
- Domain → IP resolution
- IP → reverse hostname lookup
- HTTP status validation (200 = UP)
- Automatic URL normalization
- JSON output format
- Optional custom output filename

## Requirements

- Python 3.8+
- requests

Install dependency:

pip install requests

## Usage

Basic:

python checkIp_Host.py sites.txt

Custom output file:

python checkIp_Host.py sites.txt output.json

## Input Format (sites.txt)

One domain or URL per line:

example.com  
https://google.com  
http://github.com  

## Output Example

[
    {
        "original_url": "http://example.com",
        "ip": "93.184.216.34",
        "reverse_hostname": "example.net",
        "verified_url": "http://example.net",
        "status": "UP"
    }
]

## Notes

- Only sites returning HTTP 200 are marked as UP.
- Reverse DNS may not match the original domain.
- SSL warnings are suppressed for invalid certificates.
- Default timeout is 5 seconds per request.