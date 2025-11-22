from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import User


class userRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    passwordConfirmation = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'passwordConfirmation')


    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        passwordConfirmation = cleaned_data.get('passwordConfirmation')

        if password != passwordConfirmation:
            raise forms.ValidationError('Your Password Does not same')



class searchParametersForm(forms.Form):
    keywords = forms.ChoiceField(choices=[
        ('US', 'United States'),
        ('IN', 'India'),
        ('PAK', 'Pakistan'),
    ])
    seller_type = forms.ChoiceField(choices=[
        ('top_rated_seller', 'Top Rated Seller'),
        ('level_two_seller', 'Level Two Seller'),
        ('new_seller', 'New Seller'),
                                             
                                             ])
    seller_country = forms.CharField(max_length=100)