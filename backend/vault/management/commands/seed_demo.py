from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from vault.models import Profile, Payee, PaymentCheck
from vault.engine import fingerprint, analyze

class Command(BaseCommand):
    help = 'Seeds demo data for SecondLook'

    def handle(self, *args, **options):
        if User.objects.exists():
            self.stdout.write(self.style.WARNING('Users already exist, skipping seed.'))
            return

        owner = User.objects.create_user(username='owner', password='demo12345')
        Profile.objects.create(user=owner, business_name='Acme Supplies', role='Owner')

        clerk = User.objects.create_user(username='clerk', password='demo12345')
        Profile.objects.create(user=clerk, business_name='Acme Supplies', role='Clerk')

        payee_data = [
            ("BrightPaper Supplies", "brightpaper.example", "555-010-1111", "1111222233334444", 1500, False),
            ("Northwind Freight", "northwind.example", "555-010-2222", "2222333344445555", 3000, True),
            ("GreenLeaf Cleaning", "greenleaf.example", "555-010-3333", "33334444555b6666", 800, False),
            ("Apex Printing", "apexprinting.example", "555-010-4444", "4444555566667777", 1200, False),
            ("SwiftCourier", "swiftcourier.example", "555-010-5555", "5555666677778888", 450, False),
            ("Harbor IT Services", "harborit.example", "555-010-6666", "6666777788889999", 5000, False),
        ]

        payees = []
        for name, domain, phone, acc, typical, stale in payee_data:
            h, last4 = fingerprint(acc)
            last_ver = timezone.now() - timedelta(days=200) if stale else timezone.now() - timedelta(days=30)
            p = Payee.objects.create(
                business_name='Acme Supplies',
                name=name,
                known_domain=domain,
                verified_phone=phone,
                account_hash=h,
                account_last4=last4,
                typical_amount=typical,
                last_verified_at=last_ver
            )
            payees.append(p)

        for i in range(15):
            p = payees[i % len(payees)]
            amt = float(p.typical_amount)
            PaymentCheck.objects.create(
                business_name='Acme Supplies',
                created_by=clerk,
                payee=p,
                payee_name=p.name,
                amount=amt,
                account_hash=p.account_hash,
                account_last4=p.account_last4,
                requester_email=f"billing@{p.known_domain}",
                message="Monthly services invoice",
                risk_score=5,
                verdict="APPROVE",
                reasons=[],
                status="approved",
                created_at=timezone.now() - timedelta(days=i*3)
            )

        # 2 old rejected confirmed-fraud ones decided by owner
        p = payees[0]
        h_bad, l_bad = fingerprint("9999888877776666")
        PaymentCheck.objects.create(
            business_name='Acme Supplies',
            created_by=clerk,
            payee=p,
            payee_name=p.name,
            amount=4500,
            account_hash=h_bad,
            account_last4=l_bad,
            requester_email="invoice@brightpaper-billing.example",
            message="urgent wire transfer needed today only",
            risk_score=95,
            verdict="HOLD",
            reasons=[{"code": "LOOKALIKE_DOMAIN", "text": "Lookalike domain", "points": 30}],
            status="rejected",
            callback_done=True,
            callback_by=owner,
            callback_spoke_to="Fake contact",
            callback_note="Imposter confirmed",
            callback_at=timezone.now() - timedelta(days=40),
            decided_by=owner,
            decided_at=timezone.now() - timedelta(days=40),
            decision_note="Confirmed fraud attempt",
            confirmed_fraud=True,
            created_at=timezone.now() - timedelta(days=41)
        )

        # 3 pending risky checks
        # (a) known supplier with different account & bank change text
        p_a = payees[1]
        h_diff, l_diff = fingerprint("9876543210987654")
        analysis_a = analyze(p_a, p_a.name, 1200, h_diff, f"billing@{p_a.known_domain}", "We have changed our bank details, please pay the new account today.")
        PaymentCheck.objects.create(
            business_name='Acme Supplies',
            created_by=clerk,
            payee=p_a,
            payee_name=p_a.name,
            amount=1200,
            account_hash=h_diff,
            account_last4=l_diff,
            requester_email=f"billing@{p_a.known_domain}",
            message="We have changed our bank details, please pay the new account today.",
            risk_score=analysis_a['risk_score'],
            verdict=analysis_a['verdict'],
            reasons=analysis_a['reasons'],
            status="pending"
        )

        # (b) lookalike domain + urgent message
        p_b = payees[2]
        analysis_b = analyze(p_b, p_b.name, 900, p_b.account_hash, "billing@greenleaf-billing.example", "Urgent payment needed immediately asap")
        PaymentCheck.objects.create(
            business_name='Acme Supplies',
            created_by=clerk,
            payee=p_b,
            payee_name=p_b.name,
            amount=900,
            account_hash=p_b.account_hash,
            account_last4=p_b.account_last4,
            requester_email="billing@greenleaf-billing.example",
            message="Urgent payment needed immediately asap",
            risk_score=analysis_b['risk_score'],
            verdict=analysis_b['verdict'],
            reasons=analysis_b['reasons'],
            status="pending"
        )

        # (c) unknown payee with large amount
        analysis_c = analyze(None, "Shady Enterprises", 25000, h_diff, "ceo@shady-ent.example", "Confidential wire transfer")
        PaymentCheck.objects.create(
            business_name='Acme Supplies',
            created_by=clerk,
            payee=None,
            payee_name="Shady Enterprises",
            amount=25000,
            account_hash=h_diff,
            account_last4=l_diff,
            requester_email="ceo@shady-ent.example",
            message="Confidential wire transfer",
            risk_score=analysis_c['risk_score'],
            verdict=analysis_c['verdict'],
            reasons=analysis_c['reasons'],
            status="pending"
        )

        self.stdout.write(self.style.SUCCESS('Successfully seeded demo data.'))
