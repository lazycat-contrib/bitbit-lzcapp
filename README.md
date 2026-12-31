<p align="center"><img src="icon.png" width="96" height="96" alt="私屿网盘（Bitbit）云标"></p>

# 私屿网盘（Bitbit）

用[私屿网盘](https://ca-x.github.io/bitbit-web/)把文件保存在自己的懒猫微服上。你可以在浏览器里写笔记、与成员共享文件，为分享链接设置有效期和领取次数，或发送阅后即焚的文本。

[下载 LPK](https://github.com/lazycat-contrib/bitbit-lzcapp/releases/latest) · [Windows、macOS 与 Linux 客户端](https://ca-x.github.io/bitbit-web/#download) · [服务端离线包与 Docker](https://github.com/ca-x/bitbit-web/releases/tag/v0.1.7) · [查看构建与商店提交状态](https://github.com/lazycat-contrib/bitbit-lzcapp/actions/workflows/lazycat.yml)

LPK 包含完整的服务端镜像，安装时无需登录 GitHub 或从 GHCR 拉取。下载 `community.lazycat.app.bitbit-v0.1.7.lpk`，不要使用 GitHub 自动生成的源码压缩包。商店上架情况以各自的审核和搜索结果为准。

## 0.1.7 更新

**使用桌面同步？请先把所有电脑上的[私屿客户端](https://ca-x.github.io/bitbit-web/#download)更新到 0.1.7 或更高版本，再升级微服应用。** 新客户端能先连接旧站点。旧客户端连接新版服务端会收到 HTTP 426，请更新后重新登录。只使用浏览器无需安装客户端，升级后刷新页面即可。

- 在桌面「设置 → 插件选项」选择同步详情每页条数和下次登录的默认传输方向。保存不会启动文件传输。
- 站点启用视频插件后，已登录的用户可以在 Web 播放器里保存常用倍速。
- 选项按网盘账号分别保存。另一台设备已经修改时，请先重新载入，核对后再保存。

**升级前**请停服并备份数据库和整个应用数据目录，包括已有的 `security.key`、`device.key` 和 `license.json`。

## 界面实拍

标准版 Web 实拍，非微服真机或商店截图。中文界面使用简称「私屿」，英文显示 Bitbit。点击截图查看原图。

| 中文 · 浅色 | English · Dark |
| --- | --- |
| [<img src=".github/screenshots/web-files.png" width="432" alt="私屿：我的文件、搜索和上传入口">](.github/screenshots/web-files.png) | [<img src=".github/screenshots/web-english-dark.png" width="384" alt="Bitbit: My files in dark mode">](.github/screenshots/web-english-dark.png) |

| 我的文件 | 与我共享 | 分享管理 |
| --- | --- | --- |
| [<img src=".github/screenshots/web-phone.png" width="263" alt="手机浏览器中的文件列表和上传入口">](.github/screenshots/web-phone.png) | [<img src=".github/screenshots/web-phone-dark-shared.png" width="263" alt="其他成员共享的只读和可编辑文件">](.github/screenshots/web-phone-dark-shared.png) | [<img src=".github/screenshots/web-phone-dark-links.png" width="263" alt="限次链接、成员授权与阅后即焚入口">](.github/screenshots/web-phone-dark-links.png) |

| 个人资料与二次验证 | 关于与客户端下载 |
| --- | --- |
| [<img src=".github/screenshots/web-account.png" width="420" alt="个人设置中的头像、昵称、邮箱及验证方式">](.github/screenshots/web-account.png) | [<img src=".github/screenshots/web-about.png" width="420" alt="关于私屿：版本号、授权及下载说明">](.github/screenshots/web-about.png) |

## 懒猫微服包

本仓库只维护 LPK v2 封装，不编译上游服务。中英文使用同一包 ID、子域名和数据目录。

| 项目 | 配置 |
| --- | --- |
| 包 ID | `community.lazycat.app.bitbit` |
| 平台 | `linux/amd64`，lzcos ≥ 1.6.0（需要 `run_as`，并需支持 `ctx.proxy` 文件桥） |
| 入口 | 启动器 → 私屿网盘（默认及英文：Bitbit），HTTPS 网关 → `http://bitbit:8080/` |
| 运行身份 | 单实例，后台运行，服务 UID:GID `10001:10001` |
| 持久化 | `/lzcapp/var/bitbit` → `/data`，需可写；SQLite 临时文件也写入 `/data` |
| 权限 | `net.internet`，供远端存储、可选授权及续期等出站请求使用；不直接挂载个人网盘 |

## 安装与账号

1. 确认实际应用域名符合下方条件。在部署向导中设置**私屿网盘管理员账号**（`BITBIT_ADMIN_USER`）：1–48 个英文字母、数字、下划线或短横线。
2. 保存向导为 `BITBIT_ADMIN_PASSWORD` 随机生成的 32 位密码。也可用密码管理器生成独立强密码：16–128 个可见 ASCII 字符，排除空格和 `$`，大写字母、小写字母、数字、符号至少两类。不要复用微服密码。
3. **只有空库首次初始化时会创建管理员**。从微服启动器打开应用，登录后为其他成员创建独立账号。修改向导或重启不会重置已有密码。

### 微服账号登录

从 0.1.0 升级时沿用原数据，不需要重装。**若希望自动登录，请重新打开部署向导，选择受信任的微服账号**。网关验证身份，不将管理员密码注入网页。

- **管理员**：在部署向导的「自动登录网盘管理员的微服账号」中选择一个受信任的账号（`owner_uid`）。用该微服账号从启动器打开应用时，将以网盘管理员身份登录。选择即授予管理员访问权限，请保管好手动登录凭据。
- **旧版升级**：未选择或留空时，不会自动登录管理员，也不会按用户名、安装人或首位访问者推断身份。升级后可重新打开部署向导选择账号；重新配置不会重置网盘密码。
- **其他成员**：先确认微服当前登录的是本人，再手动登录自己的网盘账号，明确选择绑定当前微服账号。仅登录不等于绑定；不绑定仍可手动登录。下次使用同一微服账号进入时登录本人网盘，遇到两步验证请按提示完成。

### 个人设置、邮件与客户端

- **头像 → 个人设置**：更换头像、昵称和邮箱，或启用验证器应用（TOTP）。启用二次验证后，请把一次性备用码离线保存。自动登录也要完成二次验证。
- **头像 → 管理设置 → 站点设置**：管理员可以配置 SMTP、发送测试邮件。邮箱验证依赖可用的邮件服务。专业版、旗舰版有对应授权时还能更换站点名称和登录页 Logo。
- **右上角「?」或头像 → 关于 → 如何下载客户端？**：查看下载步骤，复制本站地址。在[官网下载中心](https://ca-x.github.io/bitbit-web/#download)选择操作系统和处理器架构，按 `SHA256SUMS` 核对压缩包。LPK 不含桌面客户端。连接前请确认客户端能访问网盘 API，微服网页自动登录不能代替客户端登录。

### Signing in with LazyCat

1. Save the initial Bitbit administrator credentials. Optionally select **one trusted LazyCat account** in the deployment wizard (`owner_uid`). Opening Bitbit from the launcher with that account grants administrator access.
2. Upgrading without a selection leaves automatic administrator sign-in off. Reopen the wizard to opt in. Bitbit never infers the owner from a name, the installer or the first visitor. Reconfiguration does not reset existing passwords.
3. Members should check which LazyCat account is active, sign in to their own Bitbit account and explicitly choose to link the two. Signing in alone does not link accounts. Manual sign-in remains available. Complete two-factor verification when prompted.

The gateway strips client-supplied identity headers. Only authenticated, same-origin `/api/*` requests to Bitbit get the gateway key and the current LazyCat UID. A `GET` or `HEAD` without `Origin` needs `Sec-Fetch-Site: same-origin`. If identity or origin cannot be verified, sign in manually. The key is not a password or a CI secret. Never log it or send it to the browser, the file bridge or other services.

### 网关与手动登录

`BITBIT_LZC_OWNER` 只取向导选中的 UID，缺省为空。网关先删除客户端提交的 `X-Bitbit-Gateway` 和 `X-Bitbit-Uid`。只有通过微服鉴权、具有 `ctx.safe_uid` 且来自应用自身 HTTPS 域名的 `/api/*` 请求，才会在转发给 Bitbit 时带上专用密钥和当前 UID。缺少 `Origin` 的 `GET`、`HEAD` 还须有 `Sec-Fetch-Site: same-origin`；身份或来源无法确认时不注入，保留手动登录。API 响应也会移除上述两个头。成员绑定和权限判断由服务端完成。

`BITBIT_LZC_GATEWAY_KEY` 由微服为本应用独立生成，不是管理员密码，也不是需要填写的 Actions Secret。不要记录请求头、服务环境或渲染后的清单。密钥不传给浏览器、文件桥或第三方。包内不注入真实密码，保留 `Secure` 会话 Cookie，不向宿主机暴露 8080。分享链接也要通过懒猫网关；此包不开放匿名公网入口，也不额外映射 S3、SMB 或 NFS 端口。

## 域名与授权

私屿网盘是专有软件（`LicenseRef-Proprietary`），适用[官方软件许可条款](https://ca-x.github.io/bitbit-web/license.txt)。标准版二进制可免费用于非商业自托管；成员配额和自定义公网域名需要专业版或旗舰版授权。商业使用、再分发或对外提供托管服务须另获许可。既往授权和第三方许可不变。

- **家庭微服**：例如 `bitbit.<微服名>.heiyu.space`，属于标准版支持的 `*.heiyu.space`，通常无需手工绑定。标准版仅适用于上游允许的本地、私网地址和本地域名，例如 `*.local`、`*.lan`、`*.heiyu.space`。
- **实际绑定**：`BITBIT_DOMAIN` 由懒猫的 `{{ .S.AppDomain }}` 自动填入当前实例域名，不含协议、端口或路径。上游路由设置 `use_backend_host: false`，将真实入口 `Host` 传给私屿网盘。
- **其他域名**：必须具备包含相应域名能力的有效授权，并确认实际访问域名、实例域名和授权绑定一致。仅设置变量不会解锁。若自定义别名与实例域名不同，或新域名下还无法激活，请先联系上游确认绑定、激活或迁移流程。未授权时连 `/health` 都可能返回 `403`；不得改写 `Host` 或通过代理规避检查。

## 文件选择与备份

包内附[官方文件选择器脚本](https://developer.lazycat.cloud/lazycat-injects/lzc-file-chooser-inject.js)，按[两段式拦截规范](https://developer.lazycat.cloud/lazycat-file-picker-auto-intercept.html)接入浏览器和同源请求桥。桥只接受当前已登录实例的同源请求，向同一微服的 `file.<微服名>.heiyu.space/files/home/` 转发 `GET`、`HEAD`、`PUT`，保留懒猫网盘鉴权及共享目录 `Owner`，不转发私屿网盘会话。该桥仅针对标准微服域名，不是私屿网盘服务的反向代理。其他域名上的网盘桥接不作保证。

升级、卸载或迁移前，先停服，完整备份 `/lzcapp/var/bitbit`，包括 SQLite 数据库、对象文件、存储标识及已有授权数据。自 0.1.1 起，首次启动会生成与数据库配对的 `security.key`，用于保护 SMTP 密码和验证器密钥。必须一起备份、一起恢复；丢失或不匹配时服务会拒绝启动。不要仅迁移 `objects`，也不要让两个实例同时写入同一数据目录。恢复后确认 UID/GID 对目录仍有读写权限。`scratch` 镜像无需且不能依赖容器内的 shell、`chown` 或 `curl`；使用 [lzcos 的 `run_as` 目录映射](https://developer.lazycat.cloud/spec/manifest.html#run_as)。

## 离线镜像的来源

`package.yml` 锁定版本，[校验脚本](scripts/upstream.py)只下载上游公开发行包，核对固定 SHA-256、构建记录和镜像配置，验证唯一文件系统层的 `diff_id`。不下载私有源码，不执行上游包中的安装脚本。`image/Dockerfile` 以 `scratch` 封装原始层，保留原始服务端、Web、CA、许可、第三方声明、非 root 身份与健康检查。重新封装后镜像 ID 可能不同。安装包通过 `embed:bitbit` 携带完整 OCI 内容，无外部镜像层。

更新版本时，请同步 `package.yml`、`scripts/upstream.py` 中的版本与归档摘要、`image/Dockerfile` 中的版本和修订，并对照上游 `BUILD.txt`、容器运行参数、许可与[第三方来源](https://github.com/ca-x/bitbit-web/blob/main/THIRD_PARTY.md)进行检查。不得修改已发行的同名包。

## 验证和发布

仅检查网关时，在仓库根目录运行 `node scripts/gateway.mjs`。脚本使用 Node.js 内置模块，检查向导与密钥模板，在模拟的 `ctx` 中执行实际请求和响应脚本，覆盖跨域、无 UID、伪造头、无 `Origin` 的同源读取、响应头清理及文件桥隔离。它不渲染部署密钥，也不访问微服。带路径运行时仅使用本仓库构建的可信 LPK。

完整验证在 Linux amd64 上使用 Node.js、tar、Python 3.12+、curl、Docker、Buildx（支持 OCI 导出的 builder）、Skopeo 和 [LazyCat Action CLI 1.5.2](https://github.com/ca-x/lazycat-github-action/releases/tag/v1.5.2)。下列命令不会提交商店。运行实测需要本地 Docker 权限；使用随机命名的临时卷和回环端口。

```sh
lazycat-action doctor
lazycat-action plan
lazycat-action build
node scripts/gateway.mjs dist/application.lpk
python3 -I scripts/smoke.py dist/application.lpk
npx --yes --package=@lazycatcloud/lzc-cli@2.0.9 lzc-cli lpk lint dist/application.lpk
```

[工作流](.github/workflows/lazycat.yml) 支持在本仓 `main` 手动运行，或推送与 `package.yml` 一致的正式标签。普通分支推送不会发布。

- `publish=false`（默认）：在无商店凭据的只读任务中打包，复测 LPK 内的网关脚本；取出镜像，检查平台、UID、家庭域名、手动登录、Cookie 属性与两账号隔离，写入文件并重建容器，逐字节核对。未设置 `owner_uid` 时，与管理员同名的微服账号不能凭网关身份读取管理员文件。再次重建容器并指定管理员 UID，验证管理员读取原文件、成员主动绑定以及切换微服用户时不能沿用原会话。CLI 2.0.9 可能提示未知的 `run_as`，不要删除目录映射或改用 root。
- **正式发布**：先将封装提交推到 `main`，再在该分支最新提交上创建并推送新的 `vX.Y.Z` 标签，版本必须高于上一正式版。标签触发同样的只读验证，通过后再构建发行包并核对 GitHub 资产。喵喵懒猫使用经核对的下载地址与 SHA-256；官方商店上传同一份 LPK，首次提交时附[简介与实拍](.github/lazycat-action.yml)。电脑和手机横屏各 3 张，均为标准版浏览器实拍。已提交、待审和已上架是不同状态。
- `publish=true` 手动运行仍走保守的 Git 自动发布流程：官方有待审版本时会暂停，不会替代明确的新版本标签。工作流最后检查下载地址与双店结果，暂停或缺少回执不会被视为成功。若已提交，请先核对两店状态，不要重推标签或重复送审。
- `LZC_API_TOKEN` 用于官方商店，`APPSTORE_URL`、`APPSTORE_TOKEN` 用于喵喵懒猫。按需配置 `LZC_API_HOST`、`PRIVATE_STORE_GROUP_CODES` 和 `GH_REPO_TOKEN`。只通过 Actions Secrets 提供，不写入仓库、安装包或日志。

以下场景仍需在微服真机回归：

| 场景 | 预期 |
| --- | --- |
| 保留旧数据升级，不选 `owner_uid`，用与管理员同名的微服账号打开 | 不自动获得管理员权限；原账号密码仍可用 |
| 向导指定 A，分别使用 A、未绑定的 B 从启动器进入 | 仅 A 自动登录管理员；B 不继承 A 的会话 |
| B 手动登录后先不绑定，再显式绑定并重新进入；切换至 C | 手动登录不会暗中绑定；绑定后仅 B 进入本网盘账号，不能跳过所需的两步验证 |
| 从个人及共享目录打开、另存文件 | 文件选择器正常，保留共享目录 `Owner`；文件桥不携带网盘会话或网关身份头 |
