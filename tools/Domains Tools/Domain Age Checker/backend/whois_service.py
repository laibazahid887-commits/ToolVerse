import re
import socket
import json
import datetime
from urllib.parse import urlparse
import requests
import whois

def clean_domain(raw_url: str) -> str:
    """Extract clean domain name from URL or raw input string."""
    if not raw_url:
        return ""
    
    cleaned = raw_url.strip().lower()
    
    # Add protocol if missing for proper urlparse parsing
    if not cleaned.startswith(("http://", "https://")):
        cleaned = "https://" + cleaned
        
    try:
        parsed = urlparse(cleaned)
        netloc = parsed.netloc or parsed.path
        # Remove port if present
        domain = netloc.split(":")[0]
        # Remove leading www.
        if domain.startswith("www."):
            domain = domain[4:]
        # Remove trailing slashes or paths
        domain = domain.split("/")[0]
        return domain
    except Exception:
        # Regex fallback
        match = re.search(r'([a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)', raw_url)
        return match.group(1).lower() if match else raw_url.strip().lower()

def format_date(dt) -> str:
    """Safely format datetime object to YYYY-MM-DD string."""
    if not dt:
        return "N/A"
    if isinstance(dt, list):
        dt = dt[0]
    if isinstance(dt, str):
        return dt[:10]
    if isinstance(dt, (datetime.datetime, datetime.date)):
        return dt.strftime("%Y-%m-%d")
    return str(dt)[:10]

def parse_date_obj(dt):
    """Convert value to datetime object."""
    if not dt:
        return None
    if isinstance(dt, list):
        dt = dt[0]
    if isinstance(dt, (datetime.datetime, datetime.date)):
        if isinstance(dt, datetime.date) and not isinstance(dt, datetime.datetime):
            return datetime.datetime(dt.year, dt.month, dt.day)
        return dt
    if isinstance(dt, str):
        for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%d-%b-%Y", "%Y.%m.%d"):
            try:
                return datetime.datetime.strptime(dt[:19], fmt)
            except Exception:
                continue
    return None

def calculate_age_details(creation_date, expiration_date=None):
    """Calculate age in years, months, days and trust score."""
    create_dt = parse_date_obj(creation_date)
    if not create_dt:
        return {
            "age_string": "Unknown",
            "years": 0,
            "months": 0,
            "days": 0,
            "total_days": 0,
            "health_score": 50,
            "status_label": "Unknown Age"
        }
        
    now = datetime.datetime.now()
    expire_dt = parse_date_obj(expiration_date)
    if hasattr(create_dt, 'tzinfo') and create_dt.tzinfo is not None:
        create_dt = create_dt.replace(tzinfo=None)
    if expire_dt and hasattr(expire_dt, 'tzinfo') and expire_dt.tzinfo is not None:
        expire_dt = expire_dt.replace(tzinfo=None)
    if create_dt > now:
        create_dt = now

    import calendar

    # Exact calendar calculation
    years = now.year - create_dt.year
    months = now.month - create_dt.month
    days = now.day - create_dt.day

    if days < 0:
        months -= 1
        prev_month = (now.month - 1) if now.month > 1 else 12
        prev_year = now.year if now.month > 1 else (now.year - 1)
        days += calendar.monthrange(prev_year, prev_month)[1]

    if months < 0:
        years -= 1
        months += 12

    delta = now - create_dt
    total_days = delta.days

    parts = []
    if years > 0:
        parts.append(f"{years} yr{'s' if years > 1 else ''}")
    if months > 0:
        parts.append(f"{months} mo{'s' if months > 1 else ''}")
    if days > 0 or not parts:
        parts.append(f"{days} day{'s' if days > 1 else ''}")

    age_str = ", ".join(parts)

    return {
        "age_string": age_str,
        "years": years,
        "months": months,
        "days": days,
        "total_days": total_days
    }

def get_rdap_info(domain: str):
    """Fallback WHOIS using RDAP open REST API protocol."""
    try:
        url = f"https://rdap.org/domain/{domain}"
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            events = data.get("events", [])
            creation_date = None
            expiration_date = None
            updated_date = None
            
            for event in events:
                action = event.get("eventAction")
                date_str = event.get("eventDate")
                if action == "registration":
                    creation_date = date_str
                elif action == "expiration":
                    expiration_date = date_str
                elif action == "last changed":
                    updated_date = date_str
                    
            registrar = "Unknown"
            entities = data.get("entities", [])
            for entity in entities:
                roles = entity.get("roles", [])
                if "registrar" in roles:
                    vcards = entity.get("vcardArray", [])
                    if len(vcards) > 1:
                        for item in vcards[1]:
                            if item[0] == "fn":
                                registrar = item[3]
                                break

            return {
                "domain": domain,
                "creation_date": creation_date,
                "expiration_date": expiration_date,
                "updated_date": updated_date,
                "registrar": registrar,
                "status": "active" if creation_date else "unknown",
                "source": "RDAP Protocol"
            }
    except Exception:
        pass
    return None

def fetch_domain_whois(raw_domain_input: str) -> dict:
    """Fetch WHOIS domain information with fallback support."""
    domain = clean_domain(raw_domain_input)
    if not domain or "." not in domain:
        return {
            "input": raw_domain_input,
            "domain": domain or raw_domain_input,
            "error": "Invalid Domain Format",
            "age_string": "N/A",
            "years": 0,
            "creation_date": "N/A",
            "expiration_date": "N/A",
            "registrar": "N/A"
        }

    creation_date = None
    expiration_date = None
    updated_date = None
    registrar = "Unknown"
    domain_status = "Active"
    
    # Attempt 1: Standard python-whois library
    try:
        w = whois.whois(domain)
        if w:
            creation_date = w.creation_date
            expiration_date = w.expiration_date
            updated_date = w.updated_date
            if w.registrar:
                registrar = w.registrar if isinstance(w.registrar, str) else w.registrar[0]
            if w.status:
                domain_status = w.status if isinstance(w.status, str) else w.status[0]
    except Exception:
        pass

    # Attempt 2: Fallback to RDAP protocol if creation_date missing
    if not creation_date:
        rdap_data = get_rdap_info(domain)
        if rdap_data:
            creation_date = rdap_data.get("creation_date")
            expiration_date = rdap_data.get("expiration_date") or expiration_date
            updated_date = rdap_data.get("updated_date") or updated_date
            if rdap_data.get("registrar") and rdap_data["registrar"] != "Unknown":
                registrar = rdap_data["registrar"]

    age_info = calculate_age_details(creation_date, expiration_date)

    return {
        "input": raw_domain_input,
        "domain": domain,
        "creation_date": format_date(creation_date),
        "expiration_date": format_date(expiration_date),
        "updated_date": format_date(updated_date),
        "registrar": registrar,
        "domain_status": str(domain_status)[:40],
        "age_string": age_info["age_string"],
        "years": age_info["years"],
        "months": age_info["months"],
        "days": age_info["days"],
        "total_days": age_info["total_days"],
        "checked_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
