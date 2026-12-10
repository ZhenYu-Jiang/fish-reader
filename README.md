# Fish Reader / 鱼阅

本地 TXT 阅读器，基于 Python 与 PyQt5。

## 运行

安装 Python 3，执行 `python -m pip install -r requirements.txt`，然后运行 `python main.py`。
本机 start.bat / run.bat 启动原有 dist 版本；run-dev.bat 启动开发源码，优先使用项目 .venv，否则使用 PATH 中的 Python。仓库不包含 dist。详见 DEVELOPMENT.md。

## 阅读操作

- Ctrl+O 打开文件，也可拖入 TXT。
- 左右方向键切换章节；上下方向键、Page Up / Page Down 滚动正文。
- Ctrl+Up / Ctrl+Down 调整字号；调整字体、颜色和行距保留章内相对位置。
- T 打开目录，输入关键词筛选，单击章节跳转。
- Space 开关自动滚动；手动滚动到章末不会强制翻章。
- Ctrl+S 打开设置；Ctrl+Q 退出。

## 数据与验证

阅读记录和设置保存在 data/，不会提交到仓库。小说、备份、构建产物同样不上传。
运行测试：`python -m unittest discover -s app -p "test_*.py" -v`。
本轮验证使用临时测试文件和 Qt 离屏环境，未验证在线书源可用性。
源码更新不自动替换已有 dist 可执行程序。

