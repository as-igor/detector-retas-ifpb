from flask import Flask, render_template, request, jsonify, make_response
import logging

logging.basicConfig(filename='log/app.log', level=logging.DEBUG)

class Server:
    def __init__(self, camera, algoritmo):
        self.app = Flask(__name__)
        self.camera = camera
        self.algoritmo = algoritmo

        @self.app.route('/')
        def index():
            return render_template('camera_settings.html', camera_params=vars(camera.config))

        @self.app.route('/change/<param>', methods=['POST'])
        def change(param):
            if request.method == 'POST':
                data = request.get_json()  # Assuming JSON data, adjust as needed
                logging.info(f"RECEBIDO POST:\n {data}")
                # Process the data as needed and return a response
                try:
                    self.camera.update_info['parameter'] = data['parameter']
                    self.camera.update_info['value'] = int(data['value'])
                    self.camera.has_update = True
                except Exception as e:
                    response_message = {'message': f"Não foi possivel alterar o valor de \"{param}\""}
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
            if self.camera.open():
                ret, frame = self.camera.read()
                if not ret:
                    response = make_response(jsonify({"message": "Erro ao capturar frame da camera"}), 500)
                    self.camera.release()
                    return response
                cont = 0
                res = 0
                while cont < 5:
                    now = self.algoritmo.run(int(tipo), frame)
                    if now == -2:
                        response = make_response(jsonify({"message": "Erro ao calcular diferenca de coeficiente angular"}), 500)
                        self.camera.release()
                        return response
                    res += now
                    cont += 1
                res /= 5
                response = make_response(jsonify({"result": res}), 200)
            else:
                response = make_response(jsonify({"message": "Erro ao abrir camera"}), 500)
            self.camera.release()
            return response

    def run(self):
        self.app.run(debug=True, use_reloader=False)

if __name__ == '__main__':
    server = Server()
    server.run()
