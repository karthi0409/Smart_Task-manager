from flask import render_template, request, redirect, url_for, session, flash, jsonify
from app import db
from models import User, Task
from datetime import datetime
import logging

def init_routes(app):
    
    @app.route('/')
    def index():
        """Redirect to login if not authenticated, otherwise dashboard"""
        if 'user_id' in session:
            return redirect(url_for('dashboard'))
        return redirect(url_for('login'))
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """Login page and authentication"""
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            
            # Validation
            if not username or not password:
                flash('Please enter both username and password.', 'error')
                return render_template('login.html')
            
            # Find user
            user = User.query.filter_by(username=username).first()
            
            if user and user.check_password(password):
                session['user_id'] = user.id
                session['username'] = user.username
                logging.debug(f"User {username} logged in successfully")
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password.', 'error')
                return render_template('login.html')
        
        return render_template('login.html')
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        """Registration page and user creation"""
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            
            # Validation
            if not username or not password:
                flash('Please enter both username and password.', 'error')
                return render_template('register.html')
            
            if len(username) < 3:
                flash('Username must be at least 3 characters long.', 'error')
                return render_template('register.html')
            
            if len(password) < 6:
                flash('Password must be at least 6 characters long.', 'error')
                return render_template('register.html')
            
            # Check if user already exists
            existing_user = User.query.filter_by(username=username).first()
            if existing_user:
                flash('Username already exists. Please choose a different one.', 'error')
                return render_template('register.html')
            
            # Create new user
            try:
                user = User(username=username)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                
                # Auto-login after registration
                session['user_id'] = user.id
                session['username'] = user.username
                flash('Registration successful! Welcome to Smart Task Manager.', 'success')
                logging.debug(f"New user {username} registered and logged in")
                return redirect(url_for('dashboard'))
            
            except Exception as e:
                db.session.rollback()
                logging.error(f"Registration error: {e}")
                flash('An error occurred during registration. Please try again.', 'error')
                return render_template('register.html')
        
        return render_template('register.html')
    
    @app.route('/dashboard')
    def dashboard():
        """Main dashboard with user's tasks"""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        user_id = session['user_id']
        
        # Define priority order for consistent querying
        priority_order = db.case(
            (Task.priority == 'high', 1),
            (Task.priority == 'medium', 2),
            (Task.priority == 'low', 3),
            else_=2
        )
        
        # Check if priority column exists and handle migration
        try:
            tasks = Task.query.filter_by(user_id=user_id).order_by(
                Task.completed.asc(), 
                priority_order.asc(), 
                Task.created_at.desc()
            ).all()
        except Exception as e:
            logging.error(f"Database schema error: {e}")
            try:
                # Try to add the priority column if it doesn't exist
                with db.engine.connect() as conn:
                    conn.execute(db.text("ALTER TABLE tasks ADD COLUMN priority VARCHAR(20) DEFAULT 'medium'"))
                    conn.commit()
                logging.info("Added priority column to existing tasks table")
                # Try the query again
                tasks = Task.query.filter_by(user_id=user_id).order_by(
                    Task.completed.asc(), 
                    priority_order.asc(), 
                    Task.created_at.desc()
                ).all()
            except Exception as migration_error:
                logging.error(f"Migration failed: {migration_error}")
                # Fallback to simple ordering
                tasks = Task.query.filter_by(user_id=user_id).order_by(Task.completed.asc(), Task.created_at.desc()).all()
        
        return render_template('dashboard.html', tasks=tasks)
    
    @app.route('/add_task', methods=['POST'])
    def add_task():
        """Add a new task"""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        title = request.form.get('title', '').strip()
        notes = request.form.get('notes', '').strip()
        due_date_str = request.form.get('due_date', '').strip()
        priority = request.form.get('priority', 'medium').strip()
        
        # Validation
        if not title:
            flash('Task title is required.', 'error')
            return redirect(url_for('dashboard'))
        
        if priority not in ['low', 'medium', 'high']:
            priority = 'medium'
        
        # Parse due date if provided
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid due date format.', 'error')
                return redirect(url_for('dashboard'))
        
        # Create task
        try:
            task = Task(
                title=title,
                notes=notes if notes else None,
                due_date=due_date,
                priority=priority,
                user_id=session['user_id']
            )
            db.session.add(task)
            db.session.commit()
            flash('Task added successfully!', 'success')
            logging.debug(f"Task '{title}' with priority '{priority}' added for user {session['username']}")
        
        except Exception as e:
            db.session.rollback()
            logging.error(f"Add task error: {e}")
            flash('An error occurred while adding the task.', 'error')
        
        return redirect(url_for('dashboard'))
    
    @app.route('/edit_task/<int:task_id>', methods=['POST'])
    def edit_task(task_id):
        """Edit an existing task"""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        task = Task.query.filter_by(id=task_id, user_id=session['user_id']).first()
        if not task:
            flash('Task not found.', 'error')
            return redirect(url_for('dashboard'))
        
        title = request.form.get('title', '').strip()
        notes = request.form.get('notes', '').strip()
        due_date_str = request.form.get('due_date', '').strip()
        priority = request.form.get('priority', 'medium').strip()
        
        # Validation
        if not title:
            flash('Task title is required.', 'error')
            return redirect(url_for('dashboard'))
        
        if priority not in ['low', 'medium', 'high']:
            priority = 'medium'
        
        # Parse due date if provided
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid due date format.', 'error')
                return redirect(url_for('dashboard'))
        
        # Update task
        try:
            task.title = title
            task.notes = notes if notes else None
            task.due_date = due_date
            task.priority = priority
            db.session.commit()
            flash('Task updated successfully!', 'success')
            logging.debug(f"Task {task_id} updated for user {session['username']}")
        
        except Exception as e:
            db.session.rollback()
            logging.error(f"Edit task error: {e}")
            flash('An error occurred while updating the task.', 'error')
        
        return redirect(url_for('dashboard'))
    
    @app.route('/toggle_task/<int:task_id>', methods=['POST'])
    def toggle_task(task_id):
        """Toggle task completion status"""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        task = Task.query.filter_by(id=task_id, user_id=session['user_id']).first()
        if not task:
            flash('Task not found.', 'error')
            return redirect(url_for('dashboard'))
        
        try:
            task.completed = not task.completed
            db.session.commit()
            status = "completed" if task.completed else "reopened"
            flash(f'Task {status} successfully!', 'success')
            logging.debug(f"Task {task_id} {status} for user {session['username']}")
        
        except Exception as e:
            db.session.rollback()
            logging.error(f"Toggle task error: {e}")
            flash('An error occurred while updating the task.', 'error')
        
        return redirect(url_for('dashboard'))
    
    @app.route('/delete_task/<int:task_id>', methods=['POST'])
    def delete_task(task_id):
        """Delete a task"""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        task = Task.query.filter_by(id=task_id, user_id=session['user_id']).first()
        if not task:
            flash('Task not found.', 'error')
            return redirect(url_for('dashboard'))
        
        try:
            db.session.delete(task)
            db.session.commit()
            flash('Task deleted successfully!', 'success')
            logging.debug(f"Task {task_id} deleted for user {session['username']}")
        
        except Exception as e:
            db.session.rollback()
            logging.error(f"Delete task error: {e}")
            flash('An error occurred while deleting the task.', 'error')
        
        return redirect(url_for('dashboard'))
    
    @app.route('/logout')
    def logout():
        """Logout and clear session"""
        username = session.get('username', 'Unknown')
        session.clear()
        flash('You have been logged out successfully.', 'success')
        logging.debug(f"User {username} logged out")
        return redirect(url_for('login'))
