# 俄罗斯方块

使用 Python + pygame 实现的经典俄罗斯方块小游戏。

## 环境准备

```bash
cd "/Users/tina/Documents/cursortest/demo/新文件_AI创始"
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# 注：Python 3.14 使用 pygame-ce（已在 requirements.txt 中配置）
```

## 运行

```bash
source venv/bin/activate
python tetris.py
```

## 操作说明

| 按键 | 功能 |
|------|------|
| ← → | 左右移动 |
| ↑ | 旋转 |
| ↓ | 软降（加速下落） |
| 空格 | 硬降（瞬间落底） |
| P | 暂停 / 继续 |
| R | 重新开始 |
| Esc | 退出 |
