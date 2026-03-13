from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, SelectField, BooleanField, IntegerField
from wtforms.validators import DataRequired, Length, Optional

class CategoryForm(FlaskForm):
    name = StringField('İsim', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Açıklama', validators=[Optional()])
    icon = StringField('İkon (emoji)', validators=[Optional(), Length(max=10)])
    color = StringField('Renk (#hex)', validators=[Optional(), Length(max=7)])
    order = IntegerField('Sıralama', default=0)
    is_active = BooleanField('Aktif', default=True)
    submit = SubmitField('Kaydet')

class BanUserForm(FlaskForm):
    reason = StringField('Ban Sebebi', validators=[DataRequired(), Length(max=255)])
    submit = SubmitField('Banla')

class RankChangeForm(FlaskForm):
    rank_id = SelectField('Rütbe', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Güncelle')
