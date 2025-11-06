from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

app = Flask(__name__)

#deciding the db location and name here we used sqlite for simplicity
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'

# Initialize the database
db = SQLAlchemy(app)

# Define a simple model for demonstration
class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    date_created = db.Column(db.DateTime, default=datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Task {self.task}> <Completed {self.completed}> <Date {self.date_created}>'

with app.app_context():
    db.create_all()


@app.route('/', methods = ['GET', 'POST'])
def index():
    if request.method == 'POST':
        task_content = request.form['task']
        #now we need to add this task to the database
        new_task = Todo(task=task_content)
        
        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect('/')
        except:

            return 'There was an issue adding your task'
    else:
        tasks = Todo.query.order_by(Todo.date_created).all()
        return render_template('index.html' , tasks=tasks)



@app.route("/delete/<int:id>")
def delete(id):
    task_to_delete = Todo.query.get_or_404(id)
    try:
        db.session.delete(task_to_delete)
        db.session.commit()
        return redirect('/')
    except:
        return 'There was a problem deleting that task'
    
@app.route("/update/<int:id>", methods=['GET', 'POST'])  
def update(id):
    task_to_update = Todo.query.get_or_404(id)
    if request.method == 'POST':
        #fetching the task from the row and updating it with the value from the form
        task_to_update.task = request.form['task'] 
        try:
            db.session.commit()
            return redirect('/')
        except:
            return 'There was an issue updating your task'
        
    else:
        return render_template('update.html', task=task_to_update)
        

if __name__ == '__main__':
    app.run(debug=True)