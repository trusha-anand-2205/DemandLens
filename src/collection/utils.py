import re

def clean_number(text):
    """
    Converts:
    '1,234' -> 1234
    '12k' -> 12000
    '1.2M' -> 1200000
    None -> None
    """
    if text is None:
        return None

    text = str(text).lower().strip()
    text = text.replace(",", "")

    match = re.match(r"([0-9]*\.?[0-9]+)([km]?)", text)
    if not match:
        return None

    num = float(match.group(1))
    suffix = match.group(2)

    if suffix == "k":
        num *= 1000
    elif suffix == "m":
        num *= 1000000

    return int(num)


def safe_float(x):
    try:
        return float(x)
    except:
        return None


def safe_int(x):
    try:
        return int(x)
    except:
        return None
