import streamlit as st
from generate_Corep import generate_corep_json
from render_Corep import recompute_total, validate_corep

st.set_page_config(page_title="COREP Reporting Assistant", layout="centered")

st.title("LLM-Assisted COREP Reporting Assistant")
st.write(
    "Enter a capital scenario. The system will retrieve PRA rules, "
    "populate the COREP Own Funds template, validate it, and show an audit log."
)

# Input box
scenario = st.text_area(
    "Capital scenario",
    placeholder="Example: CET1: 10m, AT1: 2m, Tier 2: 3m",
    height=120,
)

if st.button("Generate COREP Report"):
    if not scenario.strip():
        st.warning("Please enter a scenario.")
    else:
        try:
            # Generate structured output
            corep_output = generate_corep_json(scenario)

            # Recompute TOTAL deterministically
            recompute_total(corep_output)

            # Display table
            st.subheader("COREP C01.00 – Own Funds")

            table_data = []
            for field in corep_output["fields"]:
                table_data.append({
                    "Row": field["row"],
                    "Field": field["name"],
                    "Value (GBP)": field["value"]
                })

            st.table(table_data)

            # Validation (reuse your existing logic)
            st.subheader("Validation")

            values = {f["field_code"]: f["value"] for f in corep_output["fields"]}
            warnings = []

            for code in ["CET1", "AT1", "T2"]:
                if values.get(code) is None:
                    warnings.append(f"Missing value for {code}.")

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

            if not warnings:
                st.success("All values present and consistent.")
            else:
                for w in warnings:
                    st.warning(w)

            # Audit log
            st.subheader("Audit Log")

            for field in corep_output["fields"]:
                with st.expander(f"{field['name']}"):
                    st.write(f"**Value:** {field['value']}")
                    st.write(f"**Justification:** {field['justification']}")
                    st.write("**Rules used:**")
                    for rule in field["rule_references"]:
                        st.write(f"- {rule}")

        except Exception as e:
            st.error("Error generating COREP report.")
            st.exception(e)
