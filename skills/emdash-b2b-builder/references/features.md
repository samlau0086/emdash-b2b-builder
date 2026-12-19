# 设计、内容、询盘与统计

## 内容与买家任务

围绕采购意图规划首页、分类、产品详情、应用、文章、关于、联系、隐私与感谢页；语言/国家站按实际需求扩展，不能批量复制低价值页面。产品模型按业务保留型号、规格、材质、选型、应用、包装/交付、关联产品和 SEO。交期、认证、产能等必须来自真实资料。

分类、内容、菜单和语言关系在 CMS 维护；前台快照是已发布内容的构建输入，不是第二套人工编辑真源。保留稳定内容 ID，将 slug 与数据库 ID 分开处理。询盘和账号永远不属于公开内容集合。

## Taste Skill 与最小字号

设计必须来自 [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) 的 `design-taste-frontend`：

1. 检查本地安装来源和版本；可使用官方 README 的 `npx skills add Leonxlnx/taste-skill --skill design-taste-frontend`，先核实当前安装参数。不要把本机绝对路径写成新技能的依赖。
2. 完整读取安装版本的入口及其要求的参考，按该版本生成设计方向、素材和浏览器检查。2.5 kit 与 2.6 的工作流不同，不混用脚本参数。
3. 将设计落实为 Astro 组件和 Tailwind 语义 token；不因设计技能换框架、改成 SPA 或引入无必要 React hydration。
4. 优先真实产品/工厂/应用图；有授权的预览素材须在交付记录注明并在正式上线前替换。先审首页、分类、详情在桌面与手机的实际构建结果。

所有页面遵守最小字号 16px。Tailwind v4 可在主样式建立：

```css
@import "tailwindcss";
@theme {
  --text-xs: 1rem;
  --text-sm: 1rem;
}
html { font-size: 16px; }
body { font-size: 1rem; }
button, input, select, textarea { font: inherit; }
small { font-size: 1rem; }
```

这只是起点，不能代替测试。不要使用负缩放、`zoom`、小于 1rem 的 arbitrary size 或在媒体查询缩小根字号。组件 scoped CSS、富文本、placeholder、伪元素、SVG 文字及插件横幅也要检查。不要修改第三方源码来消除检查；使用正式主题接口覆盖，不能覆盖则报告限制。EmDash 原生后台在已登录测试环境单独验证，避免不受支持的后台 CSS 注入。

## 可靠询盘

前台表单的 HTML 随页面生成。提交到独立服务，默认 Turnstile 服务端校验、D1 持久化、Resend 通知；无 JS 时可使用服务端 303 到静态感谢页，JS 增强处理字段错误与保留输入。第三方服务缺凭据时可完成本地替身测试，但不能把模拟成功部署生产。

接收服务验证方法、Content-Type、请求大小、字段、Origin/允许来源和速率；CORS 不是反垃圾验证。跨域预检仅允许所需方法/头。校验 Turnstile 的有效性、预期 hostname/action；密钥只在服务端。禁止把用户输入直接作为邮件头或未转义 HTML。

使用稳定 `submission_key` 和数据库唯一约束确保重试不重复入库；数据库提交成功后才返回成功/跳转。邮件使用询盘 ID 的幂等键；通知失败仍保留询盘并记录待补发，不能让客户因邮件失败重复提交。实现可观察的失败查询、补发与重试上限。

最小字段为 `id`、`submission_key`、`created_at`、联系人、邮箱、公司、需求、来源路由、必要 UTM、`inquiry_status`、`email_status`、`retry_count`、`last_error`。按业务增加电话和国家，不无条件收集多余个人资料。配置保留/删除方式和受控查询权限。

`/thank-you/` 构建为静态 HTML，设置 noindex 且不进 sitemap。数据库失败不跳转；成功后只向前台返回非个人信息标识。转化仅在真实成功响应后发出，以该标识在当前浏览器去重；直接打开感谢页、刷新或邮件重试不重复上报。客户端去重不等于服务端可验证转化，不能夸大防伪能力。不向 GA/GTM 发姓名、邮箱、电话或需求正文。

## analytics-consent 默认启用

插件来自 [Moorage Analytics & Cookies](https://moorage.dev/plugins/analytics)，npm 包为 `@moorage/plugin-analytics`，插件 ID 为 `analytics-consent`。这是代码中注册的原生插件，不通过 EmDash 插件 registry 安装。按项目包管理器安装，npm 命令为：

```sh
npm install @moorage/plugin-analytics
```

在 CMS 的 `astro.config.mjs` 中导入 `analyticsPlugin` 并加入 `emdash({ plugins: [analyticsPlugin()] })`，保留现有配置和其他插件。所查版本 0.4.5 的 peer dependency 为 Astro >=6、EmDash >=1.2；实施时检查项目锁定版本与当前插件文档。后台 **Marketing → Analytics & Cookies** 管理工具 ID 与同意选项。

- 官方动态主题通过 `createPublicPageContext` 和 `<EmDashHead page={page} />` 在 head 注入脚本；独立静态前台不会自动执行该 hook。插件的部分语言文案、地理判断和同意记录使用 `/_emdash/api/plugins/analytics-consent/` 路由，iframe/embed 的拦截也依赖插件渲染器。插件自带的询盘转化不等于自定义独立询盘表单自动接入。
- 实现并测试版本明确的构建适配：将允许公开的插件配置和插件生成的前台脚本按受支持的方法纳入每个静态页面；导出时不得包含秘密或用户数据。静态部署须处理语言、同意记录和媒体拦截的依赖，不能简单复制脚本并宣称完整可用。验证静态前台、后台域名分离时的 origin、Cookie、路由与 CORS。
- 本项目默认要求公开访客不请求 CMS 或其他自有动态接口；插件原生同意记录/地理/语言接口与此边界可能冲突。选择并验证不触发这些请求的适配方案；若无法保留所需功能，明确阻塞并报告不可用功能，不能偷偷放通 Worker、删除同意记录后声称完整支持，或声称已验证。构建检查器会将这些 API 引用判为失败；不得为绕过检查掩盖引用。
- 插件默认只对部分地区询问，其他地区可能直接加载；默认将后台 Banner 的询问范围设为**所有访客**，配置 GTM 等待同意，确保未同意不加载 GA/GTM、不发统计 ping。拒绝保持拒绝，可重新打开设置并撤回。若业务明确选择其他 Consent Mode 策略，单独记录并测试，不能称为零请求。
- 插件横幅在 shadow root 中，主题通用 CSS 不能保证覆盖内部字号。验证所有状态及其浮动 Cookies 按钮的实际字号；若小于 16px，优先确认官方受支持的设置或升级后修复，否则明确标为字号验收阻塞，不声称符合要求。
- GA 直接安装和 GTM 转发 GA 默认二选一，防止重复 page_view / conversion；GTM 容器里的标签也必须遵守同意状态。不要为绕过同意增加 `noscript` 跟踪 iframe。
- 在所有公开模板检查同意状态、撤回、跨页持久化、存储不可用和重复加载。统计配置变更触发重建；访客不向 CMS 拉配置，不经后台代理统计。

记录“已安装”“静态适配已通过”“生产 ID 已配置”“实际事件已验证”四个独立状态。不能把其中一个当成全部完成。
