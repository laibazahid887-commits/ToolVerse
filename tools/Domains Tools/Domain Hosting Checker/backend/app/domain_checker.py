import socket
import re
import urllib.parse
from datetime import datetime
import requests

def format_date(val):
    """Formats datetime objects, lists of datetimes, or strings into standard YYYY-MM-DD HH:MM:SS format."""
    if not val:
        return "N/A"
    
    if isinstance(val, list):
        val = val[0]
        
    if isinstance(val, datetime):
        return val.strftime("%Y-%m-%d %H:%M:%S")
        
    val_str = str(val).strip()
    # Try parsing ISO or common WHOIS date strings
    for fmt in (
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%d-%b-%Y",
        "%Y.%m.%d"
    ):
        try:
            dt = datetime.strptime(val_str.split('.')[0].replace('Z', ''), fmt.replace('.%fZ', '').replace('Z', ''))
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            continue
            
    return val_str

def extract_domain_and_url(raw_input: str):
    """Cleans input string to return normalized given_url and canonical domain name."""
    raw_input = raw_input.strip()
    if not raw_input.startswith(("http://", "https://")):
        raw_input = "https://" + raw_input
        
    parsed = urllib.parse.urlparse(raw_input)
    hostname = parsed.hostname or raw_input
    
    # Remove port if present
    if ":" in hostname:
        hostname = hostname.split(":")[0]
        
    # Strip leading www. if desired, but keep canonical domain
    domain = hostname.lower()
    given_url = f"https://{domain}/"
    return given_url, domain

def get_server_ip(domain: str) -> str:
    """Resolves DNS A record for the domain."""
    try:
        ip = socket.gethostbyname(domain)
        return ip
    except Exception:
        # Fallback to www.domain
        try:
            ip = socket.gethostbyname(f"www.{domain}")
            return ip
        except Exception:
            return "N/A"

def get_hosting_info(ip: str) -> dict:
    """Fetches ASN and Hosting Provider details for given IP."""
    if not ip or ip == "N/A":
        return {"hosting": "Unknown Provider / Unresolved IP", "isp": "Unknown", "country": "Unknown"}
        
    try:
        # Query free IP API endpoint
        resp = requests.get(f"http://ip-api.com/json/{ip}?fields=status,country,isp,org,as,asname", timeout=4)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("status") == "success":
                as_str = data.get("as", "")
                isp_str = data.get("isp", "")
                org_str = data.get("org", "")
                
                provider_name = org_str or isp_str
                if as_str:
                    if provider_name and provider_name.lower() in as_str.lower():
                        hosting_str = as_str
                    else:
                        hosting_str = f"{as_str} {provider_name}".strip()
                else:
                    hosting_str = provider_name or "Unknown Hosting Provider"

                    
                return {
                    "hosting": hosting_str,
                    "isp": isp_str,
                    "country": data.get("country", "Unknown")
                }
    except Exception:
        pass
        
    return {"hosting": f"Server IP: {ip}", "isp": "Unknown", "country": "Unknown"}

def get_whois_data_rdap(domain: str) -> dict:
    """Fallback WHOIS lookup using RDAP (Registration Data Access Protocol) HTTP endpoints."""
    try:
        # Fetch RDAP info from rdap.org
        res = requests.get(f"https://rdap.org/domain/{domain}", timeout=5)
        if res.status_code == 200:
            data = res.json()
            
            # Registrar
            entities = data.get("entities", [])
            registrar = "N/A"
            for entity in entities:
                roles = entity.get("roles", [])
                if "registrar" in roles:
                    vcard = entity.get("vcardArray", [])
                    if len(vcard) > 1:
                        for item in vcard[1]:
                            if item[0] == "fn":
                                registrar = item[3]
                                break
            
            # Name Servers
            ns_list = []
            for ns in data.get("nameservers", []):
                ns_name = ns.get("ldhName", "")
                if ns_name:
                    ns_list.append(ns_name.upper())
            name_servers = " , ".join(ns_list) if ns_list else "N/A"
            
            # Event dates
            events = data.get("events", [])
            creation_date = "N/A"
            expiration_date = "N/A"
            updation_date = "N/A"
            
            for evt in events:
                action = evt.get("eventAction", "")
                date_val = evt.get("eventDate", "")
                if action == "registration":
                    creation_date = format_date(date_val)
                elif action == "expiration":
                    expiration_date = format_date(date_val)
                elif action in ("last changed", "last updated"):
                    updation_date = format_date(date_val)
                    
            return {
                "registrar": registrar,
                "name_servers": name_servers,
                "creation_date": creation_date,
                "expiration_date": expiration_date,
                "updation_date": updation_date
            }
    except Exception:
        pass
    return {}

def check_domain_hosting(raw_input: str) -> dict:
    """
    Main orchestration function to perform complete Domain & Hosting lookup.
    Returns dictionary with exact keys required for the result table:
    - given_url
    - domain
    - hosting
    - registrar
    - server_ip
    - name_servers
    - creation_date
    - expiration_date
    - updation_date
    """
    given_url, domain = extract_domain_and_url(raw_input)
    server_ip = get_server_ip(domain)
    hosting_data = get_hosting_info(server_ip)
    
    registrar = "N/A"
    name_servers = "N/A"
    creation_date = "N/A"
    expiration_date = "N/A"
    updation_date = "N/A"
    
    # Try python-whois library
    try:
        import whois
        w = whois.whois(domain)
        
        # Registrar
        reg_val = getattr(w, "registrar", None)
        if isinstance(reg_val, list):
            reg_val = reg_val[0]
        if reg_val:
            registrar = str(reg_val).strip()
            
        # Name Servers
        ns_val = getattr(w, "name_servers", None)
        if ns_val:
            if isinstance(ns_val, (list, set)):
                clean_ns = [str(n).strip().upper() for n in ns_val if n]
                name_servers = " , ".join(clean_ns)
            else:
                name_servers = str(ns_val).strip().upper()
                
        # Dates
        creation_date = format_date(getattr(w, "creation_date", None))
        expiration_date = format_date(getattr(w, "expiration_date", None))
        updation_date = format_date(getattr(w, "updated_date", None))
        
    except Exception:
        # Fallback to RDAP WHOIS lookup
        rdap_data = get_whois_data_rdap(domain)
        if rdap_data:
            registrar = rdap_data.get("registrar") or registrar
            name_servers = rdap_data.get("name_servers") or name_servers
            creation_date = rdap_data.get("creation_date") or creation_date
            expiration_date = rdap_data.get("expiration_date") or expiration_date
            updation_date = rdap_data.get("updation_date") or updation_date
            
    # Final check if any value is still N/A, try RDAP backup
    if registrar == "N/A" or name_servers == "N/A" or creation_date == "N/A":
        rdap_data = get_whois_data_rdap(domain)
        if rdap_data:
            if registrar == "N/A" and rdap_data.get("registrar"):
                registrar = rdap_data["registrar"]
            if name_servers == "N/A" and rdap_data.get("name_servers"):
                name_servers = rdap_data["name_servers"]
            if creation_date == "N/A" and rdap_data.get("creation_date"):
                creation_date = rdap_data["creation_date"]
            if expiration_date == "N/A" and rdap_data.get("expiration_date"):
                expiration_date = rdap_data["expiration_date"]
            if updation_date == "N/A" and rdap_data.get("updation_date"):
                updation_date = rdap_data["updation_date"]

    return {
        "given_url": given_url,
        "domain": domain,
        "hosting": hosting_data.get("hosting", "N/A"),
        "registrar": registrar,
        "server_ip": server_ip,
        "name_servers": name_servers,
        "creation_date": creation_date,
        "expiration_date": expiration_date,
        "updation_date": updation_date,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
