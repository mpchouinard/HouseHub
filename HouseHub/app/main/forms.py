from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, SubmitField, SelectMultipleField, SelectField, ValidationError, IntegerField, TextAreaField, DateField, BooleanField
from wtforms_sqlalchemy.fields import QuerySelectMultipleField
from wtforms_sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, Email, NumberRange, Length
import sqlalchemy as sqla
from app import db
from app.main.models import Course, Instructor, Student, TakenCourse, Major, Faculty, TopicOfInterest
from flask_login import current_user
from wtforms.widgets import ListWidget, CheckboxInput
