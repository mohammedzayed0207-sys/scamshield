import re
import unicodedata
from dataclasses import dataclass

_ARABIC_MARKS = re.compile(r"[\u064B-\u065F\u0670\u0640]")
_DIGITS = {ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")}
_DIGITS.update({ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")})


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    for ch in ("\u200b", "\u200c", "\u200d"):
        text = text.replace(ch, "")
    text = text.replace("’", "'").replace("‘", "'")
    text = text.translate(_DIGITS)
    text = _ARABIC_MARKS.sub("", text)
    text = re.sub("[أإآ]", "ا", text)
    text = text.lower()
    return re.sub(r"\s+", " ", text).strip()


# Phrases real banks use in genuine OTP messages. Removed before checking.
SAFE_PHRASES = [
    r"\b(?:do\s*not|don't|dont|never)\s+(?:share|disclose|give|tell|reveal)\s+(?:this\s+|your\s+|the\s+)?(?:otp|code|pin|cvv|password)(?:\s+with\s+(?:anyone|anybody|others|any\s*one))?",
    r"\bkisi\s+(?:ke\s+saath|ko)\s+(?:bhi\s+)?(?:share\s+)?(?:na|mat)\s+(?:kare|karein|kijiye|batayein|batao)\b",
    r"لا\s*(?:تشارك|تعطي|تخبر|تفصح)\w*(?:\s*(?:هذا\s*)?(?:الرمز|رمز\s*التحقق|الرقم\s*السري))?(?:\s*مع\s*(?:احد|اي\s*شخص))?",
]


@dataclass(frozen=True)
class Rule:
    category: str
    weight: int
    why: str
    patterns: dict  # language -> list of regex strings


_BRANDS = (
    r"sbi|hdfc|icici|axis\s*bank|kotak|pnb|bank\s*of\s*baroda|paytm|phonepe|gpay|google\s*pay|"
    r"amazon|flipkart|income\s*tax|rbi|uidai|epfo|fedex|dhl|aramex|india\s*post|trai|cbi|customs|"
    r"emirates\s*nbd|enbd|adcb|mashreq|etisalat|dubai\s*police|salik|rta|absher|mohre|al\s*rajhi|stc|"
    r"emirates\s*id|dewa"
)

RULES = [
    Rule("urgency", 15, "Creates artificial time pressure", {
        "en": [
            r"\burgent(?:ly)?\b", r"\bimmediately\b", r"\bact\s+now\b", r"\blast\s+chance\b",
            r"\bwithin\s+\d+\s*(?:hours?|hrs?|mins?|minutes?)\b",
            r"\b(?:last|final)\s+(?:warning|notice|reminder)\b",
            r"\b(?:expires?|expiring)\s+(?:today|tonight|soon|in\s+\d+)",
        ],
        "hinglish": [
            r"\b(?:turant|turat|abhi|jaldi|aaj\s+hi|aaj\s+raat)\b",
            r"\b\d+\s*(?:ghante|ghanto|ghanton)\s*(?:me|mein)\b",
        ],
        "ar": [
            r"عاجل", r"فورا",
            r"خلال\s*\d+\s*(?:ساعة|ساعات|يوم|ايام)",
            r"اخر\s*(?:انذار|تحذير)",
        ],
    }),
    Rule("account_threat", 25, "Threatens to block or suspend your account", {
        "en": [
            r"\b(?:account|card|sim|wallet|upi|number)\b.{0,30}\b(?:blocked|suspended|deactivated|frozen|freeze|closed|expired|disconnected|restricted)\b",
            r"\b(?:blocked|suspended|deactivated)\b.{0,20}\b(?:account|card|sim)\b",
            r"\bkyc\b.{0,25}\b(?:expired|pending|update|updation|verify|verification|incomplete)\b",
            r"\b(?:update|verify|complete)\b.{0,15}\bkyc\b",
            r"\bpan\s*(?:card)?\b.{0,20}\b(?:update|verify|link|block|suspend)",
            r"\baadhaar?\b.{0,20}\b(?:update|verify|link|block|suspend)",
            r"\bwill\s+be\s+(?:blocked|suspended|deactivated|disconnected|closed|cancelled)\b",
        ],
        "hinglish": [
            r"\b(?:band|block|suspend)\s*ho\s*ja(?:y|i)?e?(?:ga|gi)\b",
            r"\b(?:account|khata|card|sim)\b.{0,25}\b(?:band|block)\s*(?:kar\s*diya|ho\s*gaya)\b",
        ],
        "ar": [
            r"تم\s*(?:تعليق|ايقاف|تجميد)\s*(?:حسابك|بطاقتك)",
            r"حسابك\s*(?:موقوف|معلق|مجمد)",
            r"سيتم\s*(?:ايقاف|تعليق|الغاء|تجميد)",
            r"تحديث\s*(?:بياناتك|معلوماتك)",
        ],
    }),
    Rule("credential_request", 40, "Asks for OTP, PIN, CVV or password", {
        "en": [
            r"\b(?:share|send|tell|give|provide|forward|read\s+out|reply\s+with|enter)\b.{0,25}\b(?:otp|cvv|cvc|atm\s*pin|upi\s*pin|mpin|password|card\s*number|expiry\s*date)\b",
        ],
        "hinglish": [
            r"\b(?:otp|cvv|pin|password)\s+(?:batao|bataiye|batayein|bhejo|bhej\s*do|share\s*karo|dijiye|do)\b",
            r"\b(?:batao|bataiye|bhejo|share\s*karo)\s+(?:apna\s+|apni\s+)?(?:otp|cvv|pin|password)\b",
        ],
        "ar": [
            r"(?:ارسل|شارك|اعطني|زودنا|اخبرني)\w*.{0,15}(?:رمز|الرمز|الرقم\s*السري|كلمة\s*المرور)",
        ],
    }),
    Rule("prize_lure", 25, "Promises a prize, lottery or reward", {
        "en": [
            r"\byou\s+(?:have\s+)?(?:won|been\s+selected)\b",
            r"\b(?:lottery|lucky\s*draw|jackpot)\b",
            r"\bcongratulations\b.{0,40}\b(?:won|win|prize|reward|gift|cash)\b",
            r"\bclaim\s+(?:your\s+)?(?:prize|reward|gift|cashback|refund)\b",
            r"\breward\s+points?\b.{0,30}\b(?:expire|redeem|claim)\b",
        ],
        "hinglish": [
            r"\b(?:inaam|inam)\b",
            r"\bjeet\s*(?:liya|gaye|gaya|gayi)\b",
            r"\bcashback\b.{0,25}\b(?:claim|milega|mila)\b",
        ],
        "ar": [
            r"(?:ربحت|فزت)",
            r"جائزة",
            r"مبروك.{0,40}(?:ربحت|فزت|جائزة|هدية|مكافاة)",
        ],
    }),
    Rule("payment_trick", 30, "Tricks you into paying or approving a payment", {
        "en": [
            r"\bcollect\s+request\b",
            r"\b(?:approve|accept)\b.{0,25}\b(?:request|collect|payment)\b",
            r"\b(?:registration|processing|advance|clearance|customs|release)\s+fee\b",
            r"\bpay\s*(?:rs\.?|₹|inr|aed|sar)?\s*\d+\b.{0,30}\b(?:verify|activate|unlock|release|claim|registration|processing)\b",
            r"\bscan\b.{0,20}\bqr\b.{0,30}\b(?:receive|refund|get\s+money)\b",
            r"\brefund\b.{0,40}\b(?:click|link|upi|pin|approve|process)\b",
        ],
        "hinglish": [
            r"\b(?:paise|paisa|refund)\b.{0,25}\b(?:wapas|milega|bhejo|bhej\s*do)\b",
        ],
        "ar": [
            r"(?:رسوم|رسم)\s*(?:التسجيل|التخليص|الشحن|الجمارك|التوصيل)",
            r"استرداد\s*(?:المبلغ|الاموال)",
        ],
    }),
    Rule("scam_theme", 25, "Matches a known India/Gulf scam theme", {
        "en": [
            r"\b(?:traffic|parking)\s+(?:fine|violation|ticket)\b",
            r"\bsalik\b.{0,30}\b(?:balance|recharge|fine|pay|blocked)\b",
            r"\bunpaid\s+(?:fine|toll|violation)s?\b",
            r"\b(?:parcel|package|shipment|courier)\b.{0,40}\b(?:held|hold|seized|customs|undelivered|delivery\s+fail|address\s+(?:incomplete|invalid))",
            r"\bdigital\s+arrest\b",
            r"\b(?:cbi|ncb|narcotics|enforcement\s+directorate|police|customs)\b.{0,50}\b(?:arrest|case|warrant|illegal|drugs|money\s+laundering)\b",
            r"\b(?:emirates\s*id|visa|residency|iqama)\b.{0,30}\b(?:expired|expire|cancelled|canceled|suspended|renew|update)\b",
            r"\b(?:part[\s-]?time|work\s+from\s+home|online\s+job)\b.{0,60}\b(?:earn|income|salary|daily|per\s+day|per\s+hour)\b",
            r"\bearn\s+(?:rs\.?|₹|inr|aed|sar)?\s*\d[\d,]*\s*(?:per|a|/)\s*day\b",
            r"\b(?:telegram|whatsapp)\b.{0,40}\b(?:task|job|earn|income)\b",
            r"\b(?:electricity|power|bijli)\b.{0,40}\b(?:disconnect|cut|band|bill\s+(?:pending|unpaid|overdue))",
        ],
        "hinglish": [
            r"\b(?:ghar\s+baithe)\s+(?:kamao|paise)\b",
            r"\b(?:giraftar|giraftari)\b",
        ],
        "ar": [
            r"مخالفة\s*(?:مرورية|مرور)",
            r"(?:شحنة|طرد).{0,30}(?:معلق|محتجز|جمرك|الجمارك|رسوم)",
            r"(?:الهوية|الهويه|الاقامة|الاقامه|التاشيرة).{0,30}(?:منتهي|ملغ|الغاء|تجديد|تحديث)",
        ],
    }),
    Rule("link_pressure", 10, "Pushes you to click a link", {
        "en": [
            r"\bclick\s+(?:here|the\s+link|below|on\s+the\s+link)\b",
            r"\b(?:tap|open|visit)\b.{0,25}\b(?:link|url)\b",
        ],
        "hinglish": [
            r"\blink\s*(?:par|pe|per)\s*click\b",
            r"\bclick\s+karo\b",
        ],
        "ar": [
            r"اضغط\s*(?:هنا|على\s*الرابط|الرابط)",
            r"(?:عبر|من\s*خلال)\s*الرابط",
        ],
    }),
    Rule("impersonation", 5, "Mentions a bank, government or courier brand", {
        "en": [r"\b(?:" + _BRANDS + r")\b"],
        "ar": [r"(?:بنك|الراجحي|ابشر|سالك|اتصالات|شرطة\s*دبي|وزارة\s*الداخلية)"],
    }),
]

_SAFE = [re.compile(p) for p in SAFE_PHRASES]
_COMPILED = [
    (rule, [(lang, re.compile(p)) for lang, plist in rule.patterns.items() for p in plist])
    for rule in RULES
]


def risk_level(score: int) -> str:
    if score >= 45:
        return "high"
    if score >= 20:
        return "medium"
    return "low"


def analyze_text(message: str) -> dict:
    text = normalize(message)
    for pattern in _SAFE:
        text = pattern.sub(" ", text)

    matches = []
    for rule, compiled in _COMPILED:
        for lang, rx in compiled:
            found = rx.search(text)
            if found:
                matches.append({
                    "category": rule.category,
                    "weight": rule.weight,
                    "why": rule.why,
                    "language": lang,
                    "matched": found.group(0)[:60],
                })
                break

    score = sum(m["weight"] for m in matches)
    combo = len(matches) >= 3
    if combo:
        score += 10
    score = min(score, 100)

    return {
        "score": score,
        "level": risk_level(score),
        "combo_bonus": combo,
        "matches": matches,
    }