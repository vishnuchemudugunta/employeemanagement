from django import forms

class EmployeeForm(forms.Form):
    name=forms.CharField(max_length=100)
    city=forms.CharField(max_length=100)
    salary=forms.IntegerField()


class LoginForm(forms.Form):
    username=forms.CharField(
        widget=forms.TextInput(
            attrs={'placeholder':'enter username'}
        )
    )
    password=forms.CharField(
        widget=forms.PasswordInput(
            attrs={'placeholder':'enter password'}
        )

    )