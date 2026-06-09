"""
Punto de entrada para levantar la API localmente.

Uso:
    python run.py
Luego la API queda disponible en http://127.0.0.1:5000
"""

from app import create_app

app = create_app("tareas.db")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
