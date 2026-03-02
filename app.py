from flask import Flask, render_template, request, flash, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mi_clave_secreta_super_segura' # Para mensajes flash
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///usuarios.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo de Base de Datos
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

# Crear la base de datos
with app.app_context():
    db.create_all()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        nombre = request.form.get('nombre').strip()
        email = request.form.get('email').strip()

        # --- CRITERIO 1: VALIDACIÓN DE DATOS ---
        if not nombre or not email:
            flash("Todos los campos son obligatorios.", "danger")
        elif len(nombre) < 3:
            flash("El nombre es muy corto.", "danger")
        elif "@" not in email:
            flash("Formato de email inválido.", "danger")
        else:
            # --- CRITERIO 2: SEGURIDAD SQL (Consultas Parametrizadas) ---
            # Al usar el ORM (db.session.add), Flask-SQLAlchemy escapa 
            # automáticamente los caracteres peligrosos.
            nuevo_usuario = Usuario(nombre=nombre, email=email)
            try:
                db.session.add(nuevo_usuario)
                db.session.commit()
                flash("¡Usuario registrado con éxito!", "success")
            except:
                db.session.rollback()
                flash("El email ya existe o hubo un error.", "danger")
                
    usuarios = Usuario.query.all()
    return render_template('index.html', usuarios=usuarios)

if __name__ == '__main__':
    app.run(debug=True)