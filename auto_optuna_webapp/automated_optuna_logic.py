import re
import os
import sys
import traceback
import tempfile
import subprocess
import pandas as pd
from llm_prompt_builder import build_prompt
from api_client import get_client, get_response_from_model

def extract_python_code(llm_response):
    """从LLM响应中提取Python代码块"""
    code_blocks = re.findall(r'```python(.*?)```', llm_response, re.DOTALL)
    if code_blocks:
        return code_blocks[0].strip()
    code_blocks = re.findall(r'```(.*?)```', llm_response, re.DOTALL)
    if code_blocks:
        return code_blocks[0].strip()
    return llm_response.strip()

def generate_optuna_script_and_run(data_filepath, user_code_str, user_api_key_override=None, model_provider="deepseek"):
    result = {
        "status": "success",
        "message": "LLM 优化流程完成",
        "data_summary": {},
        "llm_response_text": None,
        "extracted_code": None,
        "stdout": None,
        "stderr": None,
        "return_code": None,
        "best_params": None,
        "best_value_log": None
    }

    try:
        df = pd.read_csv(data_filepath) if data_filepath.endswith(".csv") else pd.read_excel(data_filepath)
        result["data_summary"] = {
            "head": df.head().to_string(index=False),
            "info": str(df.info(buf=None)),
            "target_column_name": df.columns[-1],
            "target_nunique": df[df.columns[-1]].nunique(),
            "target_dtype": str(df[df.columns[-1]].dtype),
            "target_value_counts": df[df.columns[-1]].value_counts().to_string()
        }
    except Exception as e:
        result["status"] = "error"
        result["message"] = f"读取数据失败: {str(e)}"
        return result

    try:
        prompt = build_prompt(df, data_filepath, user_code_str)
        client = get_client(model_provider=model_provider, api_key_override=user_api_key_override)
        llm_response = get_response_from_model(client, prompt, model_provider=model_provider)
        result["llm_response_text"] = llm_response

        extracted_code = extract_python_code(llm_response)
        result["extracted_code"] = extracted_code

        with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode='w', encoding='utf-8') as temp_script:
            temp_script.write(extracted_code)
            temp_script_path = temp_script.name

        python_exec = sys.executable  # 使用当前虚拟环境的 Python 路径
        try:
            process = subprocess.run([python_exec, temp_script_path], capture_output=True, text=True, timeout=300)
            result["stdout"] = process.stdout
            result["stderr"] = process.stderr
            result["return_code"] = process.returncode

            if process.returncode == 0:
                for line in process.stdout.splitlines():
                    if line.strip().startswith("Best parameters"):
                        result["best_params"] = eval(line.split(":", 1)[1].strip())
                    if line.strip().startswith("Best value"):
                        result["best_value_log"] = line.strip()
        finally:
            os.remove(temp_script_path)

    except Exception as e:
        result["status"] = "error"
        result["message"] = f"优化过程中出错: {str(e)}"
        result["stderr"] = traceback.format_exc()

    return result
