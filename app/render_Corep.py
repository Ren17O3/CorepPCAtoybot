from generate_Corep import generate_corep_json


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
    print("\nVALIDATION")
    print("-" * 60)

    values = {f["field_code"]: f["value"] for f in data["fields"]}

    warnings = []

    # Check for missing fields
    for code in ["CET1", "AT1", "T2"]:
        if values.get(code) is None:
            warnings.append(f"Missing value for {code}.")

    # Total validation (only if inputs exist)
    cet1 = values.get("CET1")
    at1 = values.get("AT1")
    t2 = values.get("T2")
    total = values.get("TOTAL")

    if None not in (cet1, at1, t2, total):
        expected_total = cet1 + at1 + t2
        if total != expected_total:
            warnings.append(
                f"Inconsistent TOTAL. Expected {expected_total:,}, got {total:,}."
            )

    # Output results
    if not warnings:
        print("✔ All values present and consistent.")
    else:
        print("⚠ Issues detected:")
        for w in warnings:
            print(" -", w)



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


def recompute_total(data):
    values = {f["field_code"]: f["value"] for f in data["fields"]}

    cet1 = values.get("CET1") or 0
    at1 = values.get("AT1") or 0
    t2 = values.get("T2") or 0

    correct_total = cet1 + at1 + t2

    for field in data["fields"]:
        if field["field_code"] == "TOTAL":
            field["value"] = correct_total
            field["justification"] = (
                "Total own funds calculated as the sum of CET1, AT1, and Tier 2 capital."
            )
            field["rule_references"] = ["Own Funds 2.1", "Own Funds 2.2"]

