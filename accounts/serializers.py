from rest_framework import serializers
from .models import User, Plan


class UserCreateSerializer(serializers.ModelSerializer):
    """
    Used when Admin creates a new Case Worker / Admin account.
    Accepts a plain-text password and hashes it before saving. 
    """

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            "user_id",
            "full_name",
            "user_email",
            "password",
            "user_phno",
            "user_gender",
            "user_dob",
            "user_ssn",
            "role_id",
        ]
        read_only_fields = ["user_id"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)  # hashes the password, never store plain text
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    """
    Used for listing/retrieving/updating users.
    Never exposes the password field.
    """

    role_display = serializers.CharField(source="get_role_id_display", read_only=True)

    class Meta:
        model = User
        fields = [
            "user_id",
            "full_name",
            "user_email",
            "user_phno",
            "user_gender",
            "user_dob",
            "user_ssn",
            "active_sw",
            "acc_status",
            "role_id",
            "role_display",
            "create_date",
            "update_date",
        ]
        read_only_fields = ["user_id", "create_date", "update_date"]


class LoginSerializer(serializers.Serializer):
    """
    Plain (non-model) serializer — login isn't a DB create/update,
    it's just validating that email + password fields were sent.
    """

    user_email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = [
            "plan_id",
            "plan_name",
            "plan_start_date",
            "plan_end_date",
            "plan_category",
            "active_sw",
            "created_by",
            "updated_by",
            "created_date",
            "updated_date",
        ]
        read_only_fields = ["plan_id", "created_by", "updated_by", "created_date", "updated_date"]

    def validate(self, data):
        """
        Object-level validation: runs after individual field validation.
        Ensures start date is before end date.
        """
        start = data.get("plan_start_date")
        end = data.get("plan_end_date")
        if start and end and start >= end:
            raise serializers.ValidationError("plan_start_date must be before plan_end_date")
        return data