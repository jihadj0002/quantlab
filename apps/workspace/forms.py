"""Workspace forms."""

from __future__ import annotations

from django import forms

from apps.workspace.models import Workspace


def _style(form: forms.BaseForm) -> forms.BaseForm:
    for field in form.fields.values():
        widget = field.widget
        css = widget.attrs.get("class", "")
        widget.attrs["class"] = f"{css} input".strip()
    return form


class WorkspaceForm(forms.ModelForm):
    class Meta:
        model = Workspace
        fields = ["name", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["name"].required = True
        _style(self)

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if len(name) < 2:
            raise forms.ValidationError("Workspace name must be at least 2 characters.")
        if len(name) > 200:
            raise forms.ValidationError("Workspace name must be at most 200 characters.")
        return name

    def clean_description(self):
        return (self.cleaned_data.get("description") or "").strip()
