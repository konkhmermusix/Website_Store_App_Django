from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Group
from .models import *
from ckeditor.widgets import CKEditorWidget
from django.contrib.auth.password_validation import validate_password

# class RegisterForm(UserCreationForm):
#     group = forms.ModelChoiceField(queryset=Group.objects.all(), required=True)
    
#     class Meta:
#         model = User
#         fields = ['username', 'password1', 'password2', 'group']
        
class RegisterForm(UserCreationForm):
    group = forms.ModelChoiceField(queryset=Group.objects.filter(name="Admin"), required=True)

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2', 'group']


class CustomerRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class UserRegisterForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Password'
        })
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Confirm Password'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Username'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Email'
            }),
        }

    def clean_password2(self):
        cd = self.cleaned_data
        if cd.get('password1') != cd.get('password2'):
            raise forms.ValidationError("Passwords do not match.")
        return cd.get('password2')


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['image', 'sex', 'dob', 'bio']
        widgets = {
            'sex': forms.Select(attrs={
                'class': 'form-control form-control-lg'
            }),
            'dob': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control form-control-lg'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Your biography'
            }),
        }
        
class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['sex', 'dob', 'image', 'bio', 'status']
        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date'}),
        }

            
class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email']

        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['image', 'sex', 'dob', 'bio']

        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bio': forms.TextInput(attrs={'class': 'form-control'}),
            'sex': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(ProfileForm, self).__init__(*args, **kwargs)
        self.fields['image'].widget.attrs.update({'class': 'form-control'})

class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your first name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your last name'
            }),
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose a username'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email address'
            }),
        }

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['image', 'sex', 'dob', 'bio']
        widgets = {
            'sex': forms.Select(attrs={
                'class': 'form-control',
                'placeholder': 'Select gender'
            }),
            'dob': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'placeholder': 'Date of birth'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Tell us something about yourself',
                'rows': 4
            }),
        }

    def __init__(self, *args, **kwargs):
        super(UserProfileForm, self).__init__(*args, **kwargs)
        self.fields['image'].widget.attrs.update({
            'class': 'form-control-file'
        })

class ProductForm(forms.ModelForm):
    description = forms.CharField(widget=CKEditorWidget())
    detail = forms.CharField(widget=CKEditorWidget())
    
    class Meta:
        model = Product
        fields = '__all__'       
        
    def __init__(self, *args, **kwargs):
        super(ProductForm, self).__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(status=True)
        for field in self.fields:
            if field not in ['description', 'detail']:
                self.fields[field].widget.attrs.update({'class': 'form-control'})
        
                
class CategoryForm(forms.ModelForm):
    description = forms.CharField(widget=CKEditorWidget())

    class Meta:
        model = Category
        fields = '__all__'
    def __init__(self, *args, **kwargs):
        super(CategoryForm, self).__init__(*args, **kwargs)
        for field in self.fields:
            if field not in ['description']:
                self.fields[field].widget.attrs.update({'class': 'form-control'})
                
class SubscribeForm(forms.ModelForm):
    class Meta:
        model = Subscriber
        fields = ['email']
        
class FeatureForm(forms.ModelForm):
    class Meta:
        model = Feature
        fields = '__all__'
        
class HistoryForm(forms.ModelForm):
    class Meta:
        model = History
        fields = '__all__'
        
class TeamMemberForm(forms.ModelForm):
    class Meta:
        model = TeamMember
        fields = '__all__'
    def __init__(self, *args, **kwargs):
        super(TeamMemberForm, self).__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})
        