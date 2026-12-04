from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import INTEREST_CHOICES, PREFERENCE_CHOICES, Profile


class SignupForm(UserCreationForm):
    name = forms.CharField(max_length=120)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ("username", "name", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        first_name, _, last_name = self.cleaned_data["name"].partition(" ")
        user.first_name = first_name
        user.last_name = last_name
        if commit:
            user.save()
            Profile.objects.update_or_create(
                user=user,
                defaults={"name": self.cleaned_data["name"]},
            )
        return user


class ProfileForm(forms.ModelForm):
    travel_preferences = forms.MultipleChoiceField(
        choices=PREFERENCE_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )
    interests = forms.MultipleChoiceField(
        choices=INTEREST_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = Profile
        fields = ("name", "profile_picture", "bio", "travel_preferences", "interests")
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name not in {"travel_preferences", "interests"}:
                field.widget.attrs["class"] = "form-control"
        self.fields["profile_picture"].widget.attrs.update(
            {
                "accept": "image/*",
                "data-image-input": "true",
            }
        )
        self.fields["travel_preferences"].widget.attrs["class"] = "choice-grid"
        self.fields["interests"].widget.attrs["class"] = "choice-grid"
