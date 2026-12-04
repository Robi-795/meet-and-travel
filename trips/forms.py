from django import forms

from .models import TRIP_TYPE_CHOICES, TravelPlan


class TravelPlanForm(forms.ModelForm):
    class Meta:
        model = TravelPlan
        fields = (
            "destination",
            "budget",
            "start_date",
            "end_date",
            "trip_type",
            "description",
        )
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "trip_type": forms.Select(choices=TRIP_TYPE_CHOICES),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        for name in ("destination", "budget", "start_date", "end_date", "trip_type"):
            self.fields[name].widget.attrs["required"] = "required"
        self.fields["budget"].widget.attrs.update({"min": "0", "step": "0.01"})
