# Skills 与受管工作

RSP 4.0 定义七项与宿主无关的默认 Skill，整套安装、按需加载。每项 Skill 有明确的权限边界；普通会话工作不必制造 Change。行为证据始终限于实际被测源码和场景。

| Skill | 职责 |
|---|---|
| `rsp` | 选择当前分支；让普通已授权工作完成检查和必要写回，符合条件时才协调。 |
| `rsp-shape` | 回答有界只读设计问题，或在规划获授权时塑造可执行 Change／浅层 Group。 |
| `rsp-implement` | 按需只读诊断；实现已授权修正，在有理由时测试先行，按固定发现修正并作最新检查。 |
| `rsp-doc` | 面向明确读者和结果，编写仓库文档、Skill 与发布说明。 |
| `rsp-verify` | 针对已选 WorkOwner 声明的证据边界执行一次有界、只读验证。 |
| `rsp-review` | 对固定的代码、文档或混合比较范围做只读审查，包括发布文档。 |
| `rsp-commit` | 只读检查交付就绪情况，或创建一个已授权、范围精确的本地提交。 |

结构审查已并入 `rsp-review` 的条件方法：在明确的仓库或子目录范围内发现有证据的结构风险，无需 diff；普通评审不自动扩大为结构审计，报告不授予设计或实现权限。

`rsp-doc` 随核心套件整套安装，可以直接调用。README、CONTEXT、Spec、Change 与指南按产物类型加载方法；Skill 新建或修订使用 Skill 分支；changelog、release notes、迁移指引及已授权的文档对账使用发布说明分支。Review 仅在评审范围包含发布文档时加载发布检查。两者不控制发布，也不据此宣称发布就绪。不需要整份记录对账的局部措辞修正和机械状态／证据回填仍直接完成；整份 Change 收敛在 Doc 可用时使用产物方法，即使最终只改几行，已收敛的文本也无需重写。维护者专用 `author-rsp-skills` 仅叠加本仓库的 Change、溯源与验证要求。

## 固定版本与 Skills-only 迁移

对于普通消费项目，RSP 4.0 在 .rsp/version 中记录精确 CLI。init 创建项目文件并安装七个核心 Skill；普通命令沿用该版本，只有获授权升级才主动选择另一个精确目标。源码身份不能仅凭版本元数据确认，旧 CLI 也不会被补上版本守卫。

从 3.3 升级前，先保存受管资产中的定制内容，将整个旧 manage 映射替换为明确选择的 workflow 策略。先用目标 CLI 的 config --json 验证，再执行 update；update 不转换配置。策略见[配置参考](../reference/configuration.md#workflow-策略)，命令顺序、移除的接口、成功检查和恢复边界见 [4.0 迁移指南](https://github.com/oevery/rsp/blob/v4.0.0/docs/migrations/pinned-skills.md)。

RSP 开发仓库通过内容为 `.` 的 `.rsp/source` 显式选择自身源码，不使用版本 pin。先运行 `mise exec -- pnpm run build`，再从该 checkout 根目录运行 `mise exec -- node dist/cli.mjs <command>`。即使版本字符串相同，也不能替换为其他 checkout 或注册表 CLI。init/update 保持这一选择，不创建 `.rsp/version`；doctor 报告源码模式。冲突、格式错误或符号链接标记会被拒绝，普通消费项目不会被自动识别为源码模式。候选身份包含 commit、未提交差异和构建输入；源码模式本身不证明构建产物已更新。

先保存受管资产中需要的本地修改，再运行目标 CLI 的 `update`。可用 `update --dry-run` 只读预览。更新会刷新受管项目文件，清理退役 Rules 与已知退役 Skill。其他操作取决于 Skill 的归属：

- **核心 Skill** 由 CLI 整套安装、统一更新。
- **可选 Skill** 随包提供，项目自行决定是否复制、何时更新。
- **项目自建 Skill** 由项目维护，命名应避开核心、可选和退役 Skill。

`doctor` 与 `skills list` 均只读。`doctor` 报告版本、核心 Skill 差异和已知退役名称。`skills list` 还会比较可选副本。仅 `doctor --check-updates` 联网检查稳定元数据，超时两秒。提示不授予升级权限。缺少必需 Skill 时停止依赖工作，不读取后备协议，也不隐式安装。

## 可选界面设计

`DESIGN.md` 在页面和会话之间传递已确认的设计决策。`rsp-design` 提供建立、应用和审查这些决策的方法。它内置 Google 格式的离线参考，没有核心套件或现成基准也能使用。

通常将 `DESIGN.md` 放在产品根目录，与该范围的 `AGENTS.md` 同级。产品行为写在 Spec，复用实现留在主题和组件中。

| 场景 | 如何处理设计基准 |
|---|---|
| 从零建立 | 从多份设计稿和现有界面提炼共性，请负责人确认冲突项。只有明确要求建立基准时才创建 `DESIGN.md`。 |
| 普通页面开发 | 遵循适用基准，复用当前主题的语义角色。无需显式调用 Skill，不回写基准。没有基准时沿用已有模式。 |
| 审计设计漂移 | 对照基准检查实际使用处和例外，只报告证据与建议，不改文件。 |
| 设计演进 | 获准调整主题不等于获准修改基准。只有明确要求时才修订、移动或退役基准。 |
| 说明例外 | 在相关实现附近说明已确认的差异，不把 `DESIGN.md` 写成页面清单。 |

在相关代码前用 `@design-exception <aspect>: <reason>` 说明局部例外。仅当约束覆盖整个文件时，才在文件头使用 `@design-exception-file <aspect>: <reason>`。例如 `@design-exception color: 印刷预览必须保留供应商指定的油墨颜色。` 标记只解释这一维度，不代表批准或免检。

接入 `rsp-design`：

1. 使用 RSP 的项目先确认 `rsp skills list --json` 将 `rsp-design` 列为 `kind: optional`。旧 CLI 执行 `init` 或 `update` 时可能**删除同名目录**，仍使用这类 CLI 时不要把新 Skill 放到该位置。
2. 经授权后，将所选包或源码中的整个 `skills/rsp-design/` 复制到项目尚不存在的 `.agents/skills/rsp-design/`。不用 RSP 时可使用宿主的 Skill 目录。已有同名内容时先检查：旧工程设计职责已转入 `rsp-shape`，保留本地工作，不要混装两代文件。
3. RSP 项目中，`unchanged` 表示副本一致；未启用时 `missing` 正常；`divergent` 需要自行核对。`init`、`update` 不接管副本，`doctor` 不要求安装。

## 旧 Skill 名称迁移

update 移除明确识别的退役名称：rsp-address-review、rsp-codebase-audit、rsp-structural-audit、rsp-diagnose、rsp-manage、rsp-release-docs、rsp-resolve-findings 和 rsp-tdd。工程设计归 Shape，诊断、测试先行和修正归 Implement，协调归 Core，写作归 Doc，审查归 Review。这些映射不授予修改未知自定义 Skills 的权限。

update 保留退役 Rules 目录及未知内容，空目录不影响诊断。若 Doctor 报告 .rsp/rules/ 中存在不支持的条目，先审阅并迁移其中的说明，再运行 Doctor。仅在目录为空时可用 rmdir .rsp/rules 移除。

update 只替换或删除包自有资产，不改写 config，也不修复用户知识与工作目录；缺失配置使用读取时默认值。AGENTS 只更新受管块，版本最后写入。维护仓库中指向包源码的规范链接保留，其他受管路径的异常符号链接会被拒绝。

失败立即停止，不进行整次升级回滚，也不生成恢复副本。已完成的替换和删除保留；排除原因后，用同一个精确目标 CLI 重跑。失败的全新初始化也可以重跑 init，不覆盖已有用户文件。没有恢复命令、任意降级或崩溃恢复保证；接入期间避免并发编辑。重复 init 不采用不同的已固定版本。

安装方式、运行时角色和调用方式彼此独立：

| Skills | 分发方式 | 运行时角色 | 调用方式 |
|---|---|---|---|
| `rsp` | 默认 | Core | 直接作为项目入口 |
| `rsp-shape` | 默认 | Shape | 由 Core 路由，或显式请求塑形 |
| Implement、Verify 与 Review | 默认 | Discipline | 由 Core 路由为专门能力，或接受边界明确的显式请求 |
| `rsp-commit` | 默认 | 本地交付 Discipline | 精确边界显式授权；合格协调收尾还须通过自身门禁 |
| `rsp` 的按需协调 | Core 内部 | 协调分支 | 仅在有效项目策略下存在真实协调义务时选择 |
| `rsp-doc` | 默认 | 写作 Discipline | 仓库文档、Skill 或发布说明写作 |
| `rsp-design` | 可选，项目自行管理 | 产品界面设计 | 按需直接用于界面设计、主题适配与审查 |

“默认”表示属于 4.0 套件，不表示自动调用。Skill 边界不等于 worker 边界。Core 通过资格判断后才可按需组合有界 worker；进入协调分支本身不代表委派。核心 Skills 整套安装、按需调用；工作身份定义从 Core 的共享资源读取，缺失时报告安装不完整。

任务切换职责时，Core 根据当前所需结果与权限选择能力，而不是沿用上一个 Skill 或按修改行数判断；只加载上下文中尚未适用的入口与方法。Shape 负责决策澄清和规划产物，不自行批准实质选择或新增公共要求；Doc 编写已确定事实并收敛最终工作记录。职责切换不授予新权限，也不要求增加 worker、重复检查或再次请求用户继续。

## 按证据组合套件

- Shape 可只读回答一个有界设计问题，无需制造 WorkRef 或计划。获授权的规划可以创建或修订 Change／有依据的浅层 Group；跟踪工作中的建议保留既有归属，未经授权不修改它。
- Implement 在修正不明失败前先调查原因；纯诊断保持只读，无需制造 owner。已授权的修正从已确认原因出发，在同一权限和范围内继续；仅在显式要求或具体风险支持时先运行 RED。
- Implement 对固定发现逐条给出接受、拒绝或需澄清的处置，在权限内修正已接受项并执行受影响检查。只有请求或要求复审时，Core 才协调单独的只读判断；单纯修复请求返回修正结果，不新增审查义务，也不自行宣称 review-clean。
- Verify 在需要时执行已声明的只读证据边界，普通 Implement 检查不必转 Verify。Change 使用 WorkRef 与 `Verify` 边界；Group 使用 Brief 中命名的 `Integration:` 条件。临时边界必须在 Group closeout 前写回；要求独立验收时需要宿主证明不同 worker。
- 发布说明写作使用 Doc，发布文档评审使用 Review；两者只加载适用的方法，保留证据与迁移边界，不因此获得发布权限。
- 没有选定 WorkOwner 的发布检查由 Core 按项目声明的检查处理，不制造 Change，也不把无 owner 请求交给 Verify。需要精确候选、检查所需的范围及实际副作用权限；缺少前提时停止相关检查。必需独立验收与 Git／发布权限仍然独立。
- Doc 与 Review 使用已采纳的写作质量契约：事实有据、信息结构清楚、步骤面向结果、表达简练、符号含义稳定、修订不丢语义。Skill 表格仅用于有重复收益的短固定映射；人类文档按比较或查询任务使用表格。已约定的表达要求属于可审查契约，不是个人口味。
- Doc 负责写作与自检，正式 Review 保持只读。Review 在固定内容范围内，用 Code 检查行为与工具语义，用 Document 检查解释与使用指导。完整 Skill 指令通常需要两者；注释与嵌入示例按实际职责接受相称检查，不按扩展名分类。仅作为权威或证据的读取不扩大被审范围。Review 不授予修复权限，原请求已授权的修正可以继续。静态检查不证明实时行为或独立验收。
- 执行位置选择和跨分支集成由宿主、用户与 Git 负责。Core 的按需协调分支只在实际观察到的 checkout 或环境中工作；不存在负责选择或回迁执行环境的规范 Skill。
- Commit 只负责当前 checkout 中一个边界精确的本地提交，不吸收 cherry-pick、cleanup 或跨分支集成。
- 任何 Skill 都不推断提交、推送、发布、部署、批准或人工验收权限。

## 控制结果

Core 从意图、权限、现有归属和 checkout 证据选择分支，然后只加载相应方法。普通单 owner 工作在同一次授权请求中完成必需及相称检查与必要写回，不要求再次说 `continue`；简单会话任务无需制造 Change，也不因此获得归档或提交权限。

归属能力在目标、范围、权限、权威基线与证据要求不变时选择允许的方法。CLI 和脚本提供确定性诊断与观察，不提供语义批准。方法切换不能免除明确命名的强制命令、必需独立 worker 或受保护的 RSP 操作；副作用检查、恢复与停止条件见[验证与审查](./daily-workflow.md#验证与审查)。职责完成、边界变化、真实跨职责独立验收或无法在范围内解决的 blocker 才返回 Core；返回本身不要求用户再次发话。不持久化 route、controller 状态或第二本台账。

工作归属、决策归属、临时交接、执行不确定性与验收是不同概念。`WorkOwner` 表示选定的 Change 或浅层 Group，`DecisionOwner` 表示必须作出实质决策的人或权限来源，`NextOwner` 表示下一个控制或执行能力。每次停止都必须说明下一位 owner、所需输入，以及工作应经 Shape 或 Core 返回，还是等待新的证据、环境、验证或能力。必需 worker 未实际创建、没有 worker-authored result，或在要求时没有 Host attribution 时，只能视为能力不可用，绝不能视为成功完成。

三个容易混淆的门槛彼此独立：

- 实现验证（implementation verification）为当前结果提供适用证据；复用仍适用的通过结果，只运行缺失、失败或已失效的检查。显式重跑要求与必需独立执行仍然有效。
- 固定范围变更审查（fixed-scope change review）是 Review 拥有的只读比较；仅在用户显式请求、项目权限或风险要求，或所选验收明确要求 时才是必需项，不会自动施加给每个 tiny direct 操作。
- 持久化写回判断（durable writeback decision）在归档前必做，并独立判断是否要把稳定现状或长期理由更新到 Spec、范围明确的指令或 Decision Record；它不能替代固定范围变更审查。

这些结果只存在于当前响应与宿主执行上下文中。Change 和 Group 仍是持久归属者，其生命周期仍只有 `open` 或 `archived`。

## 受管自动化

Core 直接选择能力。Direct 是无需持久跟踪的明确任务；Change 保留一个可恢复的验收／交付边界；Group 协调具有依赖或集成义务、可独立验收的子 Change。复杂度与代理数量不单独决定 Group。

自动代理默认关闭，明确的代理义务仍须满足；启用 auto 后，由用户或主代理在宿主资源限制内决定数量。主代理负责依赖、资源和结果验收，执行代理默认不递归派发。只有实际义务需要时才增加独立 Review／Verify，不按任务或代理数量分配。

没有交付请求的普通完成与明确的检查点提交保持工作打开。确定最终交付，或跟踪工作请求提交且 Tasks 已完成时，按 ask／auto／manual 决定关闭，即使检查缺失或失败；已有适用的明确选择则复用，与 Git 权限分开。任务完成不等于可以归档。必要知识回流先于 Change 最终整理，两者可以一次完成。复用适用的测试与审查，只补缺失或失效证据；独立审查不等于独立重跑每项测试。

见[工作流配置与旧配置显式迁移](../reference/configuration.md#workflow-策略)。配置不授予 commit、push 或发布权限。Core 准备精确边界，Commit 负责授权范围内的暂存和一次本地提交。归档／提交失败按实际效果报告，不自动 reopen 或改写历史。
