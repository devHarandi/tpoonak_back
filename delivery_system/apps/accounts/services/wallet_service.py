import logging
from apps.accounts.models import VerificationCode, CustomUser, Profile, WalletBalance, Transaction, Role
from rest_framework.exceptions import ValidationError
from django.db import transaction
from decimal import Decimal

from apps.orders.models import Order

logger = logging.getLogger(__name__)

class WalletService:
    """Service for managing wallet balances and transactions."""

    @transaction.atomic
    def process_order_payment(self, order, user):
        """Process payment for an order using the user's Customer wallet."""
        try:
            customer_role = Role.objects.get(name='Customer')
            wallet = WalletBalance.objects.get(user=user, role=customer_role)
        except Role.DoesNotExist:
            raise ValidationError("نقش Customer تعریف نشده است.")
        except WalletBalance.DoesNotExist:
            wallet = WalletBalance.objects.create(user=user, role=customer_role, balance=0)

        print(f"Processing payment for order {order.id}, amount: {order.total_amount}, user: {user.mobile}")  # دیباگ
        wallet.balance -= Decimal(str(order.total_amount))
        wallet.save()

        Transaction.objects.create(
            wallet_balance=wallet,
            amount=-Decimal(str(order.total_amount)),
            transaction_type='payment',
            description=f"پرداخت سفارش {order.id}"
        )

        order.payment_status = 'paid' if wallet.balance >= 0 else 'unpaid'
        order.save()

        print(f"Wallet balance after payment: {wallet.balance}")  # دیباگ
        return wallet

    @transaction.atomic
    def update_order_payment(self, order: Order, user: CustomUser, old_total_amount: Decimal):
        """Update payment for an edited order, reversing old payment and applying new one."""
        try:
            customer_role = Role.objects.get(name='Customer')
            wallet = WalletBalance.objects.get(user=user, role=customer_role)
        except Role.DoesNotExist:
            logger.error(f"Role 'Customer' not found for user {user.mobile}")
            raise ValidationError("نقش Customer تعریف نشده است.")
        except WalletBalance.DoesNotExist:
            wallet = WalletBalance.objects.create(user=user, role=customer_role, balance=0)

        new_total_amount = Decimal(str(order.total_amount))
        logger.info(
            f"Updating payment for order {order.id}, old_amount: {old_total_amount}, new_amount: {new_total_amount}, user: {user.mobile}")

        # معکوس کردن تراکنش قبلی (بازگشت مبلغ قدیمی به کیف پول)
        if old_total_amount != 0:
            wallet.balance += Decimal(str(old_total_amount))
            wallet.save()
            Transaction.objects.create(
                wallet_balance=wallet,
                amount=Decimal(str(old_total_amount)),
                transaction_type='deposit',
                description=f"بازگشت پرداخت سفارش {order.id} (قبل از ویرایش)"
            )

        # کسر مبلغ جدید
        wallet.balance -= new_total_amount
        wallet.save()
        Transaction.objects.create(
            wallet_balance=wallet,
            amount=-new_total_amount,
            transaction_type='payment',
            description=f"پرداخت سفارش {order.id} (بعد از ویرایش)"
        )

        order.payment_status = 'paid' if wallet.balance >= 0 else 'unpaid'
        order.save()

        logger.info(f"Wallet balance after payment update: {wallet.balance}")
        return wallet


    @transaction.atomic
    def settle_balance(self, user, role, amount, description=None):
        """Settle a user's wallet balance for a specific role."""
        try:
            wallet = WalletBalance.objects.get(user=user, role=role)
        except WalletBalance.DoesNotExist:
            wallet = WalletBalance.objects.create(user=user, role=role, balance=0)

        print(f"Settling balance for user {user.mobile}, role {role.name}, amount: {amount}")  # دیباگ
        wallet.balance += Decimal(str(amount))
        wallet.save()

        transaction_type = 'deposit' if amount >= 0 else 'withdraw'
        Transaction.objects.create(
            wallet_balance=wallet,
            amount=Decimal(str(amount)),
            transaction_type=transaction_type,
            description=description or f"تسویه حساب برای نقش {role.name}"
        )

        print(f"Wallet balance after settlement: {wallet.balance}")  # دیباگ
        return wallet

    def get_user_balances(self, user, role_id=None):
        balances = WalletBalance.objects.filter(user=user).select_related('role')

        # ایجاد کیف پول پیش‌فرض برای Customer و Collector اگر وجود نداشته باشند
        for role_name in ['Customer', 'Collector']:
            role = Role.objects.filter(name=role_name).first()
            if role and not balances.filter(role=role).exists():
                WalletBalance.objects.create(user=user, role=role, balance=0)

        # به‌روزرسانی balances بعد از ایجاد کیف پول‌های جدید
        balances = WalletBalance.objects.filter(user=user).select_related('role')
        if role_id:
            balances = balances.filter(role_id=role_id)
        print(f"Retrieved balances for user {user.mobile}: {[(b.role.name, b.balance) for b in balances]}")
        return balances

    def get_user_transactions(self, user, role=None):
        """Retrieve all transactions for a user, optionally filtered by role."""
        queryset = Transaction.objects.filter(wallet_balance__user=user).select_related('wallet_balance__role')
        if role:
            queryset = queryset.filter(wallet_balance__role=role)
        transactions = queryset.order_by('-created_at')
        return transactions

    def get_total_debt_by_user(self, user, role=None):
        """Calculate the total debt (sum of all transactions) for a specific user, optionally filtered by role."""
        try:
            queryset = Transaction.objects.filter(wallet_balance__user=user)
            if role:
                queryset = queryset.filter(wallet_balance__role=role)
            total_debt = sum(t.amount for t in queryset) or Decimal('0.00')
            logger.info(f"Total debt for user {user.id}: {total_debt}")
            return total_debt
        except Exception as e:
            logger.error(f"Error in get_total_debt for user {user.id}: {str(e)}")
            return Decimal('0.00')

    def get_all_transactions(self):
        """Retrieve all transactions for all users."""
        try:
            transactions = Transaction.objects.all().select_related('wallet_balance__user',
                                                                    'wallet_balance__role').order_by('-created_at')
            logger.info(f"Retrieved {transactions.count()} transactions for all users")
            return transactions
        except Exception as e:
            logger.error(f"Error in get_all_transactions: {str(e)}")
            return []

    def get_total_debt(self):
        """Calculate the total debt (sum of all transactions) for all users."""
        try:
            transactions = Transaction.objects.all()  # Include all transactions
            total_debt = sum(t.amount for t in transactions) or Decimal('0.00')
            logger.info(f"Total debt for all users: {total_debt}")
            return total_debt
        except Exception as e:
            logger.error(f"Error in get_total_debt: {str(e)}")
            return Decimal('0.00')



