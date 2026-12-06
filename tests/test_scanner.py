from fastapi.testclient import TestClient
from src.main import app
from src.classifier import scan_text

client = TestClient(app)
SAMPLE = "INVOICE No INV-1024\nBill To: ABC Ltd\nTotal Due: BDT 12,500.00\nDate: 2026-12-01\nContact: info@abc.com"

def test_classify_invoice():
    r = scan_text(SAMPLE)
    assert r.doc_type == "Invoice"
    assert r.fields["amount"] == "12,500.00"
    assert r.fields["invoice_no"] == "INV-1024"

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_scan_and_list():
    resp = client.post("/scan", files={"file": ("inv.txt", SAMPLE.encode(), "text/plain")})
    assert resp.status_code == 200
    assert resp.json()["type"] == "Invoice"
    assert len(client.get("/documents").json()) >= 1

def test_unknown_doc():
    assert scan_text("hello world random notes").doc_type == "Other"
