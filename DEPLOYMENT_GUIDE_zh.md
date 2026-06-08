# GitHub + Streamlit 发布说明

这个文件夹已经整理成一个可以直接上传到 GitHub 并在 Streamlit Community Cloud 发布的网页计算器项目。

## 需要上传的文件

请把本文件夹内的全部内容上传到一个新的 GitHub 仓库根目录，包括：

- `app.py`
- `calculator_core.py`
- `requirements.txt`
- `runtime.txt`
- `.streamlit/config.toml`
- `model/` 文件夹内的全部模型文件
- `README.md`
- `smoke_test.py`
- `STREAMLIT_CALCULATOR_QA_v0.6.md`

不要上传运行缓存目录，例如 `__pycache__`。

## Streamlit Cloud 设置

1. 登录 Streamlit Community Cloud。
2. 点击 `New app`。
3. 选择你的 GitHub 仓库和分支。
4. `Main file path` 填写：`app.py`。
5. 点击 `Deploy`。

Streamlit Cloud 会根据 `requirements.txt` 自动安装依赖。

## 发布前本地检查

如果本地已经安装 Python，可以在本目录运行：

```bash
pip install -r requirements.txt
python smoke_test.py
streamlit run app.py
```

看到 `SMOKE_TEST_PASS` 表示 Python 端预测结果和 R 端导出的锁定模型期望值一致。

如果 Windows 的 `python` 命令打开的是 Microsoft Store 占位程序，请改用真实 Python 路径，或在安装 Python 时勾选 `Add Python to PATH`。

## 使用边界

这个网页计算器只能作为论文配套的研究展示和风险分层工具，不能作为临床诊断器械。实际用于项目、医院或公共卫生系统前，需要用当地近期数据重新校准，并完成伦理和管理审批。

