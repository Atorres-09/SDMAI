from datetime import datetime
from app import db
from flask_wtf import FlaskForm
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from wtforms import SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Optional

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    tickets = db.relationship('Ticket', backref='author', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(64), default='Open')  # E.g., Open, Closed
    priority = db.Column(db.String(64))  # E.g., Low, Medium, High
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    # Add other fields as needed

class TicketFilterForm(FlaskForm):
    status = SelectField('Status', choices=[('Open', 'Open'), ('Closed', 'Closed')], validators=[Optional()])
    priority = SelectField('Priority', choices=[('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High')], validators=[Optional()])
    search = StringField('Search', validators=[Optional()])
    submit = SubmitField('Apply Filters')

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    manager_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    tasks = db.relationship('Task', backref='project', lazy=True)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(64), default='Pending')
    due_date = db.Column(db.Date)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'))
    assignee_id = db.Column(db.Integer, db.ForeignKey('user.id'))

