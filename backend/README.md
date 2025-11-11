integrantes:
    Nicolas Plaza
    martin rivera
    benjamin sepulveda




# 🌐 Proyecto CGE — Backend (Django) + Frontend (Angular)
Este proyecto combina una **API REST en Django** y un **Frontend en Angular**, funcionando de manera conjunta. La API gestiona los datos de clientes, medidores y lecturas, mientras que Angular provee la interfaz visual.
## 🚀 Requisitos previos
### 🔧 General
- Python 3.10 o superior  
- Node.js 18+ y npm  
- MySQL 8.0 o compatible  
- Git
### 💻 Adicional para Windows (por WeasyPrint)
Si el proyecto se ejecuta en **Windows**, instala las librerías gráficas necesarias para `WeasyPrint`:
1. Descarga **GTK Runtime** desde:  
   👉 [https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases)
2. Ejecuta el instalador (usa la ruta por defecto):
C:\Program Files\GTK3-Runtime Win64\


Copiar código
3. Agrega esta ruta al **PATH del sistema**:
C:\Program Files\GTK3-Runtime Win64\bin

Copiar código
4. Reinicia tu terminal o VSCode.
> 💡 En Linux no hace falta instalar GTK manualmente. Solo si falla, ejecuta:
> ```
> sudo apt install libcairo2 libpango-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info
> ```
## ⚙️ Configuración del entorno
### 1️⃣ Clonar el repositorio
```
git clone <URL_DEL_REPO>
cd proyecto_cge/backend
2️⃣ Crear y activar entorno virtual

Copiar código
python -m venv venv
source venv/bin/activate     # En Linux/macOS
venv\Scripts\activate        # En Windows
3️⃣ Instalar dependencias

Copiar código
pip install -r backend/requirements.txt
4️⃣ Variables de entorno (.env)
Crea un archivo .env dentro de backend/ con lo siguiente:

ini
Copiar código
SECRET_KEY=django-insecure-b-$l^r1tgct(5#vi*^0v3me9(yu%&h%+t=7%=*68g+f6b_8m4&
DEBUG=True
DB_NAME=proyecto_cge
DB_USER=django
DB_PASS=@Nicklix121q
DB_HOST=localhost
DB_PORT=3306
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USER=afasa030@gmail.com
EMAIL_PASS=abzf bnid npgi dgbj
DEFAULT_FROM_EMAIL=afasa030@gmail.com
5️⃣ Configurar base de datos
En backend/settings.py, asegúrate de tener:

python
Copiar código
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASS'),
        'HOST': os.getenv('DB_HOST'),
        'PORT': os.getenv('DB_PORT'),
    }
}
🛠️ Migraciones y datos iniciales
Ejecuta en la carpeta backend/:


Copiar código
python manage.py makemigrations
python manage.py migrate
Opcionalmente, crea un superusuario:


Copiar código
python manage.py createsuperuser
💻 Ejecución del proyecto
⚠️ Este proyecto debe ejecutarse en dos ventanas de terminal separadas.

🖥️ 1. Backend (API Django)
En la carpeta backend/:


Copiar código
python manage.py runserver
Servidor activo en:
👉 http://localhost:8000

🌍 2. Frontend (Angular)
En otra terminal, dentro de la carpeta frontend/:


Copiar código
npm install
ng serve