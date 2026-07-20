from django import forms

from attendance.models import Attendance
from care_notes.models import TeacherNote, DailyActivity
from development.models import ChildDevelopment
from gallery.models import Photo, Video


WIDGET_CLASS = "form-control form-control-premium"


class TeacherNoteForm(forms.ModelForm):
    class Meta:
        model = TeacherNote
        fields = ["text", "date"]
        widgets = {
            "text": forms.Textarea(attrs={"class": WIDGET_CLASS, "rows": 3, "placeholder": "Masalan: Bugun yaxshi qatnashdi..."}),
            "date": forms.DateInput(attrs={"class": WIDGET_CLASS, "type": "date"}),
        }


class ChildDevelopmentForm(forms.ModelForm):
    class Meta:
        model = ChildDevelopment
        fields = ["speech", "logical_thinking", "physical_activity", "creativity", "communication", "note"]
        widgets = {
            "speech": forms.NumberInput(attrs={"class": WIDGET_CLASS, "min": 0, "max": 100}),
            "logical_thinking": forms.NumberInput(attrs={"class": WIDGET_CLASS, "min": 0, "max": 100}),
            "physical_activity": forms.NumberInput(attrs={"class": WIDGET_CLASS, "min": 0, "max": 100}),
            "creativity": forms.NumberInput(attrs={"class": WIDGET_CLASS, "min": 0, "max": 100}),
            "communication": forms.NumberInput(attrs={"class": WIDGET_CLASS, "min": 0, "max": 100}),
            "note": forms.Textarea(attrs={"class": WIDGET_CLASS, "rows": 2}),
        }


class DailyActivityForm(forms.ModelForm):
    class Meta:
        model = DailyActivity
        fields = ["title", "description", "date"]
        widgets = {
            "title": forms.TextInput(attrs={"class": WIDGET_CLASS, "placeholder": "Masalan: Rasm chizish darsi"}),
            "description": forms.Textarea(attrs={"class": WIDGET_CLASS, "rows": 3}),
            "date": forms.DateInput(attrs={"class": WIDGET_CLASS, "type": "date"}),
        }


class PhotoUploadForm(forms.ModelForm):
    class Meta:
        model = Photo
        fields = ["image", "caption"]
        widgets = {
            "image": forms.ClearableFileInput(attrs={"class": WIDGET_CLASS}),
            "caption": forms.TextInput(attrs={"class": WIDGET_CLASS, "placeholder": "Tavsif (ixtiyoriy)"}),
        }


class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ["video_file", "video_url", "caption"]
        widgets = {
            "video_file": forms.ClearableFileInput(attrs={"class": WIDGET_CLASS}),
            "video_url": forms.URLInput(attrs={"class": WIDGET_CLASS, "placeholder": "https://..."}),
            "caption": forms.TextInput(attrs={"class": WIDGET_CLASS, "placeholder": "Tavsif (ixtiyoriy)"}),
        }
