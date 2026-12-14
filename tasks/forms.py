from django import forms

from .models import Todo


class TodoForm(forms.ModelForm):
    class Meta:
        model = Todo
        fields = ["title", "description", "completed"]  # created_at is excluded on purpose
        labels = {
            "title": "Title",
            "description": "Description (optional)",
            "completed": "Completed",
        }
        error_messages = {
            "title": {
                "required": "Title cannot be empty or only spaces.",
                "max_length": "Title must be 150 characters or fewer.",
            },
        }
        widgets = {
            "title": forms.TextInput(attrs={"maxlength": 150, "autofocus": True}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_title(self):
        # Django already strips whitespace and enforces max_length=150 on the
        # server; this makes the "not blank / not whitespace" rule explicit.
        title = (self.cleaned_data.get("title") or "").strip()
        if not title:
            raise forms.ValidationError("Title cannot be empty or only spaces.")
        if len(title) > 150:
            raise forms.ValidationError("Title must be 150 characters or fewer.")
        return title
