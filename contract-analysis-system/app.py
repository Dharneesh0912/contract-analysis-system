import re
import os
import sys


def analyze_contract(filepath=None, text=None, source_name=None):
    """Reads a contract and extracts basic entities using regex.

    If `text` is provided, it will be used directly instead of reading a file.

    Returns a dict with the analysis results.
    """
    result = {
        "file": source_name or filepath,
        "effective_date": None,
        "parties": [],
        "text": None,
        "error": None,
    }

    if text is None:
        if not filepath:
            result["error"] = "No contract source provided."
            return result

        if not os.path.exists(filepath):
            result["error"] = f"Contract file not found at {filepath}"
            return result

        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()

    result["text"] = text

    # Extract Effective Date (multiple common formats)
    date_patterns = [
        r"Effective Date[:\s-]*([A-Za-z]+ \d{1,2}, \d{4})",
        r"Effective Date[:\s-]*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})",
        r"Effective Date[:\s-]*([0-9]{4}-[0-9]{2}-[0-9]{2})",
        r"^Date[:\s-]*([A-Za-z]+ \d{1,2}, \d{4})",
        r"^Date[:\s-]*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})",
    ]

    for pattern in date_patterns:
        date_match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if date_match:
            result["effective_date"] = date_match.group(1).strip()
            break

    # Extract Parties from common patterns
    party_lines = re.findall(
        r"^(?:Party [A-Z]|Disclosing Party|Receiving Party|Party|Company)[:\-]\s*(.+)$",
        text,
        re.IGNORECASE | re.MULTILINE,
    )

    if party_lines:
        cleaned = []
        for line in party_lines:
            item = line.strip().rstrip(".,")
            if item:
                cleaned.append(item)

        # Deduplicate while preserving order
        seen = set()
        unique = []
        for p in cleaned:
            if p.lower() not in seen:
                seen.add(p.lower())
                unique.append(p)
        result["parties"] = unique

    return result


def print_analysis(result):
    if result.get("error"):
        print(f"Error: {result['error']}")
        return

    print("--- Contract Analysis Report ---")
    print(f"File: {result['file']}\n")

    if result.get("effective_date"):
        print(f"[*] Effective Date: {result['effective_date']}")
    else:
        print("[*] Effective Date: Not Found")

    if result.get("parties"):
        print(f"[*] Parties Identified: {', '.join(result['parties'])}")
    else:
        print("[*] Parties Identified: Not Found")

    print("\n--------------------------------")


if __name__ == "__main__":
    contract_path = os.path.join(os.path.dirname(__file__), "data", "contract.txt")
    analysis = analyze_contract(contract_path)
    print_analysis(analysis)
