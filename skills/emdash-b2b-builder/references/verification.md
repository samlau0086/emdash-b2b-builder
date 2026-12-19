# 验证与交接

## 静态产物

生成项目自己的路由清单。例如：

```json
{
  "site": "https://www.example.com",
  "routes": [
    {"path": "/", "file": "index.html", "indexable": true, "contains": ["真实产品类别"]},
    {"path": "/products/pump/", "file": "products/pump/index.html", "indexable": true, "contains": ["真实型号", "真实规格"]},
    {"path": "/thank-you/", "file": "thank-you/index.html", "indexable": false, "contains": ["提交成功"]},
    {"path": "/404.html", "file": "404.html", "indexable": false, "contains": ["页面不存在"]}
  ]
}
```

`contains` 必须是来自该路由内容源的实际主要文字，不是各页相同的站名。路由清单从已发布数据、分页和语言矩阵生成，不能靠扫描 `dist` 反向掩盖漏构建。CI 同时验证源数据预期数量与清单一致。

```sh
python <skill>/scripts/validate_static.py --dist apps/site/dist --manifest route-manifest.json
```

本检查器只验证指定文件存在、主要文字、标题/H1、canonical、noindex 和 sitemap 的一致性，以及常见 CMS 运行时引用；不证明浏览器字号、服务器路由、完整 SEO 或零 Worker。复杂项目可扩展等效检查，但不能略过路由覆盖验证。

## 项目闸门

按项目实际脚本串联类型检查、lint、必要测试、构建、静态检查；部署只在成功后执行。没有 lint 等命令时先建立合理配置，不在文档声称执行了不存在的命令。

| 验收 | 需要的证据 |
| --- | --- |
| 全路由与语言 | 清单与源数据数量对应，文件存在；禁止 SPA fallback |
| HTML 内容 | 禁用 JS 仍有标题、正文、产品参数和链接 |
| SEO | 唯一 title、canonical、语言 hreflang、结构化数据、分页、robots、sitemap |
| 404 | 本地与实际部署未知路径均为 HTTP 404，不落入 CMS |
| 字号 | 桌面 1440、平板 768、手机 390/320，各模板和交互状态 computed font-size ≥16px |
| UI | Taste Skill 对应版本要求的截图/检查、图片可见、无溢出、键盘焦点和 reduced motion |
| 询盘 | 成功、校验失败、Turnstile 失败、DB 失败、邮件失败、重复提交、重试 |
| 统计 | 首访/拒绝无 GA/GTM 请求，同意单次加载，撤回后停止后续采集，刷新/跨页保留 |
| 发布 | 新增/更新/删除/撤稿/翻译/菜单/统计设置触发重建；失败保留旧站，旧构建不覆盖新站 |
| 前台可视化编辑 | 管理员从后台进入对应动态页面，逐模板实测文字、富文本、图片和链接等字段的编辑入口、保存和预览；记录仅支持后台字段入口或不支持的元素 |
| 编辑权限和发布 | 未登录/无权用户不能访问草稿或修改；编辑预览无共享缓存，发布后公开静态 HTML 更新，失败不覆盖旧站 |
| 草稿与私密数据 | 快照与 HTML 无草稿、用户、询盘、Token 和受保护媒体 |
| 计算边界 | 公开项目无 Worker 脚本；真实访问与 CMS/询盘日志对照 |
| Cloudflare 环境 | 本地和部署环境的 Pages 输出、Workers 入口、D1/R2 绑定及迁移与锁定版本一致；各环境隔离且不泄露密钥 |

字号检查用项目 Playwright 或当前 Taste Skill 浏览器工具，遍历可见文本、input placeholder、伪元素和 SVG 文本，测试菜单展开、表单错误、Cookie 弹窗等状态。16px 不能只通过扫描 `text-sm` 证明；扫描仅帮助定位。对 CMS 后台需要测试账号时使用隔离环境，不往生产发送测试询盘或修改账号。

实际托管 smoke 需覆盖普通 GET、HEAD、UTM、语言路径、有/无任意 Cookie、静态资源和未知路由。浏览器 Network 不得出现读取 CMS 内容/媒体/统计配置的请求。用部署配置和观测工具证据证明未调用 CMS Worker，不能凭响应快、`CF-Cache-Status` 或一次日志缺失得出零计算结论。

当前台和后台分域且公开部署没有 Worker 脚本时，CMS 访问日志应只出现主动登录/后台/构建操作；询盘日志只出现提交、预检和必要任务。测量公开请求前后分开记录，不能混入后台操作误判。

## 交付清单

项目中文 README 说明架构、域名、CMS 初始化/登录、内容模型、发布延迟、安装和构建命令、环境变量名称、插件来源与适配、询盘查看/补发、统计同意、部署和回滚。Cloudflare 默认方案还须记录 Pages/Workers/D1/R2 的绑定、迁移、媒体权限、备份与环境隔离；用户指定自托管时记录对应替代组件。保留已有有效说明。

给用户实际可用的预览 URL；需要 dev server 的项目启动服务。说明哪些测试已通过、哪些因插件/凭据/生产权限未执行，以及下一步。代码检查、浏览器检查、生产收件和发布 hook 是不同证据，不可互相代替。
