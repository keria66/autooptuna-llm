from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import uuid
from werkzeug.utils import secure_filename
from automated_optuna_logic import generate_optuna_script_and_run

UPLOAD_FOLDER = os.path.abspath('uploads')
ALLOWED_EXTENSIONS_DATA = {'csv', 'xlsx'}
ALLOWED_EXTENSIONS_CODE = {'py', 'txt'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def allowed_file(filename, allowed_extensions):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/optimize', methods=['POST'])
def optimize():
    if 'dataFile' not in request.files:
        return jsonify({"status": "error", "message": "No data file part"}), 400

    data_file = request.files['dataFile']
    user_code_file = request.files.get('codeFile', None)
    user_api_key = request.form.get('user_api_key', None)
    model_provider = request.form.get('model_provider', 'deepseek')

    if data_file.filename == '':
        return jsonify({"status": "error", "message": "No selected data file"}), 400

    data_filepath = None
    user_code_str = ""

    if data_file and allowed_file(data_file.filename, ALLOWED_EXTENSIONS_DATA):
        data_filename = secure_filename(data_file.filename)
        unique_data_filename = f"{str(uuid.uuid4())[:8]}_{data_filename}"
        data_filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_data_filename)
        try:
            data_file.save(data_filepath)
        except Exception as e:
            return jsonify({"status": "error", "message": f"Could not save data file: {e}"}), 500
    else:
        return jsonify({"status": "error", "message": "Invalid data file type. Allowed: .csv, .xlsx"}), 400

    if user_code_file and user_code_file.filename != '':
        if allowed_file(user_code_file.filename, ALLOWED_EXTENSIONS_CODE):
            try:
                user_code_str = user_code_file.read().decode('utf-8')
            except Exception as e:
                if data_filepath and os.path.exists(data_filepath): os.remove(data_filepath)
                return jsonify({"status": "error", "message": f"Error reading code file: {e}"}), 400
        else:
            if data_filepath and os.path.exists(data_filepath): os.remove(data_filepath)
            return jsonify({"status": "error", "message": "Invalid code file type. Allowed: .py, .txt"}), 400

    print(f"[app.py] 用户选择模型: {model_provider}, 是否提供API Key: {'是' if user_api_key else '否'}")

    try:
        results = generate_optuna_script_and_run(
            data_filepath,
            user_code_str,
            user_api_key_override=user_api_key,
            model_provider=model_provider
        )
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        results = {"status": "error", "message": f"Critical error in /optimize: {str(e)}", "stderr": error_trace}
    finally:
        if data_filepath and os.path.exists(data_filepath):
            try:
                os.remove(data_filepath)
            except Exception as e:
                print(f"[app.py] 清理上传文件失败: {e}")

    return jsonify(results)

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

if __name__ == '__main__':
    print(f"Flask app starting. Upload folder: {app.config['UPLOAD_FOLDER']}")
    app.run(host='0.0.0.0', port=5000, debug=True)
