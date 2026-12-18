# Osynicite 组织配置

本仓库是 Osynicite 公开的 `.github` 仓库，集中维护 GitHub 会自动读取的默认社区健康文件、可复用 Actions，以及供 Rust 项目使用的 starter workflow。对外展示的组织主页位于 [`profile/README.md`](profile/README.md)。

## 仓库布局

| 路径 | 用途 | GitHub 如何使用 |
| --- | --- | --- |
| [`profile/README.md`](profile/README.md) | 组织主页与公开项目索引 | 自动展示在组织主页 |
| [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE) | Issue 表单与联系入口 | 作为未自定义模板仓库的默认值 |
| [`.github/pull_request_template.md`](.github/pull_request_template.md) | PR 模板 | 作为未自定义模板仓库的默认值 |
| [`.github/FUNDING.yml`](.github/FUNDING.yml) | 赞助配置 | 作为默认赞助按钮配置 |
| [`SECURITY.md`](SECURITY.md) | 漏洞报告流程 | 作为默认安全策略；私密报告需在目标仓库启用 |
| [`SUPPORT.md`](SUPPORT.md) | 求助渠道 | 作为默认支持说明 |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | 贡献流程与文档规范 | 作为默认贡献指南 |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | 社区行为准则 | 作为默认行为准则 |
| [`CODEOWNERS`](CODEOWNERS) | 本仓库的审核归属 | 仅作用于本仓库 |
| [`workflow-templates/`](workflow-templates) | Rust CI starter workflow | 在组织仓库的 Actions 页面手动选用 |
| [`actions/`](actions) | 可复用的 Rust composite Actions | 由其他仓库通过 `uses` 显式调用 |
| [`.github/workflows/validate.yml`](.github/workflows/validate.yml) | 本仓库的校验流水线 | 仅在本仓库运行 |
| [`docs/maintenance-plan.md`](docs/maintenance-plan.md) | 重启方案、审计基线与维护节奏 | 仅供维护者查阅 |
| [`scripts/validate.py`](scripts/validate.py) | 路径、YAML、JSON、本地链接与文本约定校验 | 本地和本仓库 CI 调用 |

GitHub 不会把 `.github` 仓库里的 CI 自动复制到其他仓库。starter workflow 需要项目维护者手动添加；可复用 Actions 需要项目显式引用；`workflow-templates/` 中的模板也不会自动运行。

## 可复用 Actions

| Action | 行为 |
| --- | --- |
| [`rust-setup`](actions/rust-setup/action.yml) | 安装指定 Rust 工具链、fmt 与 Clippy 组件，并启用 Cargo 缓存 |
| [`rust-lint`](actions/rust-lint/action.yml) | 运行 `cargo fmt --all -- --check` 与带 `-D warnings` 的 Clippy |
| [`rust-test`](actions/rust-test/action.yml) | 运行 `cargo test --all-targets --all-features` |
| [`rust-doc`](actions/rust-doc/action.yml) | 以 `RUSTDOCFLAGS=-D warnings` 构建文档 |
| [`rust-bench`](actions/rust-bench/action.yml) | 运行 `cargo bench --all-features`，不上传结果或改写仓库 |

在项目仓库中这样调用：

```yaml
- uses: actions/checkout@v7
- uses: Osynicite/.github/actions/rust-setup@main
- uses: Osynicite/.github/actions/rust-lint@main
- uses: Osynicite/.github/actions/rust-test@main
- uses: Osynicite/.github/actions/rust-doc@main
```

项目有自定义 MSRV 时，给 `rust-setup` 传入对应的 `toolchain`。基准测试若依赖 nightly 特性，也应将 `toolchain` 设为 `nightly`。覆盖率、发布和基准结果存储不属于通用 Action 的职责，应由项目按自身需要配置。

## 修改与验证

提交前在仓库根目录运行：

```sh
python -m pip install pyyaml
python scripts/validate.py
```

修改工作流或 Action 后，再运行 [actionlint](https://github.com/rhysd/actionlint)。校验脚本会检查 GitHub 实际读取的路径、YAML/JSON 语法、Markdown 本地链接、Issue 表单结构、starter workflow 元数据，以及是否重新出现占位符、失效路径或装饰性 emoji。

新增或调整项目时，请同时更新组织主页中的项目索引，并按 [`docs/maintenance-plan.md`](docs/maintenance-plan.md) 核对项目状态。翻译、性能数字和兼容性声明只有在有人持续维护且有可复现证据时才添加。

## 许可

本仓库的配置和文档以 [MIT License](LICENSE) 发布。
