from django.urls import path
from .views import (SendCodeView, VerifyCodeView, ProfileCompletionView,
                    ProfileUpdateView, AddressCreateView, AddressUpdateView,
                    AddressDeleteView, UserAddressesView, AllAddressesView, ResendCodeView,
                    SettleBalanceView, UserBalanceView, UserTransactionView,
                    UserListWithBalanceView, CreateUserView, RemoveRoleView,
                    AssignRoleView, GetUserView,RolesView,AllTransactionsView)

urlpatterns = [
    path('auth/send-code', SendCodeView.as_view(), name='send_code'),
    path('auth/verify-code', VerifyCodeView.as_view(), name='verify_code'),
    path('auth/resend-code', ResendCodeView.as_view(), name='resend_code'),
    path('profile/get', GetUserView.as_view(), name='get_user'),
    path('profile/completed', ProfileCompletionView.as_view(), name='profile_completion'),
    path('profile/update', ProfileUpdateView.as_view(), name='profile_save'),
    # address started
    path('address/create', AddressCreateView.as_view(), name='address_create'),
    path('address/<int:address_id>/update', AddressUpdateView.as_view(), name='address_update'),
    path('address/<int:address_id>/delete', AddressDeleteView.as_view(), name='address_delete'),
    path('addresses', UserAddressesView.as_view(), name='user-addresses'),
    path('admin/addresses', AllAddressesView.as_view(), name='all-addresses'),
    # end addresses
    path('settle-balance', SettleBalanceView.as_view(), name='settle-balance'),
    path('users/<int:user_id>/balances', UserBalanceView.as_view(), name='user-balances'),
    path('users/<int:user_id>/transactions', UserTransactionView.as_view(), name='user-transactions'),
    path('transactions', AllTransactionsView.as_view(), name='transactions'),
    #end wallet
    # manage users by admin
    path('users/list', UserListWithBalanceView.as_view(), name='user-list-with-balance'),
    path('users/create', CreateUserView.as_view(), name='create-user'),
    path('users/remove-role', RemoveRoleView.as_view(), name='remove-role'),
    path('users/assign-role', AssignRoleView.as_view(), name='remove-role'),
    # roles
    path('roles/list', RolesView.as_view(), name='roles-list'),
]