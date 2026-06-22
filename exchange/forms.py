from django import forms
from django.contrib.auth.models import User
from .models import Profile, ExchangeRequest, ChatMessage, Booking

class SignupForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField(required=False, label='Email')
    password1 = forms.CharField(widget=forms.PasswordInput, label='Password')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Re-enter password')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label_suffix = ''

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Passwords must match.')
        return cleaned_data

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username and User.objects.filter(username=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data.get('email', ''),
            password=self.cleaned_data['password1'],
        )
        Profile.objects.create(user=user)
        return user

class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'offered_skills', 'wanted_skills']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
            'offered_skills': forms.TextInput(attrs={'placeholder': 'comma separated skills'}),
            'wanted_skills': forms.TextInput(attrs={'placeholder': 'comma separated skills'}),
        }

class RequestForm(forms.ModelForm):
    class Meta:
        model = ExchangeRequest
        fields = ['message']
        widgets = {'message': forms.Textarea(attrs={'rows': 3})}

class ChatMessageForm(forms.ModelForm):
    class Meta:
        model = ChatMessage
        fields = ['text']
        widgets = {'text': forms.Textarea(attrs={'rows': 2})}

class BookingForm(forms.ModelForm):
    session_time = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))
    hours = forms.IntegerField(min_value=1, initial=1, label='Teaching hours')

    class Meta:
        model = Booking
        fields = ['session_time', 'hours']

class FeedbackForm(forms.ModelForm):
    rating = forms.IntegerField(min_value=1, max_value=5)
    feedback = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)

    class Meta:
        model = Booking
        fields = ['rating', 'feedback']
