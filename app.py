from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = 'ammar_security_key_2026' #

# إعدادات قاعدة البيانات وفولدر الصور
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db' #
app.config['UPLOAD_FOLDER'] = 'static/uploads' #
db = SQLAlchemy(app)

# --- الجداول (Database Models) ---

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    products = db.relationship('Product', backref='category', lazy=True) #

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.String(50), default="حسب الاتفاق") #
    image = db.Column(db.String(100), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False) #

# تأكد من وجود فولدر رفع الصور
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# --- المسارات (Routes) ---

@app.route('/')
def home():
    # بنجيب الأقسام والمنتجات عشان نعرضهم في الواجهة
    categories = Category.query.all()
    products = Product.query.all()
    return render_template('index.html', categories=categories, products=products)

@app.route('/admin', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # يوزر وباسورد عمار
        if request.form.get('username') == "ammar" and request.form.get('password') == "12345":
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        else:
            flash("بيانات الدخول غلط!", "danger")
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    categories = Category.query.all() #
    return render_template('admin.html', categories=categories)

@app.route('/add_category', methods=['POST'])
def add_category():
    cat_name = request.form.get('cat_name')
    if cat_name:
        new_cat = Category(name=cat_name)
        db.session.add(new_cat)
        db.session.commit()
        flash(f'تم إضافة القسم "{cat_name}" بنجاح!', "success") #
    return redirect(url_for('dashboard'))

@app.route('/add_product', methods=['POST'])
def add_product():
    name = request.form.get('name')
    price = request.form.get('price') or "حسب الاتفاق" #
    category_id = request.form.get('category_id')
    file = request.files['image']
    
    if file and category_id:
        img_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(img_path)
        
        new_product = Product(name=name, price=price, image=file.filename, category_id=category_id)
        db.session.add(new_product)
        db.session.commit()
        flash(f'تمت إضافة المنتج "{name}" بنجاح!', "success") #
    
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all() # إنشاء الجداول
    app.run(debug=True)