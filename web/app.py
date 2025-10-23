import streamlit as st
import requests

st.set_page_config(page_title="Tax Audit Copilot", layout="centered")
st.title("🧾 Tax Audit Copilot (MVP)")
st.markdown("Upload **Sprintax PDF** and **W-2/1042-S**. Optionally override fields for accuracy.")

backend_url = st.text_input("Backend URL", value="http://localhost:8000/analyze")

with st.form("audit_form"):
    sprintax = st.file_uploader("Sprintax PDF", type=["pdf"])
    w2 = st.file_uploader("W-2 or 1042-S (PDF)", type=["pdf"])

    col1, col2 = st.columns(2)
    with col1:
        country = st.selectbox("Country", ["","Germany","India","Israel","China","Korea"])
        visa = st.selectbox("Visa", ["","F-1","J-1","H-1B"])
        income_type = st.selectbox("Income Type", ["wages","fellowship"])
    with col2:
        entry_year = st.number_input("First U.S. entry year (F-1 SPT)", min_value=1990, max_value=2100, value=2024, step=1)
        tax_year = st.number_input("Tax year", min_value=2000, max_value=2100, value=2024, step=1)
        declared_residency = st.selectbox("Declared residency in filing", ["nonresident","resident"])

    st.markdown("**Optional W-2 boxes:**")
    c1,c2,c3 = st.columns(3)
    with c1: w2_box1 = st.number_input("W-2 Box 1 (wages)", min_value=0.0, value=12000.0, step=100.0)
    with c2: fica_ss = st.number_input("FICA SS withheld", min_value=0.0, value=744.0, step=10.0)
    with c3: fica_medicare = st.number_input("FICA Medicare withheld", min_value=0.0, value=174.0, step=10.0)

    submitted = st.form_submit_button("Run Audit")
    if submitted:
        if not sprintax or not w2:
            st.error("Please upload both PDFs.")
        else:
            files = {
                "sprintax": (sprintax.name, sprintax.getvalue(), "application/pdf"),
                "w2_or_1042s": (w2.name, w2.getvalue(), "application/pdf"),
            }
            data = {
                "country": country, "visa": visa, "entry_year": int(entry_year),
                "tax_year": int(tax_year), "declared_residency": declared_residency,
                "income_type": income_type, "w2_box1": float(w2_box1),
                "fica_ss": float(fica_ss), "fica_medicare": float(fica_medicare),
            }
            try:
                resp = requests.post(backend_url, files=files, data=data, timeout=60)
                if resp.status_code == 200:
                    payload = resp.json()
                    st.success("Audit completed.")
                    st.subheader("Findings")
                    total = sum(f.get("delta_refund",0) for f in payload.get("findings",[]))
                    st.write(f"**Estimated potential refund: ${total:.2f}**")
                    for f in payload.get("findings", []):
                        st.write(f"- **{f['type']}**: +${f['delta_refund']} (confidence {int(f['confidence']*100)}%)")
                        if 'details' in f: st.caption(f"  {f['details']}")
                        if 'cite' in f: st.caption(f"  Cite: {f['cite']}")
                    st.subheader("Audit Report (Markdown)")
                    st.code(payload.get("report_md",""), language="markdown")
                    st.download_button("Download Report.md", payload.get("report_md",""), file_name="tax_audit_report.md")
                else:
                    st.error(f"Backend error {resp.status_code}: {resp.text}")
            except Exception as e:
                st.error(f"Request failed: {e}")
