import json


corep_output = {
    "template": "C01.00 Own Funds",
    "fields": [
        {
            "row": "010",
            "field_code": "CET1",
            "name": "Common Equity Tier 1 capital",
            "value": 10000000,
            "currency": "GBP",
            "justification": "Classified as Tier 1 own funds.",
            "rule_references": ["Own Funds 3.1", "Own Funds 3A.1"]
        },
        {
            "row": "020",
            "field_code": "AT1",
            "name": "Additional Tier 1 capital",
            "value": 2000000,
            "currency": "GBP",
            "justification": "Additional Tier 1 capital instrument.",
            "rule_references": ["Own Funds 3.1"]
        },
        {
            "row": "030",
            "field_code": "T2",
            "name": "Tier 2 capital",
            "value": 3000000,
            "currency": "GBP",
            "justification": "Subordinated liabilities qualifying as Tier 2.",
            "rule_references": ["Own Funds 3.2", "Own Funds 3D.1"]
        },
        {
            "row": "040",
            "field_code": "TOTAL",
            "name": "Total own funds",
            "value": 15000000,
            "currency": "GBP",
            "justification": "Sum of CET1, AT1, and Tier 2 capital.",
            "rule_references": ["Own Funds 2.1", "Own Funds 2.2"]
        }
    ]
}


def render_corep_table(data):
    print("\nCOREP TEMPLATE:", data["template"])
    print("-" * 60)
    print(f"{'Row':<6} {'Field':<40} {'Value (GBP)':>12}")
    print("-" * 60)

    for field in data["fields"]:
        value = f"{field['value']:,}" if field["value"] is not None else "N/A"
        print(f"{field['row']:<6} {field['name']:<40} {value:>12}")

    print("-" * 60)


def validate_corep(data):
    values = {f["field_code"]: f["value"] for f in data["fields"]}

    cet1 = values.get("CET1", 0) or 0
    at1 = values.get("AT1", 0) or 0
    t2 = values.get("T2", 0) or 0
    total = values.get("TOTAL", 0) or 0

    expected_total = cet1 + at1 + t2

    print("\nVALIDATION")
    print("-" * 60)

    if total == expected_total:
        print("✔ Total own funds is consistent.")
    else:
        print("✖ Inconsistency detected!")
        print(f"Expected TOTAL: {expected_total:,}")
        print(f"Reported TOTAL: {total:,}")


def print_audit_log(data):
    print("\nAUDIT LOG")
    print("-" * 60)

    for field in data["fields"]:
        print(f"\nField: {field['name']}")
        print(f"Value: {field['value']:,}")
        print("Justification:", field["justification"])
        print("Rules used:")
        for rule in field["rule_references"]:
            print(f"  - {rule}")


if __name__ == "__main__":
    render_corep_table(corep_output)
    validate_corep(corep_output)
    print_audit_log(corep_output)

