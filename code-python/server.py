from flask import Flask, render_template, request, jsonify, make_response
import logging

logging.basicConfig(filename='code-python/log/app.log', level=logging.DEBUG)

class MyServer:
    def __init__(self, camera):
        self.app = Flask(__name__)
        self.camera = camera

        @self.app.route('/')
        def index():
            return render_template('camera_settings.html', camera_params=vars(camera.config))

        @self.app.route('/change/<param>', methods=['POST'])
        def change(param):
            if request.method == 'POST':
                data = request.get_json()  # Assuming JSON data, adjust as needed
                logging.info(f"RECEBIDO POST:\n {data}")
                # Process the data as needed and return a response
                self.camera.update_set['flag'] = True
                self.camera.update_set['parameter'] = data['parameter']
                self.camera.update_set['value'] = int(data['value'])
                response_message = {'message':f'"{param}" alterado para {data["value"]}'}
                response = make_response(jsonify(response_message), 200)
                return response
        
        @self.app.route('/params', methods=['GET'])
        def get_params():
            if request.method == 'GET':
                json = vars(camera.config)
                response = make_response(json, 200)
                return response
            else:
                message = {'message': f'Requisição inválida. Método Não Permitido. O método solicitado não é suportado.'}
                return make_response(jsonify(message), 405)


    def run(self):
        self.app.run(debug=True, use_reloader=False)

if __name__ == '__main__':
    server = MyServer()
    server.run()
