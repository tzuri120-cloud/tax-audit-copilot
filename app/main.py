from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import json
from app.tools.pdf_read import parse_sprintax_summary, parse_w2


from dateutil.relativedelta import relativedelta  # placeholder import
from datetime import date

app = FastAPI(title="Tax Audit Copilot")

def is_nonresident_f1(first_entry_year: int, tax_year: int) -> bool:
    try:
        return (tax_year - first_entry_year) < 5
    except Exception:
        return False

def estimate_fica_refund(ss: float, medicare: float, visa: str, residency: str) -> float:
    if not visa:
        return 0.0
    v = visa.upper()
    if v in ["F-1","J-1"] and residency.lower()=="nonresident":
        return round(max(0.0, ss)+max(0.0, medicare),2)
    return 0.0

TREATIES = [
    {"country":"Germany","income_type":"wages","article":"20","limit_usd":5000,
     "conditions":["student/trainee","duration<=2y"], "cite":"IRS Pub 901, DEU Art.20"},
    {"country":"India","income_type":"wages","article":"21","limit_usd":5000,
     "conditions":["student/trainee"], "cite":"IRS Pub 901, IND Art.21"},
    {"country":"Israel","income_type":"fellowship","article":"23","limit_usd":3000,
     "conditions":["student","purpose=study"], "cite":"IRS Pub 901, ISR Art.23"},
    {"country":"China","income_type":"wages","article":"20","limit_usd":5000,
     "conditions":["student/trainee","duration<=1y"], "cite":"IRS Pub 901, CHN Art.20"},
    {"country":"Korea","income_type":"wages","article":"20","limit_usd":2000,
     "conditions":["student/trainee"], "cite":"IRS Pub 901, KOR Art.20"}
]

def find_treaty(country: str, income_type: str):
    for t in TREATIES:
        if t["country"].lower()==(country or "").lower() and t["income_type"]==income_type:
            return t
    return None

class AnalyzeResponse(BaseModel):
    findings: list
    audit_log: list
    report_md: str

@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(
    sprintax: UploadFile = File(...),
    w2_or_1042s: UploadFile = File(...),
    country: Optional[str] = Form(None),
    visa: Optional[str] = Form(None),
    entry_year: Optional[int] = Form(None),
    tax_year: Optional[int] = Form(2024),
    declared_residency: Optional[str] = Form("nonresident"),
    income_type: Optional[str] = Form("wages"),
    w2_box1: Optional[float] = Form(None),
    fica_ss: Optional[float] = Form(None),
    fica_medicare: Optional[float] = Form(None)
):
        # ---- Read uploaded files into bytes
    s_bytes = await sprintax.read()
    w_bytes = await w2_or_1042s.read()

    # ---- Try to parse fields from the PDFs
    sx = parse_sprintax_summary(s_bytes)
    w2p = parse_w2(w_bytes)

    # Prefer typed form values; fall back to parsed values when missing
    country = country or sx.get("country")
    visa = visa or sx.get("visa")
    entry_year = entry_year or sx.get("entry_year")
    declared_residency = declared_residency or (sx.get("declared_residency") or "nonresident")

    if w2_box1 is None:
        w2_box1 = w2p.get("w2_box1")
    if fica_ss is None:
        fica_ss = w2p.get("fica_ss")
    if fica_medicare is None:
        fica_medicare = w2p.get("fica_medicare")

    audit, findings = [], []
    audit.append({
        "step": "parse",
        "message": "Parsed PDFs (pdfplumber/OCR) with manual overrides if provided.",
        "parsed": {
            "country": country, "visa": visa, "entry_year": entry_year,
            "declared_residency": declared_residency,
            "w2_box1": w2_box1, "fica_ss": fica_ss, "fica_medicare": fica_medicare
        }
    })

    audit, findings = [], []
    audit.append({"step":"parse","message":"Using provided fields (no OCR in MVP)"})
    residency_calc_nonresident = False
    if visa and entry_year:
        residency_calc_nonresident = is_nonresident_f1(entry_year, tax_year) if visa.upper()=="F-1" else False
        audit.append({"step":"residency","visa":visa,"entry_year":entry_year,"tax_year":tax_year,"nonresident_via_calc":residency_calc_nonresident})

    if declared_residency and residency_calc_nonresident and declared_residency.lower()!="nonresident":
        findings.append({"type":"residency_mismatch","delta_refund":0,"confidence":0.8,
                         "details":"Calculated nonresident via F-1 < 5 calendar years; filing marked resident."})

    treaty = find_treaty(country or "", income_type or "wages")
    if treaty and w2_box1:
        possible_exemption = min(w2_box1, float(treaty["limit_usd"]))
        if possible_exemption > 0:
            findings.append({"type":"treaty_missed","delta_refund":round(possible_exemption,2),
                             "confidence":0.75,"article":treaty["article"],
                             "cite":treaty["cite"],
                             "details":f"Potential {country} treaty {treaty['article']} up to ${treaty['limit_usd']}."})
            audit.append({"step":"treaty","country":country,"income_type":income_type,
                          "article":treaty["article"],"limit":treaty["limit_usd"]})
    else:
        audit.append({"step":"treaty","message":"No matching treaty in MVP index or missing income data."})

    fica_refund = estimate_fica_refund(float(fica_ss or 0), float(fica_medicare or 0), visa or "", declared_residency or "nonresident")
    if fica_refund > 0:
        findings.append({"type":"fica_refund","delta_refund":fica_refund,"confidence":0.9,
                         "cite":"IRS Pub 519 (FICA exemption for F-1/J-1 nonresidents)",
                         "details":"Possible refund of SS/Medicare withheld."})
        audit.append({"step":"fica","fica_ss":fica_ss,"fica_medicare":fica_medicare,"refund":fica_refund})

    total = round(sum(f.get("delta_refund",0) for f in findings),2)
    report_lines = ["# Tax Audit Copilot Report",
                    f"**Estimated potential refund:** ${total}",
                    "",
                    "## Findings"]
    if not findings:
        report_lines.append("- No clear refund opportunities detected under MVP rules.")
    else:
        for f in findings:
            report_lines.append(f"- **{f['type']}**: +${f['delta_refund']} (confidence {int(f['confidence']*100)}%)")
            if 'details' in f: report_lines.append(f"  - {f['details']}")
            if 'cite' in f: report_lines.append(f"  - Cite: {f['cite']}")
    report_lines.append("")
    report_lines.append("## Audit Trail")
    for a in audit:
        report_lines.append(f"- {json.dumps(a)}")
    report_md = "\n".join(report_lines)

    return JSONResponse({"findings":findings,"audit_log":audit,"report_md":report_md})
