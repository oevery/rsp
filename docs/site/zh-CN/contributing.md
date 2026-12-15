# 维护指南

通过 `mise exec --` 运行仓库命令。[测试指南](https://github.com/oevery/rsp/blob/main/tests/README.md)负责工具准备、离线缓存，以及代码、安装包和 Skill 验证。安装与发布使用 `package.json` 中的身份；维护工具不会改变消费者的 Node.js 要求。

## 检查与工作流入口

`.github/xova.json` 统一声明 RSP 检查、安装和 Cloudflare 设置。两个工作流入口和 `.release-it.json` 预设都要固定到同一个 Xova Actions 完整提交 SHA，选用前先确认该提交的远端 CI 已通过。

| 入口 | 触发方式 | 行为 |
| --- | --- | --- |
| CI（`ci.yml`） | 推送到 `main`、拉取请求或手动运行 | 共享 `ci.yml` 先检查源码，再检查、构建并上传文档站。改动仅涉及 `docs.paths` 时，源码检查精简为 doctor、lint 和工作流测试。CI 不发布、不部署。 |
| Publish（`publish.yml`） | 推送 `v*` 标签 | 共享 `tag.yml` 先验证最终提交并构建文档站，再发布 npm、创建 GitHub Release，最后部署符合条件的稳定版文档。 |

`release:check` 构建 CLI，检查类型和 lint，运行代码与安装包测试，校验原生任务 schema，扫描 Skill 安全并检查文档。Schema 校验离线执行，不启动容器、智能体或评判模型。CI 通过 `RSP_INSTALL_ALLOW_NETWORK=1` 明确允许临时 npm 消费项目联网安装；本地检查默认使用离线缓存。这个开关不授予模型执行或发布权限。

`setup.cache` 用 `pnpm-lock.yaml` 区分 pnpm 和 npm 的下载缓存，用 `tests/skills/uv.lock` 区分 uv 缓存。`artifact.cache` 只缓存 pnpm。即使命中缓存，也要按锁文件安装依赖并执行检查。

安装锁定依赖后，可运行以下本地检查：

```sh
mise exec -- pnpm release:check
mise exec -- pnpm docs:build
mise exec -- pnpm test:pack
```

`test:pack` 需要已构建的 CLI 产物。未提供 `TARBALL` 时用 npm 打包一次；提供绝对路径 `TARBALL` 时直接消费该归档，检查分发文件、安装后 CLI 行为、Skill 资源、定制内容保护和项目更新，不重新打包候选。修改锁文件后，还应在全新检出中验证冻结安装与检查；已有 `node_modules` 可能掩盖不完整的依赖图。

子进程超时或被信号终止时，安装包校验必须失败；即使命令本来应当拒绝无效输入，也不能将这种异常当作正常拒绝。

## 最终候选与发布

### 原生 release-it 入口

`.release-it.json` 是唯一的本地发布配置。`package.json` 锁定 release-it 和官方
Conventional Changelog 插件的版本，两者负责更新选定版本和 `CHANGELOG.md`。
维护工具需要 Node ^22.22.2、^24.15.0 或 >=26；已发布 CLI 的 Node 要求不变。

`CHANGELOG.md` 是唯一的版本记录来源，文档站的[变更日志页](./changelog.md)
直接引用这份文件。标签工作流要求目标版本有且仅有一个非空章节，并用它生成
GitHub Release。升级步骤、兼容性和验证限制由迁移指南承载；
审阅自动生成的破坏性变更说明时，核对它们与迁移指南一致。

先提交已审阅的源码、发布工具和迁移指南，包版本与下一个 CHANGELOG 条目
留给 release-it 更新。然后从配置了 upstream 的干净 `main` 预览目标版本：

将 `<version>` 替换为明确选定的目标版本，例如 `4.0.0`。

```sh
RSP_RELEASE_VERSION='<version>'
mise exec -- pnpm release "$RSP_RELEASE_VERSION" --ci --dry-run
```

仅在明确获得提交、标签、推送和发布授权后，才去掉 `--dry-run`。
本地 release-it 更新包版本与 CHANGELOG，提交改动、创建标签并推送。
**推送标签即触发 Publish**，不要在本地创建 GitHub Release。
共享预设需要 Git 推送权限，不需要本地 GitHub API 令牌。

生成新条目时保留已有历史记录。dry-run 跳过写操作及普通 hooks，
只是预览，不是测试证据。

运行 release-it 前，先准备必要的迁移材料。在隔离候选中验证目标版本，不提前提交自动生成的发布改动。候选可以包含必要的代码和文档，不要求只改版本。普通 CI 优化、发布提交标题或父提交 CI 成功，都不能免除最终候选的产品检查。

在隔离 checkout 中，用已填充的 pnpm store 执行
`mise exec -- pnpm install --offline --frozen-lockfile`，建立该 checkout 自己的依赖目录。
复用下载缓存，不将 `node_modules` 软链接到其他 checkout。若 store 不完整，
报告缺失缓存，仅在获得网络安装授权后补齐。

### 标签工作流

Publish 只复用标签 SHA 和项目配置都匹配的完整成功 CI。缺少证据、只有纯文档精简结果或查询遇到可恢复故障时，重新执行完整检查。查询输入无效则阻止发布。验证通过后，工作流从同一提交构建并上传静态文档站。

发布器核对标签、仓库、包版本和变更日志，运行 `pnpm build`，关闭 npm 生命周期脚本后打包，通过 `TARBALL` 将归档绝对路径交给 `pnpm test:pack`。再次核对源码和摘要后，发布同一份归档。npm 成功后才创建 GitHub Release。

npm Trusted Publishing 需要配置仓库 `oevery/rsp`、工作流 `publish.yml` 和环境 `npm-publish`；`package.json.repository` 必须与该身份一致。为 `npm-publish` 和 `docs-production` 环境配置适当的审批及 `v*` 标签限制。Cloudflare 部署需要 `CLOUDFLARE_API_TOKEN` 和 `CLOUDFLARE_ACCOUNT_ID`，可由文档环境提供，或由薄入口转发仓库 Secrets。代码和文档检查均不接收部署凭据或写权限。

`docs-production` 部署任务先判断 `latest-stable`，再部署本次运行已验证的文档产物。预发布版和已被取代的旧版本不会覆盖线上文档。`wrangler.jsonc` 指定 Worker 和资源目录。本地 `docs:deploy` 需要单独授权。

## npm 成功后的恢复

从 npm 任务摘要和 `publication-result.json` 核对版本、标签、来源 SHA 和 tarball SHA-256。若缺少回执或发布结果不确定，先查 npm 日志、注册表和 provenance。**不要为了修复后续步骤而重跑 npm 或整个工作流。**

- **npm 已发布，但回执上传失败**：此时 npm 任务可能标记为失败，后续 Release 和部署任务会被跳过。不要选择 **Re-run failed jobs**，否则会重跑 npm。核实已发布的包名、版本和标签指向的 SHA 后，经发布授权，只为已有标签手动补建缺失的 GitHub Release。正文取自该标签下 `CHANGELOG.md` 的对应版本章节，按版本设置预发布标记。已有 Release 与目标冲突时停下核实。若最新稳定版文档仍需部署，另行授权后从同一 SHA 单独部署文档。
- **GitHub Release 失败**：若 npm 任务已成功，在原标签运行中只重跑失败的 Release 任务。可以继续发布匹配的草稿；已有 Release 与目标冲突时停下核实。
- **仅部署失败**：已验证的文档产物仍可用时，在原标签运行中选择 **Re-run failed jobs**。重试仍受最新稳定版策略约束。
- **文档产物已过期**：核实稳定版标签和准确的 SHA。另行授权后，从该 SHA 在同一次运行中单独重建并部署文档，不触发 Publish。

本地检查与工具库 CI 只证明各自实际覆盖的边界。消费者仓库的托管 CI、npm OIDC、发布以及 Cloudflare 恢复部署，都需要各自的证据和授权。
