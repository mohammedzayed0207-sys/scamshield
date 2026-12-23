from detector.extractor import extract_entities


def test_extracts_url_and_upi():
    msg = "Dear customer your SBI account is blocked. Update KYC at http://sbi-kyc-update.xyz or pay to refund@okaxis"
    result = extract_entities(msg)
    assert "http://sbi-kyc-update.xyz" in result["urls"]
    assert "refund@okaxis" in result["upi_ids"]


def test_phone_number():
    result = extract_entities("Call 9876543210 now")
    assert "9876543210" in result["phones"]