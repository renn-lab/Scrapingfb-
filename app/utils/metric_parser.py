import re
from typing import Optional

def parse_metric(metric_str: str) -> Optional[int]:
    """
    Parses a metric string like '1.2K', '3.4M', '2B', '1,2 jt', '123 rb' into an integer.
    Returns None if parsing fails.
    """
    if not metric_str:
        return None

    # Normalize: lowercase, remove spaces, replace comma with dot for decimals
    s = metric_str.lower().replace(" ", "").replace(",", ".")
    
    # Remove non-numeric/suffix characters (keep digits and dots)
    # But wait, we need to handle suffixes.
    
    multiplier = 1.0
    
    if "k" in s:
        multiplier = 1000.0
        s = s.replace("k", "")
    elif "m" in s:
        multiplier = 1000000.0
        s = s.replace("m", "")
    elif "b" in s:
        multiplier = 1000000000.0
        s = s.replace("b", "")
    elif "jt" in s: # Juta (Million in Indonesian)
        multiplier = 1000000.0
        s = s.replace("jt", "")
    elif "rb" in s: # Ribu (Thousand in Indonesian)
        multiplier = 1000.0
        s = s.replace("rb", "")
        
    # Remove any other remaining non-digit/dot characters just in case
    # (e.g. "views", "times", etc.)
    s = re.sub(r"[^0-9\.]", "", s)
    
    try:
        value = float(s)
        return int(value * multiplier)
    except ValueError:
        return None
