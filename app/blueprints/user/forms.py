from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, PasswordField
from wtforms.validators import Optional, Length, URL, Email, EqualTo

class ProfileForm(FlaskForm):
    bio = TextAreaField('Hakkımda', validators=[Optional(), Length(max=500)])
    website = StringField('Website', validators=[Optional(), Length(max=200)])
    location = StringField('Konum', validators=[Optional(), Length(max=100)])
    submit = SubmitField('Güncelle')

class PasswordChangeForm(FlaskForm):
    current_password = PasswordField('Mevcut Şifre', validators=[Length(min=1)])
    new_password = PasswordField('Yeni Şifre', validators=[Length(min=6)])
    confirm_password = PasswordField('Yeni Şifre Tekrar',
        validators=[EqualTo('new_password', message='Şifreler eşleşmiyor.')])
    submit = SubmitField('Şifreyi Değiştir')
