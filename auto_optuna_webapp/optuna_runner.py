import os
import re
import ast
import subprocess
import sys

TEMP_SCRIPT_DIR = "temp_scripts"
os.makedirs(TEMP_SCRIPT_DIR, exist_ok=True)


def extract_python_code(text_content):
    if not text_content:
        return None
    match = re.search(r"```python\s*([\s\S]+?)```|```\s*([\s\S]+?)```", text_content, re.DOTALL)
    return match.group(1) if match and match.group(1) else (match.group(2) if match else None)


def parse_final_params_from_string(output_string):
    if not output_string:
        return None
    match = re.search(r"FINAL_BEST_PARAMS:\s*(\{.*?\})", output_string, re.DOTALL)
    if match:
        param_str = match.group(1)
        try:
            return ast.literal_eval(param_str)
        except:
            try:
                import json
                return json.loads(param_str.replace("'", '"')
                                  .replace("True", "true")
                                  .replace("False", "false")
                                  .replace("None", "null"))
            except:
                return None
    return None


def run_generated_code(python_code, script_id=None):
    if not python_code:
        return "No code", "", -1

    script_name = f"{script_id or 'optuna_generated'}_{os.getpid()}.py"
    script_path = os.path.join(TEMP_SCRIPT_DIR, script_name)

    try:
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(python_code)

        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=3600,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"}
        )

        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return "Execution timed out.", "", -1
    except Exception as e:
        return f"Execution error: {e}", str(e), -1
    finally:
        try:
            if os.path.exists(script_path):
                os.remove(script_path)
        except:
            pass
