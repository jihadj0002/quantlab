"""Dataset catalogue forms."""

from __future__ import annotations

from django import forms
from django.utils.text import slugify

from apps.datasets.models import Dataset, DatasetColumn


def _style(form: forms.BaseForm) -> forms.BaseForm:
    for field in form.fields.values():
        widget = field.widget
        css = widget.attrs.get("class", "")
        widget.attrs["class"] = f"{css} input".strip()
    return form


class DatasetForm(forms.ModelForm):
    class Meta:
        model = Dataset
        fields = ["name", "slug", "dataset_type", "status", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }
        help_texts = {
            "slug": "Optional. Generated from the name when left empty; unique per workspace.",
        }

    def __init__(self, *args, workspace=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.workspace = workspace or (self.instance.workspace if self.instance.pk else None)
        if self.instance.pk is None and self.workspace is not None:
            self.instance.workspace = self.workspace
        self.fields["slug"].required = False
        self.fields["name"].required = True
        _style(self)

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if len(name) < 2:
            raise forms.ValidationError("Dataset name must be at least 2 characters.")
        if len(name) > 200:
            raise forms.ValidationError("Dataset name must be at most 200 characters.")
        return name

    def clean_slug(self):
        slug = (self.cleaned_data.get("slug") or "").strip()
        if not slug:
            return ""
        cleaned = slugify(slug)
        if not cleaned:
            raise forms.ValidationError("Slug must contain letters or numbers.")
        queryset = Dataset.objects.filter(workspace=self.workspace, slug=cleaned)
        if self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise forms.ValidationError("A dataset with this slug already exists in the workspace.")
        return cleaned

    def clean_description(self):
        return (self.cleaned_data.get("description") or "").strip()


class DatasetImportForm(forms.Form):
    file = forms.FileField(
        widget=forms.ClearableFileInput(attrs={"class": "input", "accept": ".csv,.xlsx,.json"}),
        help_text="CSV, XLSX or JSON. CSV and JSON must be UTF-8 encoded.",
    )


class ColumnMetadataForm(forms.ModelForm):
    class Meta:
        model = DatasetColumn
        fields = ["unit", "timezone", "missing_policy", "nullable", "description"]
        widgets = {
            "unit": forms.TextInput(attrs={"class": "input", "maxlength": 50}),
            "timezone": forms.TextInput(attrs={"class": "input", "maxlength": 64}),
            "missing_policy": forms.Select(attrs={"class": "input"}),
            "description": forms.TextInput(attrs={"class": "input"}),
        }
