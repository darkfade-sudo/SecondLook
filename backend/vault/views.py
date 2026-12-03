from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status, views, permissions
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from .models import Payee, PaymentCheck, Profile
from .serializers import PayeeSerializer, CheckSerializer, user_data
from .engine import fingerprint, analyze

def get_business_name(user):
    profile, _ = Profile.objects.get_or_create(user=user, defaults={'business_name': 'Default Business', 'role': 'Owner'})
    return profile.business_name

class RegisterView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        business_name = request.data.get('business_name')
        if not username or not password or not business_name:
            return Response({"error": "All fields are required"}, status=400)
        if User.objects.filter(username=username).exists():
            return Response({"error": "Username already exists"}, status=400)
        
        user = User.objects.create_user(username=username, password=password)
        is_first = not Profile.objects.filter(business_name=business_name).exists()
        role = "Owner" if is_first else "Clerk"
        Profile.objects.create(user=user, business_name=business_name, role=role)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "user": user_data(user)}, status=201)

class LoginView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"error": "Invalid credentials"}, status=400)
        if not user.check_password(password):
            return Response({"error": "Invalid credentials"}, status=400)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "user": user_data(user)})

class MeView(views.APIView):
    def get(self, request):
        return Response(user_data(request.user))

class PayeeListView(views.APIView):
    def get(self, request):
        bname = get_business_name(request.user)
        payees = Payee.objects.filter(business_name=bname)
        return Response(PayeeSerializer(payees, many=True).data)

    def post(self, request):
        bname = get_business_name(request.user)
        acc_num = request.data.get('account_number', '')
        h, last4 = fingerprint(acc_num)
        serializer = PayeeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(
                business_name=bname,
                account_hash=h,
                account_last4=last4,
                last_verified_at=timezone.now()
            )
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class PayeeDetailView(views.APIView):
    def delete(self, request, pk):
        bname = get_business_name(request.user)
        try:
            payee = Payee.objects.get(pk=pk, business_name=bname)
            payee.delete()
            return Response({"success": True})
        except Payee.DoesNotExist:
            return Response({"error": "Payee not found"}, status=400)

class CheckListView(views.APIView):
    def get(self, request):
        bname = get_business_name(request.user)
        checks = PaymentCheck.objects.filter(business_name=bname).order_by('-created_at')
        return Response(CheckSerializer(checks, many=True).data)

    def post(self, request):
        bname = get_business_name(request.user)
        payee_name = request.data.get('payee_name', '')
        amount = request.data.get('amount', 0)
        account_number = request.data.get('account_number', '')
        requester_email = request.data.get('requester_email', '')
        message = request.data.get('message', '')

        if not payee_name or not amount or not account_number:
            return Response({"error": "Payee name, amount and account number are required"}, status=400)

        payee = Payee.objects.filter(business_name=bname, name__iexact=payee_name).first()
        h, last4 = fingerprint(account_number)

        analysis = analyze(payee, payee_name, amount, h, requester_email, message)
        verdict = analysis['verdict']
        status_val = 'approved' if verdict == 'APPROVE' else 'pending'

        check = PaymentCheck.objects.create(
            business_name=bname,
            created_by=request.user,
            payee=payee,
            payee_name=payee_name,
            amount=amount,
            account_hash=h,
            account_last4=last4,
            requester_email=requester_email,
            message=message,
            risk_score=analysis['risk_score'],
            verdict=verdict,
            reasons=analysis['reasons'],
            status=status_val
        )
        return Response(CheckSerializer(check).data, status=201)

class CheckDetailView(views.APIView):
    def get(self, request, pk):
        bname = get_business_name(request.user)
        try:
            check = PaymentCheck.objects.get(pk=pk, business_name=bname)
            return Response(CheckSerializer(check).data)
        except PaymentCheck.DoesNotExist:
            return Response({"error": "Check not found"}, status=400)

class VerifyCallView(views.APIView):
    def post(self, request, pk):
        bname = get_business_name(request.user)
        try:
            check = PaymentCheck.objects.get(pk=pk, business_name=bname)
        except PaymentCheck.DoesNotExist:
            return Response({"error": "Check not found"}, status=400)
        
        check.callback_done = True
        check.callback_by = request.user
        check.callback_spoke_to = request.data.get('spoke_to', '')
        check.callback_note = request.data.get('note', '')
        check.callback_at = timezone.now()
        check.save()
        return Response(CheckSerializer(check).data)

class DecideView(views.APIView):
    def post(self, request, pk):
        bname = get_business_name(request.user)
        try:
            check = PaymentCheck.objects.get(pk=pk, business_name=bname)
        except PaymentCheck.DoesNotExist:
            return Response({"error": "Check not found"}, status=400)

        if check.status != 'pending':
            return Response({"error": "Check is already decided"}, status=400)

        if check.verdict != 'APPROVE' and not check.callback_done:
            return Response({"error": "Call the payee on their verified number first"}, status=400)

        if check.created_by == request.user:
            return Response({"error": "A second person must approve this payment"}, status=400)

        decision = request.data.get('decision')
        if decision not in ['approved', 'rejected']:
            return Response({"error": "Invalid decision"}, status=400)

        check.status = decision
        check.decided_by = request.user
        check.decided_at = timezone.now()
        check.decision_note = request.data.get('outcome_note', '')
        if decision == 'rejected':
            check.confirmed_fraud = bool(request.data.get('confirmed_fraud', False))
        check.save()
        return Response(CheckSerializer(check).data)

class StatsView(views.APIView):
    def get(self, request):
        bname = get_business_name(request.user)
        checks = PaymentCheck.objects.filter(business_name=bname)
        checks_total = checks.count()
        held = checks.filter(status='pending').count()
        approved = checks.filter(status='approved').count()
        rejected = checks.filter(status='rejected').count()
        confirmed_fraud = checks.filter(status='rejected', confirmed_fraud=True).count()
        
        amount_saved = sum(c.amount for c in checks.filter(status='rejected', confirmed_fraud=True))
        
        return Response({
            "checks_total": checks_total,
            "held": held,
            "approved": approved,
            "rejected": rejected,
            "confirmed_fraud": confirmed_fraud,
            "amount_saved": float(amount_saved)
        })
