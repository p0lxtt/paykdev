from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length

class ThreadForm(FlaskForm):
    title = StringField('Başlık', validators=[
        DataRequired(), Length(min=5, max=200, message='Başlık 5-200 karakter olmalıdır.')
    ])
    content = TextAreaField('İçerik', validators=[
        DataRequired(), Length(min=10, message='İçerik en az 10 karakter olmalıdır.')
    ])
    submit = SubmitField('Gönder')

class PostForm(FlaskForm):
    content = TextAreaField('Yanıt', validators=[
        DataRequired(), Length(min=5, message='Yanıt en az 5 karakter olmalıdır.')
    ])
    submit = SubmitField('Yanıtla')

class SearchForm(FlaskForm):
    q = StringField('Ara', validators=[DataRequired(), Length(min=2)])
    submit = SubmitField('Ara')
