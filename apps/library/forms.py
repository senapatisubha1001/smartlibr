from django import forms
from django.contrib.auth.forms import UserCreationForm
from typing import Any, Dict, List, Type

from .models import BookRequest, StudentUser


class StudentRegistrationForm(UserCreationForm):
    class Meta:
        model = StudentUser
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'roll_no',
            'phone_number',
            'university',
            'department',
            'password1',
            'password2',
        ]
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface placeholder:text-on-surface-variant/30 pl-10 transition-all font-body',
                'placeholder': 'Create a username'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface placeholder:text-on-surface-variant/30 pl-10 transition-all font-body',
                'placeholder': 'First name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface placeholder:text-on-surface-variant/30 pl-10 transition-all font-body',
                'placeholder': 'Last name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface placeholder:text-on-surface-variant/30 pl-10 transition-all font-body',
                'placeholder': 'you@example.com'
            }),
            'roll_no': forms.TextInput(attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface placeholder:text-on-surface-variant/30 pl-10 transition-all font-body',
                'placeholder': 'Enter your roll number'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface placeholder:text-on-surface-variant/30 pl-10 transition-all font-body',
                'placeholder': 'Enter your phone number'
            }),
            'university': forms.TextInput(attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface placeholder:text-on-surface-variant/30 pl-10 transition-all font-body',
                'placeholder': 'Enter your university name'
            }),
            'department': forms.Select(choices=[
                ('', 'Select Department'),
                ('computer_science', 'Computer Science'),
                ('information_technology', 'Information Technology'),
                ('electronics', 'Electronics & Communication'),
                ('mechanical', 'Mechanical Engineering'),
                ('civil', 'Civil Engineering'),
                ('electrical', 'Electrical Engineering'),
                ('other', 'Other'),
            ], attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface pl-10 transition-all font-body appearance-none pr-8',
            }),
            'password1': forms.PasswordInput(attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface placeholder:text-on-surface-variant/30 pl-10 transition-all font-body',
                'placeholder': 'Create a strong password'
            }),
            'password2': forms.PasswordInput(attrs={
                'class': 'w-full bg-surface-container-highest border-0 border-b border-outline-variant focus:border-primary focus:ring-0 text-on-surface placeholder:text-on-surface-variant/30 pl-10 transition-all font-body',
                'placeholder': 'Confirm your password'
            }),
        }

    def save(self, commit: bool = True) -> StudentUser:
        return super().save(commit=commit)


class BookRequestForm(forms.ModelForm):
    class Meta:
        model = BookRequest
        fields = []

    def save(self, commit: bool = True) -> BookRequest:
        return super().save(commit=commit)