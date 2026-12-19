# EmDash B2B 静态建站 Skill

本仓库提供 [`emdash-b2b-builder`](skills/emdash-b2b-builder/SKILL.md)，用于指导 Agent 使用 **EmDash CMS + Astro + Tailwind CSS** 构建外贸询盘网站。这是技能包，不是已部署的网站或完整 starter。

公开页面在构建时生成完整 HTML，由静态托管直接返回；EmDash 后台独立动态运行。后台发布触发静态重建，失败时保留上一版本。设计必须使用 [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) 的 `design-taste-frontend`，所有项目可控的可见文字至少 16px。

默认以 Cloudflare 为最终部署目标：Pages 托管静态前台，Workers 运行 CMS、授权编辑预览和询盘服务，D1 存储数据，R2 管理 CMS 媒体。开发阶段按这一目标配置适配器和本地绑定；用户明确要求自有服务器时，改用服务器兼容的运行时、数据库及媒体存储。

页面组件须支持 EmDash 可视化编辑。管理员登录后从后台进入对应页面的受保护动态编辑预览，在共享的页面布局中编辑 CMS 内容；公开域名仍返回静态 HTML。支持哪些字段直接内联编辑，须按项目使用的 EmDash 版本逐项验证；其余字段提供准确的后台编辑入口或列出限制。

## 使用

将完整 `skills/emdash-b2b-builder` 目录复制到 Agent 的技能目录，例如 `~/.codex/skills/emdash-b2b-builder`，保留全部 references、scripts 和 agents 文件。此工作区中的源码是维护真源。

```text
使用 $emdash-b2b-builder 构建外贸询盘网站。
产品：[产品与真实资料]
目标买家、国家与语言：[填写]
参考网站与素材：[链接或文件]
采用 EmDash 后台、Astro 静态前台和 Tailwind CSS。
先完成首页、分类、详情样板，再扩展与验证询盘。
```

技能依赖 Taste Skill 做设计；Agent 会读取当前安装版本的说明。项目运行、CMS 和部署依赖在具体建站时根据兼容版本安装，本仓库本身无需 npm 安装。

## 动态边界

| 操作 | 处理 |
| --- | --- |
| 公开页面、媒体、404，包括管理员访问公开页 | 静态 HTML / 资源 |
| CMS 登录、认证、后台 API、私有预览 | 动态 CMS |
| 管理员前台可视化编辑 | 登录后访问 CMS 域名下的动态编辑预览 |
| 发布重建、后台维护 | 按需后台作业 |
| 询盘提交 | 独立接收 Worker，或用户指定外部表单服务 |
| GA / GTM | 同意后从浏览器加载 |

“只有管理员登录时动态”落实为后台动态、前台静态。登录本身必须动态验证，匿名询盘持久化也需要接收服务，不能宣称所有匿名操作零计算。若禁止匿名 Worker，须改接经过验证的外部表单服务。

若网站启用询盘功能，必须同时提供 EmDash 后台的“询盘管理”导航项、列表和详情界面，支持搜索/筛选、处理状态更新、通知失败查看及受控补发。后台通过服务端鉴权访问与提交服务一致的询盘数据；采用外部表单服务时也须接入 EmDash 管理界面。只有前台表单、邮件通知或外部服务后台不算完成。具体要求见 [询盘管理后台](skills/emdash-b2b-builder/references/features.md#询盘管理后台)，验收包含导航可达、提交可查、状态持久化和越权拒绝。这些是技能对生成项目的要求，本仓库不含已实现的后台页面。

默认安装 [Moorage Analytics & Cookies](https://moorage.dev/plugins/analytics)，包名为 `@moorage/plugin-analytics`，插件 ID 为 `analytics-consent`。在 CMS 中通过 `analyticsPlugin()` 注册，并将其公开设置适配到静态前台。插件依赖动态页面注入和部分 CMS 接口；独立静态前台的兼容性、无访客 CMS 请求及横幅最小 16px 字号仍须在具体项目中验证。

## 文件

- [技能入口](skills/emdash-b2b-builder/SKILL.md)：适用范围与工作流程。
- [架构与发布](skills/emdash-b2b-builder/references/architecture.md)：CMS/静态分离、内容快照与发布一致性。
- [设计与功能](skills/emdash-b2b-builder/references/features.md)：Taste Skill、16px、询盘与统计。
- [验证与交接](skills/emdash-b2b-builder/references/verification.md)：路由清单和验收矩阵。
- [来源记录](skills/emdash-b2b-builder/references/sources.md)：参考项目、官方文档和未验证事项。
- `scripts/validate_static.py`：使用 Python 标准库检查静态产物；不代替浏览器或生产部署测试。

## 验证技能包

```sh
python skills/emdash-b2b-builder/scripts/test_validate_static.py
python ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/emdash-b2b-builder
```

生成的网站应另外执行类型、构建、逐路由静态 HTML、浏览器字号与交互、询盘失败恢复、统计同意和真实托管路由测试。本仓库未创建云资源、发送邮件或部署生产网站。

参考 [jackzhang1314/b2b-fast-builder](https://github.com/jackzhang1314/b2b-fast-builder) 的工作流思路，使用独立编写的 EmDash 静态架构说明与检查器；未引入其代码和素材。
