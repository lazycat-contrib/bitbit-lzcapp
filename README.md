# Bitbit · 懒猫微服

[Bitbit](https://github.com/ca-x/bitbit) 是自托管网盘，支持成员配额、限时限次分享和阅后即焚文本。本仓库只维护懒猫微服 LPK v2 封装，不编译上游服务。

**当前为 0.1.0 本地打包配置，尚未发布或上架。** `ghcr.io/ca-x/bitbit:0.1.0` 待上游发布。本地 LPK 只引用镜像，不包含镜像层，不能据此认定应用已能安装。

| 项目 | 配置 |
| --- | --- |
| 包名 | `community.lazycat.app.bitbit` |
| 平台 | `linux/amd64`，lzcos ≥ 1.6.0（需要 `run_as`，并需支持 `ctx.proxy` 文件桥） |
| 入口 | 启动器 → Bitbit，HTTPS 网关 → `http://bitbit:8080/` |
| 运行身份 | 单实例，后台运行，服务 UID:GID `10001:10001` |
| 持久化 | `/lzcapp/var/bitbit` → `/data`，需可写；SQLite 临时文件也写入 `/data` |
| 权限 | `net.internet`，供远端存储、可选授权及续期等出站请求使用；不直接挂载个人网盘 |

## 安装与账号

1. 确认实际应用域名符合下方条件。在部署向导中设置 **Bitbit 管理员账号**（`BITBIT_ADMIN_USER`）：1–48 个英文字母、数字、下划线或短横线。
2. 保存向导为 `BITBIT_ADMIN_PASSWORD` 随机生成的 32 位密码。也可用密码管理器生成独立强密码：16–128 个可见 ASCII 字符，排除空格和 `$`，大写字母、小写字母、数字、符号至少两类。不要复用微服密码。
3. 通过微服启动器打开应用，用上述账号登录，再为其他成员创建独立账号。**只有空库首次初始化时会创建管理员**，修改向导或重启不会重置已有密码。

保留懒猫网关鉴权和 Bitbit 自身登录，启用 `Secure` 会话 Cookie。不向浏览器注入管理员密码，不向宿主机暴露 8080。分享链接也要通过懒猫网关；此包不开放匿名公网入口，也不额外映射 S3、SMB 或 NFS 端口。

## 域名与授权

- **家庭微服**：例如 `bitbit.<微服名>.heiyu.space`，属于标准版支持的 `*.heiyu.space`，通常无需手工绑定。标准版仅适用于上游允许的本地、私网地址和本地域名，例如 `*.local`、`*.lan`、`*.heiyu.space`。
- **实际绑定**：`BITBIT_DOMAIN` 由懒猫的 `{{ .S.AppDomain }}` 自动填入当前实例域名，不含协议、端口或路径。上游路由设置 `use_backend_host: false`，将真实入口 `Host` 传给 Bitbit。
- **其他域名**：必须具备包含相应域名能力的有效授权，并确认实际访问域名、实例域名和授权绑定一致。仅设置变量不会解锁。若自定义别名与实例域名不同，或新域名下还无法激活，请先联系上游确认绑定、激活或迁移流程。未授权时连 `/health` 都可能返回 `403`；不得改写 `Host` 或通过代理规避检查。

## 文件选择与备份

包内附[官方文件选择器脚本](https://developer.lazycat.cloud/lazycat-injects/lzc-file-chooser-inject.js)，按[两段式拦截规范](https://developer.lazycat.cloud/lazycat-file-picker-auto-intercept.html)接入浏览器和同源请求桥。桥只接受当前已登录实例的同源请求，向同一微服的 `file.<微服名>.heiyu.space/files/home/` 转发 `GET`、`HEAD`、`PUT`，保留网盘鉴权及共享目录 `Owner`，不转发 Bitbit 会话。该桥仅针对标准微服域名，不是 Bitbit 服务的反向代理。其他域名上的网盘桥接不作保证。

升级、卸载或迁移前，先停服，完整备份 `/lzcapp/var/bitbit`，包括 SQLite 数据库、对象文件、存储标识及已有授权数据。不要仅迁移 `objects`，也不要让两个实例同时写入同一数据目录。恢复后确认 UID/GID 对目录仍有读写权限。`scratch` 镜像无需且不能依赖容器内的 shell、`chown` 或 `curl`；使用 [lzcos 的 `run_as` 目录映射](https://developer.lazycat.cloud/spec/manifest.html#run_as)。

## 本地构建和检查

在仓库根目录运行。这里的 `project release` **只在本地生成文件**，不会创建 GitHub Release 或提交商店。

```sh
lzc() { npx --yes --package=@lazycatcloud/lzc-cli@2.0.9 lzc-cli "$@"; }
mkdir -p dist
lzc project lint
lzc project release -o dist/application.lpk
lzc lpk info dist/application.lpk
lzc lpk lint dist/application.lpk
```

如已安装 `actionlint`，另运行 `actionlint .github/workflows/lazycat.yml`。`dist/`、`*.lpk` 和本地 Action 结果不纳入版本控制。`icon.png` 从上游 `assets/bitbit.png` 缩放至 512 × 512。

当前 CLI 2.0.9 项目检查会提示不识别 `run_as`，还会提示镜像不在 `registry.lazycat.cloud`。前者是 CLI 兼容提示，不能删除非 root 的目录映射；后者会使 **`lpk lint` 退出 1**。正式转存前保留真实的 GHCR 引用，不填写未经验证的仓库地址或摘要。转存后需对最终 LPK 重新检查。

## 双商店发布准备

[工作流](.github/workflows/lazycat.yml) 仅允许本仓 `main` 手动触发；默认 `publish=false` 只预检，不定时运行，不因 push 自动发布。预检也依赖 GHCR 有可访问的镜像。只有在获得发布授权并完成下列验收后，才可选择 `publish=true`。

1. 核对[镜像与商店配置](.github/lazycat-action.yml)选中的最新无 `v` 前缀三段稳定版本，首版应为 `0.1.0`。确认真实上游镜像可拉取、为 `linux/amd64`、以 `10001:10001` 运行且 `/data` 可写。不要把未测的新标签当作已验收版本。
2. 在微服实测向导生成、弱密码拒绝、首次登录、重启后文件和账号保留、实际域名检查，以及个人和共享目录的上传下载。首审前确认多人账号隔离的免密方案或审核要求，不能向所有访问者填入管理员密码。
3. 核对官方后台应用归属和审核状态。目前仅配置基础建档，不自动提交首发资料。需在后台完善介绍与截图，或在取得授权和真实素材后补全 Action 的简介、说明、关键词、支持平台和截图列表（支持 PC 时 2–8 张、移动端 3–8 张）。
4. 由仓库管理者确认所需 GitHub Actions Secrets 对本仓有效：官方商店及镜像转存 `LZC_API_TOKEN`，喵喵懒猫 `APPSTORE_URL`、`APPSTORE_TOKEN`。按需配置 `LZC_API_HOST`、`PRIVATE_STORE_GROUP_CODES` 和用于仓库主页同步的 `GH_REPO_TOKEN`。值不得写入仓库或日志。

正式流程使用 [LazyCat GitHub Action v1](https://github.com/ca-x/lazycat-github-action)，将镜像转存到懒猫仓库后打包。GitHub Release 资产按版本命名，首版为 `community.lazycat.app.bitbit-v0.1.0.lpk`。喵喵懒猫使用经校验的 Release 下载地址和 SHA-256；官方商店上传同一份经校验的 LPK 文件。两个商店分别跳过已在线的相同或更高版本，不允许降级。请分别核对发布和审核结果。
