from detector.rules import analyze_text


def cats(result):
    return {m["category"] for m in result["matches"]}


def test_english_kyc_scam_is_high():
    r = analyze_text("Dear SBI customer, your account will be blocked today. Update KYC immediately at http://sbi-kyc-update.xyz")
    assert r["level"] == "high"
    assert {"account_threat", "urgency"} <= cats(r)


def test_hinglish_scam_is_high():
    r = analyze_text("Aapka SBI account band ho jayega. Abhi KYC update karo, link par click karo: bit.ly/xyz")
    assert r["level"] == "high"
    assert "account_threat" in cats(r)


def test_arabic_english_mixed_scam_is_high():
    r = analyze_text("عزيزي العميل، تم تعليق حسابك في بنك الراجحي. اضغط هنا لتحديث بياناتك فورا")
    assert r["level"] == "high"
    assert "account_threat" in cats(r)


def test_lottery_fee_scam_is_high():
    r = analyze_text("Congratulations! You have won Rs 25,00,000 in KBC lucky draw. Pay Rs 5000 registration fee to claim")
    assert r["level"] == "high"
    assert {"prize_lure", "payment_trick"} <= cats(r)


def test_otp_request_detected():
    r = analyze_text("Sir I am from bank, please share your OTP and CVV to verify")
    assert "credential_request" in cats(r)


def test_real_otp_message_is_low():
    r = analyze_text("123456 is your OTP for login. Do not share OTP with anyone. - HDFC Bank")
    assert r["level"] == "low"
    assert "credential_request" not in cats(r)


def test_normal_message_is_zero():
    r = analyze_text("Hi, are we meeting at 5pm tomorrow?")
    assert r["score"] == 0


def test_arabic_indic_digits_are_normalized():
    r = analyze_text("خلال ٢٤ ساعة")
    assert "urgency" in cats(r)