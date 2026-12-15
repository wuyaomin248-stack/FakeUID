# 自定义 UID

《蓝色星原：旅谣》的 Cabbird 插件：自定义客户端 UID 水印文字，支持隐藏前缀和还原原始值。只影响本地显示，账号 UID 与网络数据保持原值。

[下载安装包](https://github.com/wuyaomin248-stack/FakeUID/releases/latest) · [来源](NOTICE.md) · [免责声明](DISCLAIMER.md)

## 使用

1. 安装 [Cabbird v1.5.1](https://github.com/CabbirdAP/Cabbird/releases/tag/v1.5.1)，下载本仓库 Release 的 **Windows x64 安装包**；系统需有 Microsoft Visual C++ 2015–2022 x64 运行库。
2. 退出游戏，把压缩包内的 `FakeUID` 文件夹放入 `Cabbird/plugins/`。
3. 启动游戏，在 Cabbird 启用 **自定义 UID**，输入显示文字，点击 **应用**。
4. 按需勾选 **隐藏 UID 前缀**；点击 **还原原始值** 恢复游戏水印。

- 支持 1–256 个单行 UTF-8 字符，排除控制字符和 `< >` 标记；设置通过宿主保存。
- 使用具名、类型校验后的运行时元数据，客户端类型变化时需重新验证兼容性。
- 版本 `1.0.1+local.metadata.1`；本次发布检查覆盖构建和离线应用、还原及停止清理流程，实服与长期稳定性另行验证。

## 构建

Windows x64、Visual Studio 2022 C++ 工具链、Python 3.11。在 PowerShell 或命令提示符中执行；构建脚本会优先使用当前 `cl.exe`，否则通过 Visual Studio Installer 自动定位 x64 工具链：

```powershell
python -m pip install -r requirements.txt
python tests/run.py
```

产物：`out/FakeUID/`。公开 SDK 和 nlohmann/json 头文件已随源码提供；完整源码也在 Release 中。

非官方项目，按现状提供。主体采用 **AGPL-3.0-only**，nlohmann/json 保留 MIT 许可，详见 [NOTICE.md](NOTICE.md) 与 [LICENSE](LICENSE)。
