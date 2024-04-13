from flask import Flask, render_template, request, jsonify, make_response
from camera import Camera
from params.camera import comentario_params
from helpers.constantes import *
from helpers.funcoes import *
import logging

logging.basicConfig(filename='log/app.log', level=logging.DEBUG)

class Server:
    def __init__(self, camera : Camera):
        self.app = Flask(__name__)
        self.camera = camera

        @self.app.route('/')
        def index():
            return render_template('camera_settings.html', camera_params=vars(self.camera.config), comentario_params=comentario_params)

        @self.app.route('/change/<param>', methods=['POST'])
        def change(param):
            data = request.get_json()  # Assuming JSON data, adjust as needed
            logging.info(f"RECEBIDO POST:\n {data}")
            # Process the data as needed and return a response
            try:
                self.camera.update_info['parameter'] = data['parameter']
                self.camera.update_info['value'] = int(data['value'])
                self.camera.has_update = True
            except Exception as e:
                response_message = {'message': f"Não foi possivel alterar o valor de \"{param}\" exception reportada: {e}"}
                response = make_response(jsonify(response_message), 500)
                return response
            response_message = {'message': f"\"{param}\" -> {data['value']}"}
            response = make_response(jsonify(response_message), 200)
            return response
        
        @self.app.route('/params', methods=['GET'])
        def get_params():
                params_dict = vars(camera.config)
                response = make_response(params_dict, 200) # dict turns into a json
                return response
        
        @self.app.route('/coeficiente/<tipo>', methods=['GET'])
        def get_coeficiente_angular(tipo):
            ok = True
            response = None
            if not self.camera.isOpened():
                ok = self.camera.open()
            if ok:
                ret, frame = self.camera.read()
                if not ret:
                    response = make_response(jsonify({"message": "Erro ao capturar frame da camera"}), 500)
                    return response
                resultado, skips = valor_medio_coeficiente_angular(self.camera.algoritmo.run, int(tipo), frame)
                response = make_response(jsonify({"resultado": resultado, "skips": skips}))
            else:
                response = make_response(jsonify({"message": "Erro ao abrir camera"}), 500)
            return response

    def run(self):
        self.app.run(debug=True, use_reloader=False)
