# 贡献指南

欢迎加入 oil-reserve-toolkit 项目！以下是贡献方式。

## 如何贡献

### 1. 报告 Bug
- 使用 [Issue Tracker](https://github.com/kwon85428-art/oil-reserve-toolkit/issues)
- 提供复现步骤和预期行为

### 2. 提交新功能
1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启 Pull Request

### 3. 开发环境设置

```bash
# 克隆项目
git clone https://github.com/kwon85428-art/oil-reserve-toolkit.git
cd oil-reserve-toolkit

# 安装 Python 依赖
cd python
pip install -e ".[dev]"

# 运行测试
pytest tests/

# 启动后端
cd ../web/backend
uvicorn app.main:app --reload

# 前端直接打开 index.html（或使用 nginx）
```

## 代码规范

### Python
- 遵循 PEP 8
- 使用类型注解
- 函数必须有 docstring

### 示例
```python
def calculate_rate(params: BarrierParams) -> float:
    """
    计算临界产量
    
    Args:
        params: 隔板参数对象
        
    Returns:
        临界产量 (m³/d)
    """
    # 实现...
    return result
```

## 目录结构

```
oil-reserve-toolkit/
├── python/           # Python SDK
│   ├── reserve_calc/ # 核心库
│   └── tests/        # 单元测试
├── web/              # Web 版
│   ├── frontend/     # React 前端
│   └── backend/      # FastAPI 后端
├── docs/             # 文档
├── excel/            # Excel 原型
└── standards/        # 制度文本参考
```

## 许可证

MIT License - 详见 LICENSE 文件

## 联系

- GitHub Issues
- Email: kwon85428-art@users.noreply.github.com
