import os

def build_prompt(df, data_path=None, user_code=""):
    # 如果提供了 data_path，则获取绝对路径
    abs_path = os.path.abspath(data_path) if data_path else "内存中的DataFrame"
    
    target = df.columns[-1]
    head = df.head().to_string()
    buffer = df.info(buf=None) if hasattr(df, 'info') else ""
    info_str = str(buffer)

    prompt = (
        "你是一位顶尖的 Python 编程专家和 Optuna 优化助手。\n"
        "用户提供了模型代码（如有），请基于该模型结构进行超参数优化。\n"
        f"数据来源: `{abs_path}`\n"
        f"推测的目标列: `{target}`\n"
        f"数据预览:\n```\n{head}\n```\n"
        f"数据信息:\n```\n{info_str}\n```\n"
    )

    if user_code:
        prompt += (
            f"\n用户提供的模型代码如下，请保留该模型结构:\n"
            f"```python\n{user_code.strip()}\n```\n"
        )
    else:
        prompt += "\n用户未提供模型代码，请选择合适模型（如随机森林）进行建模。\n"

    prompt += (
        "\n任务要求:\n"
        "- 自动判断是分类还是回归任务。\n"
        "- 保留模型结构，识别其可调参数。\n"
        "- 使用 Optuna 编写优化逻辑。\n"
        "- 使用 train_test_split 拆分训练/验证集。\n"
        "- 添加合理的数据预处理（如标准化、标签编码）。\n"
        "- 最终输出：print('FINAL_BEST_PARAMS:', best_params)\n"
        "- 搜索次数应为 50-100 次。\n"
    )

    return prompt