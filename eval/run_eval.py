import json, requests, os
backend = os.environ.get("BACKEND_URL","http://localhost:8000/analyze")
with open("eval/cases/cases.json","r") as f:
    cases = json.load(f)
ok = 0
for c in cases:
    files = {
        "sprintax": ("dummy.pdf", b"%PDF-1.4 dummy", "application/pdf"),
        "w2_or_1042s": ("dummy2.pdf", b"%PDF-1.4 dummy", "application/pdf"),
    }
    data = c["inputs"]
    r = requests.post(backend, files=files, data=data, timeout=30)
    if r.status_code != 200:
        print("FAIL", c["name"], "http", r.status_code); continue
    payload = r.json()
    types = {f["type"] for f in payload.get("findings",[])}
    ok_treaty = ("treaty_missed" in types) == c["expect"]["has_treaty"]
    ok_fica = ("fica_refund" in types) == c["expect"]["has_fica"]
    if ok_treaty and ok_fica:
        ok += 1; print("PASS", c["name"])
    else:
        print("MISMATCH", c["name"], types, c["expect"])
print(f"{ok}/{len(cases)} cases passed")
