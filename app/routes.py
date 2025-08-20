from flask import render_template, flash, redirect, url_for, request
from app import app, db
from app.forms import ProjectForm, RegistrationForm, LoginForm, TaskForm, TicketForm, DocumentForm, TicketFilterForm
from app.models import Project, Task, User, Ticket
from flask_login import current_user, login_user, logout_user, login_required
from app.utils import save_document

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html', title='Home')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password')
            return redirect(url_for('login'))
        login_user(user, remember=form.remember_me.data)
        return redirect(url_for('index'))
    return render_template('login.html', title='Login', form=form)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/ticket/new', methods=['GET', 'POST'])
@login_required
def new_ticket():
    form = TicketForm()
    if form.validate_on_submit():
        ticket = Ticket(title=form.title.data, description=form.description.data, author=current_user)
        db.session.add(ticket)
        db.session.commit()
        flash('Your ticket has been created!', 'success')
        return redirect(url_for('index'))
    return render_template('create_ticket.html', title='New Ticket', form=form, legend='New Ticket')

@app.route('/ticket/<int:ticket_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_ticket(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    if ticket.author != current_user:
        flash('You are not authorized to edit this ticket.')
        return redirect(url_for('index'))
    form = TicketForm()
    if form.validate_on_submit():
        ticket.title = form.title.data
        ticket.description = form.description.data
        db.session.commit()
        flash('Your ticket has been updated!', 'success')
        return redirect(url_for('index'))
    elif request.method == 'GET':
        form.title.data = ticket.title
        form.description.data = ticket.description
    return render_template('create_ticket.html', title='Edit Ticket', form=form, legend='Edit Ticket')

@app.route('/ticket/<int:ticket_id>/delete', methods=['POST'])
@login_required
def delete_ticket(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    if ticket.author != current_user:
        flash('You are not authorized to delete this ticket.')
        return redirect(url_for('index'))
    db.session.delete(ticket)
    db.session.commit()
    flash('Your ticket has been deleted!', 'success')
    return redirect(url_for('index'))

@app.route('/tickets', methods=['GET', 'POST'])
@login_required
def tickets():
    form = TicketFilterForm()
    query = Ticket.query
    
    if form.validate_on_submit():
        if form.status.data:
            query = query.filter_by(status=form.status.data)
        if form.priority.data:
            query = query.filter_by(priority=form.priority.data)
        if form.search.data:
            query = query.filter(Ticket.title.contains(form.search.data) | Ticket.description.contains(form.search.data))
    
    filtered_tickets = query.all()
    return render_template('tickets.html', title='Tickets', form=form, tickets=filtered_tickets)

@app.route('/projects')
@login_required
def projects():
    projects = Project.query.all()
    return render_template('projects.html', projects=projects)

@app.route('/project/new', methods=['GET', 'POST'])
@login_required
def new_project():
    form = ProjectForm()
    if form.validate_on_submit():
        project = Project(name=form.name.data, description=form.description.data)
        db.session.add(project)
        db.session.commit()
        flash('New project created!', 'success')
        return redirect(url_for('projects'))
    return render_template('create_project.html', form=form)

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_document():
    form = DocumentForm()
    if form.validate_on_submit():
        if form.document.data:
            document_filename = save_document(form.document.data)
            flash('Document uploaded successfully!', 'success')
            # Logic to save document information to the database
        return redirect(url_for('index'))
    return render_template('upload_document.html', form=form)

@app.route('/tasks')
@login_required
def tasks():
    tasks = Task.query.all()
    return render_template('tasks.html', tasks=tasks)

@app.route('/task/new', methods=['GET', 'POST'])
@login_required
def new_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(title=form.title.data, description=form.description.data)
        db.session.add(task)
        db.session.commit()
        flash('New task created!', 'success')
        return redirect(url_for('tasks'))
    return render_template('create_task.html', form=form)

def test_register(client):
    response = client.post('/register', data={
        'username': 'testuser',
        'email': 'testuser@example.com',
        'password': 'password',
        'confirm_password': 'password'
    })
    assert b'Congratulations, you are now a registered user!' in response.data