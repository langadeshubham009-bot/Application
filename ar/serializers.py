from rest_framework import serializers
from .models import Application


class ApplicationRegistrationSerializer(serializers.Serializer):
    """
    Plain (non-model) serializer for the AR registration request.
    Not a ModelSerializer because we don't save straight to the DB —
    we must call the SSA-WEB API first and only create the Application
    row if verification succeeds. That branching logic belongs in the
    service layer, not the serializer.
    """

    name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    phno = serializers.CharField(max_length=15)
    dob = serializers.DateField()
    ssn = serializers.CharField(max_length=11, min_length=9)
    state_name = serializers.CharField(max_length=50)
    city_name = serializers.CharField(max_length=100)
    house_num = serializers.CharField(max_length=50)

    def validate_ssn(self, value):
        # Basic format check before we even bother calling the external API —
        # fail fast, don't waste a network call on obviously-bad input.
        digits_only = value.replace("-", "")
        if not digits_only.isdigit() or len(digits_only) != 9:
            raise serializers.ValidationError("SSN must be 9 digits.")
        return value            

class ApplicationSerializer(serializers.ModelSerializer):
    """
    Used for reading back an Application (list/retrieve) after it's created.
    """

    class Meta:
        model = Application
        fields = [
            "case_num",
            "name",
            "email",
            "phno",
            "dob",
            "ssn",
            "state_name",
            "city_name",
            "house_num",
            "created_by",
            "created_date",
        ]
        read_only_fields = fields