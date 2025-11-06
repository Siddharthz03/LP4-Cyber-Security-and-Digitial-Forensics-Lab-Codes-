# advanced_email_forensic.py
import re
import socket
import ipwhois
import geoip2.database

def is_private(ip):
    try:
        a, b = map(int, ip.split('.')[:2])
        if a == 10 or (a == 192 and b == 168): return True
        if a == 172 and 16 <= b <= 31: return True
        if a == 127 or (a == 169 and b == 254): return True
    except ValueError:
        pass
    return False

def clean_extract(field, header):
    pattern = rf"^{field}:\s*(.*?)(?:\n\S|\Z)"
    match = re.search(pattern, header, re.DOTALL | re.MULTILINE)
    if match:
        return match.group(1).replace("\n", "").strip()
    return "N/A"

def analyze_header(path):
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        header = f.read()

    print("=== EMAIL FORENSIC REPORT ===")

    fields = ["From", "To", "Subject", "Date", "Message-ID", "Return-Path", "Received-SPF"]
    header_data = {field: clean_extract(field, header) for field in fields}
    for k, v in header_data.items():
        print(f"{k}: {v}")

    ips = re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', header)
    public_ips = [ip for ip in ips if not is_private(ip)]
    print("\nAll Public IPs:")
    for ip in public_ips:
        print(" -", ip)

    if not public_ips:
        print("\nNo public IP found (may be internal email).")
        return

    originating_ip = public_ips[-1]
    print(f"\nLikely Originating IP: {originating_ip}")

    try:
        hostname = socket.gethostbyaddr(originating_ip)[0]
        print("Reverse DNS:", hostname)
    except Exception:
        print("Reverse DNS: Not found")

    # WHOIS Lookup
    try:
        whois_data = ipwhois.IPWhois(originating_ip).lookup_rdap()
        net = whois_data.get('network', {})
        print("\nWHOIS Info:")
        print("  Network Name:", net.get('name', 'N/A'))
        print("  Org:", net.get('org_name', 'N/A'))
        print("  Country:", net.get('country', 'N/A'))
        print("  ASN:", whois_data.get('asn', 'N/A'))
        print("  ASN Description:", whois_data.get('asn_description', 'N/A'))
    except Exception as e:
        print("WHOIS lookup failed:", e)

    try:
        reader = geoip2.database.Reader('GeoLite2-City.mmdb')  # Download free MaxMind DB
        response = reader.city(originating_ip)
        print("\nGeoIP Info:")
        print("  Country:", response.country.name)
        print("  City:", response.city.name)
        print("  ISP (from WHOIS):", whois_data.get('asn_description', 'N/A'))
        reader.close()
    except Exception:
        print("\nGeoIP: Unable to locate (GeoLite2 DB not found or no access).")

    # Basic Spoofing Check
    print("\n=== SECURITY VALIDATION ===")
    from_domain = header_data['From'].split('@')[-1].strip('>') if '@' in header_data['From'] else ''
    return_domain = header_data['Return-Path'].split('@')[-1].strip('>') if '@' in header_data['Return-Path'] else ''
    if from_domain and return_domain and from_domain != return_domain:
        print("⚠️ Possible Spoofing Detected: 'From' domain and 'Return-Path' mismatch.")
    else:
        print("✅ Header domain alignment OK (no spoofing detected).")

if __name__ == "__main__":
    path = input("Enter path to email header file: ")
    analyze_header(path)
