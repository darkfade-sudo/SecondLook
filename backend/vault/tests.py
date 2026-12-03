from django.contrib.auth.models import User
from django.test import TestCase
from decimal import Decimal
from .engine import levenshtein, fingerprint, analyze
from .models import Payee, PaymentCheck, Profile

class EngineTests(TestCase):
    def test_levenshtein(self):
        self.assertEqual(levenshtein("abc", "abc"), 0)
        self.assertEqual(levenshtein("abc", "ab"), 1)

    def test_clean_request(self):
        h, last4 = fingerprint("1234567890")
        payee = Payee.objects.create(
            business_name="TestCo", name="Supplier A", known_domain="supplier.com",
            verified_phone="555-0100", account_hash=h, account_last4=last4, typical_amount=1000
        )
        res = analyze(payee, "Supplier A", 500, h, "contact@supplier.com", "Here is your invoice.")
        self.assertEqual(res['verdict'], "APPROVE")

    def test_changed_account_plus_text(self):
        h1, l1 = fingerprint("1111111111")
        h2, l2 = fingerprint("2222222222")
        payee = Payee.objects.create(
            business_name="TestCo", name="Supplier B", known_domain="supplierb.com",
            verified_phone="555-0200", account_hash=h1, account_last4=l1, typical_amount=1000
        )
        res = analyze(payee, "Supplier B", 500, h2, "billing@supplierb.com", "We have changed our bank details today.")
        self.assertEqual(res['verdict'], "HOLD")

    def test_lookalike_domain(self):
        h, l = fingerprint("12345")
        payee = Payee.objects.create(
            business_name="TestCo", name="Supplier C", known_domain="supplier.com",
            verified_phone="555-0300", account_hash=h, account_last4=l, typical_amount=1000
        )
        res = analyze(payee, "Supplier C", 500, h, "billing@suplier.com", "Pay ASAP")
        self.assertTrue(any(r['code'] == 'LOOKALIKE_DOMAIN' for r in res['reasons']))

class WorkflowTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="password")
        Profile.objects.create(user=self.owner, business_name="Biz", role="Owner")
        self.clerk = User.objects.create_user(username="clerk", password="password")
        Profile.objects.create(user=self.clerk, business_name="Biz", role="Clerk")

    def test_callback_required_and_second_person(self):
        h, l = fingerprint("12345")
        payee = Payee.objects.create(
            business_name="Biz", name="Supplier D", known_domain="d.com",
            verified_phone="555-0400", account_hash=h, account_last4=l, typical_amount=500
        )
        h2, l2 = fingerprint("99999")
        check = PaymentCheck.objects.create(
            business_name="Biz", created_by=self.clerk, payee=payee,
            payee_name="Supplier D", amount=5000, account_hash=h2, account_last4=l2,
            requester_email="billing@d.com", message="urgent new bank", risk_score=80, verdict="HOLD", status="pending"
        )
        
        from rest_framework.test import APIClient
        client = APIClient()
        
        # Try deciding as clerk (creator) without callback
        client.force_authenticate(user=self.clerk)
        resp = client.post(f'/api/checks/{check.id}/decide/', {'decision': 'approved', 'outcome_note': 'ok'})
        self.assertEqual(resp.status_code, 400)
        
        # Do callback
        client.post(f'/api/checks/{check.id}/verify-call/', {'spoke_to': 'Bob', 'note': 'Verified'})
        
        # Try deciding as clerk (creator) with callback - should fail due to second person rule
        resp = client.post(f'/api/checks/{check.id}/decide/', {'decision': 'approved', 'outcome_note': 'ok'})
        self.assertEqual(resp.status_code, 400)
        
        # Decide as owner (second person)
        client.force_authenticate(user=self.owner)
        resp = client.post(f'/api/checks/{check.id}/decide/', {'decision': 'approved', 'outcome_note': 'Looks good'})
        self.assertEqual(resp.status_code, 200)
        check.refresh_from_db()
        self.assertEqual(check.status, 'approved')

    def test_stats_count(self):
        PaymentCheck.objects.create(
            business_name="Biz", created_by=self.owner, payee_name="X", amount=100,
            account_hash="a", account_last4="1234", requester_email="x@x.com",
            status="rejected", confirmed_fraud=True
        )
        from rest_framework.test import APIClient
        client = APIClient()
        client.force_authenticate(user=self.owner)
        resp = client.get('/api/stats/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data['confirmed_fraud'], 1)
        self.assertEqual(resp.data['amount_saved'], 100.0)
