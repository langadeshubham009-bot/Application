from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from .models import User, Plan


class AccountService:
    """
    Handles Case Worker / Admin account CRUD business rules.
    Views should call this instead of touching User.objects directly,
    so the "how" of creating/locking/unlocking accounts lives in one place.
    """

    @staticmethod
    def create_account(validated_data, created_by_user):
        # New accounts always start LOCKED — CW can't log in until admin unlocks
        # (or a future "activate account" email flow sets the password + unlocks).
        user = User(**{k: v for k, v in validated_data.items() if k != "password"})
        user.set_password(validated_data["password"])
        user.acc_status = User.ACC_STATUS_LOCKED
        user.created_by = created_by_user
        user.save()
        return user

    @staticmethod
    def unlock_account(user_id, updated_by_user):
        user = User.objects.get(pk=user_id)
        user.acc_status = User.ACC_STATUS_UNLOCKED
        user.updated_by = updated_by_user
        user.save()
        return user

    @staticmethod
    def lock_account(user_id, updated_by_user):
        user = User.objects.get(pk=user_id)
        user.acc_status = User.ACC_STATUS_LOCKED
        user.updated_by = updated_by_user
        user.save()
        return user

    @staticmethod
    def deactivate_account(user_id, updated_by_user):
        # Soft delete: never hard-delete a user row (breaks FK history on
        # applications/plans they created). Flip active_sw instead.
        user = User.objects.get(pk=user_id)
        user.active_sw = "N"
        user.updated_by = updated_by_user
        user.save()
        return user


class PlanService:
    """
    Plan CRUD business rules.
    """

    @staticmethod
    def create_plan(validated_data, created_by_user):
        plan = Plan.objects.create(**validated_data, created_by=created_by_user)
        return plan

    @staticmethod
    def update_plan(plan_id, validated_data, updated_by_user):
        plan = Plan.objects.get(pk=plan_id)
        for field, value in validated_data.items():
            setattr(plan, field, value)
        plan.updated_by = updated_by_user
        plan.save()
        return plan

    @staticmethod
    def deactivate_plan(plan_id, updated_by_user):
        plan = Plan.objects.get(pk=plan_id)
        plan.active_sw = "N"
        plan.updated_by = updated_by_user
        plan.save()
        return plan


class UserAuthService:
    """
    Login / auth business rules.
    """

    @staticmethod
    def login(user_email, password):
        user = authenticate(username=user_email, password=password)
        if user is None:
            raise AuthenticationFailed("Invalid email or password")
        if user.acc_status != User.ACC_STATUS_UNLOCKED:
            raise PermissionDenied("Account is locked. Contact your administrator.")
        if user.active_sw != "Y":
            raise PermissionDenied("Account is inactive.")
        return user