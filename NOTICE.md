# 来源与许可

- 上游：[CabbirdAP/Cabbird v1.2.1 的 FakeUID](https://github.com/CabbirdAP/Cabbird/tree/v1.2.1/plugins/FakeUID)，原作者标识 `Cabbird`；本仓库由 `wuyaomin248-stack` 整理本地修改版 `1.0.1+local.metadata.1`。
- 本地修改使用具名 IL2CPP 元数据解析水印和当前玩家显示 UID，保留显示编辑、还原和停止清理路径。2026-12-07 整理独立构建、离线检查及发布文档，运行逻辑保持本地修改版源码。
- 宿主与公开 SDK 提交 `5c2ba567dcec10229d65e5d1e0348dda387e5c87`；`sdk/include/cabbird/sdk/` 的 28 份头文件与上游该提交逐项一致。
- 插件主体与公开 SDK：**AGPL-3.0-only**，完整条款见 [LICENSE](LICENSE)，原版权归相应作者。
- nlohmann/json：Copyright (c) 2013-2022 Niels Lohmann，**MIT**；源码头文件及原始许可保留于 [third_party/json](third_party/json/LICENSE.MIT)。
- 仓库与附件不含游戏客户端、完整 dump、私有声明、个人配置、账号或运行日志；发布源码包含所需公开头文件和构建脚本。

本项目与游戏开发商、发行商及 Cabbird 上游无官方合作或背书；相关名称与商标归各自权利人所有。
