import os
from flask import Flask, request, jsonify, render_template_string
from weasyprint import HTML

# Inicializar la aplicación Flask
app = Flask(__name__)

# --- Esta es tu plantilla HTML, la ponemos aquí por simplicidad ---
# (Idealmente, iría en un archivo separado, pero así es más fácil empezar)
HTML_TEMPLATE = """
<html>
<head>
    <style>
        body { font-family: sans-serif; padding: 30px; }
        h1 { color: #4a86e8; }
        .factura-info { margin-top: 20px; }
        .factura-info p { margin: 5px 0; }
        .item-table { width: 100%; border-collapse: collapse; margin-top: 25px; }
        .item-table th, .item-table td { border: 1px solid #ccc; padding: 8px; }
        .item-table th { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <h1>Factura de Ejemplo</h1>
    
    <div class="factura-info">
        <p><strong>Cliente:</strong> {{ nombre_cliente }}</p>
        <p><strong>Email:</strong> {{ email }}</p>
        <p><strong>ID de Fila (AppSheet):</strong> {{ id_fila }}</p>
    </div>

    <h2>Total a Pagar: ${{ monto_total }}</h2>

    </body>
</html>
"""

# Define la ruta (endpoint) que AppSheet va a llamar
@app.route("/generarPDF", methods=["POST"])
def generar_pdf():
    try:
        # 1. Recibir los datos JSON que manda AppSheet
        data = request.get_json()

        # Extraer los datos (con valores por defecto por si no vienen)
        contexto = {
            "nombre_cliente": data.get("cliente", "N/A"),
            "email": data.get("email", "N/A"),
            "monto_total": data.get("monto_total", 0),
            "id_fila": data.get("id_fila", "N/A")
        }

        # 2. Renderizar la plantilla HTML con los datos
        # Usamos render_template_string para usar la variable HTML_TEMPLATE
        html_renderizado = render_template_string(HTML_TEMPLATE, **contexto)

        # 3. Generar el PDF en memoria
        pdf_en_memoria = HTML(string=html_renderizado).write_pdf()

        # 4. --- ¡ACCIÓN FUTURA! ---
        # Aquí es donde pondrías tu código para subir el PDF a Google Drive
        # (Usando la API de Google Drive)
        # Por ahora, solo simulamos el éxito.
        
        # 5. Devolver una respuesta JSON de éxito a AppSheet
        # AppSheet verá esto y sabrá que la automatización funcionó.
        return jsonify({
            "status": "exito",
            "mensaje": f"PDF generado en memoria para {contexto['nombre_cliente']}",
            "bytes_pdf": len(pdf_en_memoria) # Solo para verificar
        }), 200

    except Exception as e:
        # Si algo falla, devuelve un error a AppSheet
        return jsonify({"status": "error", "mensaje": str(e)}), 500

# Esto es necesario para que Render pueda iniciar el servidor
if __name__ == "__main__":
    # Render usa un servidor Gunicorn, pero esto es útil para pruebas locales
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))