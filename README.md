# GitPulse

一行命令给任意 Git 仓库做“全面体检”，生成可直接贴进 README 的暗色高颜值 **SVG 健康仪表盘** 与终端报告（零第三方依赖）。

## 检测维度

- **Health Score & Grade**：综合提交规范、活跃度、巴士系数与历史沉淀给出 0-100 分与等级。
- **Bus Factor（巴士系数）**：评估项目是否过度依赖单一核心贡献者。
- **Conventional Commits**：统计符合 `feat:` / `fix:` 等规范的提交比例。
- **12-Week Commit Pulse**：近 12 周提交活跃度脉冲柱状图。
- **Top Hotspot Files**：识别修改最频繁的热点文件（通常是潜在技术债或核心入口）。

## 快速开始

```bash
# 查看终端体检报告
PYTHONPATH=src python -m gitpulse /path/to/your/repo

# 生成可直接嵌入 README 的 SVG 仪表盘
PYTHONPATH=src python -m gitpulse /path/to/your/repo --svg ./gitpulse.svg
```

## License

MIT
