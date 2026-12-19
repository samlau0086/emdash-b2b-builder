# 来源与核实记录

调研日期：2026-12-19。以下链接用于重新核实，不代表所有组合已做运行测试。

- [b2b-fast-builder](https://github.com/jackzhang1314/b2b-fast-builder)：参考静态 HTML、采购意图、样板先行和询盘先存档思路；其默认技术栈无 CMS，不能直接当作 EmDash starter。此次没有复制其实现或素材。
- [EmDash 官方源码](https://github.com/emdash-cms/emdash)：此次 npm 查询 `emdash` 为 1.8.0；源码检查 revision 为 `a68bd2d98ba9ec2c597248273a2455d009c979b1`。实际项目仍应锁定并验证兼容依赖。
- [Astro 静态渲染](https://docs.astro.build/en/guides/on-demand-rendering/) 与 [路由](https://docs.astro.build/en/guides/routing/)：公开应用单独 SSG；EmDash live collection 不能直接视为构建期数据。
- [Cloudflare Pages](https://developers.cloudflare.com/pages/)、[Workers](https://developers.cloudflare.com/workers/)、[D1](https://developers.cloudflare.com/d1/) 和 [R2](https://developers.cloudflare.com/r2/)：默认部署目标；核实静态部署、绑定、权限和限制，不使用全站 Worker 代理实现“静态”。
- [Tailwind Astro 安装](https://tailwindcss.com/docs/installation/framework-guides/astro)：以实际版本配置，保留项目已有有效依赖。
- [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill)：官方入口安装名为 `design-taste-frontend`；此次远端入口为 2.6，本机已有版本为 2.5.1。因此执行时必须读取实际版本，不能固定混用工作流。
- [Turnstile 服务端校验](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/) 和 [Resend 幂等请求](https://resend.com/docs/dashboard/emails/idempotency-keys)：实现询盘时核实当前参数。

## analytics-consent

用户提供的 [Moorage 官方页面](https://moorage.dev/plugins/analytics) 和 [插件源码及 README](https://github.com/moorage-dev/moorage/tree/main/packages/plugin-analytics) 确认：包名为 `@moorage/plugin-analytics`，通过 `analyticsPlugin()` 注册，插件 ID 为 `analytics-consent`。2026-12-19 查询 npm 版本为 0.4.5，peer dependency 为 Astro >=6、EmDash >=1.2。实际项目需锁定并复核兼容版本。

官方 README 描述了 `EmDashHead` 注入、同意记录和多语言等接口依赖。当前尚未验证该插件与本技能的独立静态前台、无访客 CMS 请求和最小 16px 字号能同时成立；实现时必须逐项测试，不能把插件来源已确认当成适配已完成。
