# Osynicite

Osynicite 是一个以 Rust 为主的开源组织，维护一组围绕 osu! 的工具：读写本地谱面数据、访问 osu! API，以及把 MIDI 与游戏手柄输入映射为键盘操作。多数组件同时提供库与命令行程序，部分提供 WebAssembly 绑定。

## 项目

### 谱面数据

- [osynic_osudb](https://github.com/Osynicite/osynic_osudb) - 解析和写入 osu! 本地数据库与回放文件，提供只读 WebAssembly 绑定。
- [osynic_serializer](https://github.com/Osynicite/osynic_serializer) - 将本地谱面数据导出为 songs 或 sets JSON，并可按已有列表计算差集。
- [osynic_downloader](https://github.com/Osynicite/osynic_downloader) - 基于 [vielpork](https://github.com/islatri/vielpork) 的多源并发谱面下载库与 TUI，可读取 osynic_serializer 生成的 JSON。

### osu! API

- [osynic_osuapi](https://github.com/Osynicite/osynic_osuapi) - Rust 编写的 osu! API v1 / v2 客户端，覆盖 V1 与大部分 V2 接口，支持 native 和 WASM 环境。

### 输入映射

- [osynic_midi](https://github.com/Osynicite/osynic_midi) - 将 MIDI 设备输入映射为键盘按键，提供库与 CLI。
- [osynic_pad](https://github.com/Osynicite/osynic_pad) - 将游戏手柄输入映射为键盘按键，支持可配置的多套映射。

## 参与

项目正在恢复维护。各仓库的完成度、兼容范围与发布状态，以其 README、CHANGELOG 和 Releases 为准。

- 使用问题与想法：[GitHub Discussions](https://github.com/orgs/Osynicite/discussions)
- 社区交流：[Discord](https://discord.gg/DRnZSES3BC)
- 缺陷与功能请求：请到对应项目仓库的 Issues 提交。
- 安全漏洞：请勿公开提交，按 [SECURITY.md](https://github.com/Osynicite/.github/blob/main/SECURITY.md) 私下报告。

贡献前请阅读 [CONTRIBUTING.md](https://github.com/Osynicite/.github/blob/main/CONTRIBUTING.md)，参与社区时请遵守 [CODE_OF_CONDUCT.md](https://github.com/Osynicite/.github/blob/main/CODE_OF_CONDUCT.md)。

---

Osynicite Team
