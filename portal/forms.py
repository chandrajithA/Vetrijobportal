# portal/forms.py
from django import forms
from .models import Application
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser

ALLOWED_EXTS = ('.pdf', '.doc', '.docx')
MAX_MB = 2



class CustomRegisterForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=CustomUser.ROLE_CHOICES,
        widget=forms.RadioSelect,
        required=True,
        label="Register as"
    )

    class Meta:
        model = CustomUser
        fields = ["first_name","last_name","username", "email", "password1", "password2", "role"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove password help texts
        self.fields["username"].help_text = None
        self.fields["password1"].help_text = None
        self.fields["password2"].help_text = None


class CustomLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))



class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['resume']

    def clean_resume(self):
        f = self.cleaned_data.get('resume')
        if not f:
            raise forms.ValidationError("Please upload your resume.")
        # type check
        name = f.name.lower()
        if not any(name.endswith(ext) for ext in ALLOWED_EXTS):
            raise forms.ValidationError("Allowed types: .pdf, .doc, .docx")
        # size check
        if f.size > MAX_MB * 1024 * 1024:
            raise forms.ValidationError("Max size is 2MB.")
        return f
