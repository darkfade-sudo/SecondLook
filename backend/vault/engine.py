import hashlib
import re
from datetime import timezone, datetime

def levenshtein(a, b):
    a, b = a or '', b or ''
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def fingerprint(account_number):
    digits = re.sub(r'\D', '', account_number)
    h = hashlib.sha256(digits.encode('utf-8')).hexdigest()
    last4 = digits[-4:] if len(digits) >= 4 else digits.zfill(4)
    return h, last4

def analyze(payee, payee_name, amount, account_hash, requester_email, message):
    reasons = []
    score = 0
    
    if not payee:
        score += 25
        reasons.append({"code": "UNKNOWN_PAYEE", "text": f"Payee '{payee_name}' is not in the vault.", "points": 25})
    else:
        if payee.account_hash != account_hash:
            score += 45
            reasons.append({"code": "ACCOUNT_CHANGED", "text": "Bank account number differs from the verified vault record.", "points": 45})
        
        if payee.typical_amount and payee.typical_amount > 0:
            if amount > (payee.typical_amount * 3):
                score += 20
                reasons.append({"code": "AMOUNT_SPIKE", "text": f"Amount is significantly higher than typical ({payee.typical_amount}).", "points": 20})
            elif amount > (payee.typical_amount * Decimal('1.5') if 'Decimal' in globals() else float(payee.typical_amount) * 1.5):
                score += 10
                reasons.append({"code": "AMOUNT_HIGH", "text": "Amount is moderately higher than typical.", "points": 10})
        
        if payee.last_verified_at:
            delta = datetime.now(timezone.utc) - payee.last_verified_at
            if delta.days > 180:
                score += 10
                reasons.append({"code": "STALE_VERIFICATION", "text": "Payee vault record has not been verified in over 180 days.", "points": 10})
        else:
            score += 10
            reasons.append({"code": "STALE_VERIFICATION", "text": "Payee has never been verified.", "points": 10})

    msg_lower = message.lower()
    pressure_terms = ['urgent', 'immediately', 'today only', 'asap', 'confidential', "don't tell", 'do not call', 'gift card']
    if any(term in msg_lower for term in pressure_terms):
        score += 15
        reasons.append({"code": "PRESSURE", "text": "Message contains high-pressure or secretive language.", "points": 15})

    bank_change_terms = ['new bank', 'updated account', 'changed our bank', 'new account details']
    if any(term in msg_lower for term in bank_change_terms):
        score += 20
        reasons.append({"code": "BANK_CHANGE_TEXT", "text": "Message mentions bank or account details changes.", "points": 20})

    if '@' in requester_email:
        domain = requester_email.split('@')[1].lower()
        if payee and payee.known_domain:
            kd = payee.known_domain.lower()
            if domain != kd:
                dist = levenshtein(domain, kd)
                if dist <= 3:
                    score += 30
                    reasons.append({"code": "LOOKALIKE_DOMAIN", "text": f"Requester domain '{domain}' closely resembles known domain '{kd}'.", "points": 30})
                else:
                    score += 15
                    reasons.append({"code": "DOMAIN_MISMATCH", "text": f"Requester domain '{domain}' does not match known domain '{kd}'.", "points": 15})

    if score > 100:
        score = 100

    if score < 25:
        verdict = "APPROVE"
    elif score < 60:
        verdict = "VERIFY"
    else:
        verdict = "HOLD"

    return {"risk_score": score, "verdict": verdict, "reasons": reasons}

from decimal import Decimal
