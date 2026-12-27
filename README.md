<p align="center"><img src="icon.png" width="96" height="96" alt="私屿网盘（Bitbit）云标"></p>

# 私屿网盘（Bitbit）

用[私屿网盘](https://ca-x.github.io/bitbit-web/)把文件保存在自己的懒猫微服上。你可以在浏览器里写笔记、与成员共享文件，为分享链接设置有效期和领取次数，或发送阅后即焚的文本。

> **0.1.0 仅供离线打包验证。** 上游尚未发布 `ghcr.io/ca-x/bitbit:0.1.0`，懒猫包也未上架。LPK 不含镜像层，打包成功不代表能安装或运行。

## 界面实拍

标准版 Web 实拍，非微服真机或商店截图。中文界面使用简称「私屿」，英文显示 Bitbit。点击截图查看原图。

| 中文 · 浅色 | English · Dark |
| --- | --- |
| [<img src=".github/screenshots/web-files.png" width="432" alt="私屿：我的文件、搜索和上传入口">](.github/screenshots/web-files.png) | [<img src=".github/screenshots/web-english-dark.png" width="384" alt="Bitbit: My files in dark mode">](.github/screenshots/web-english-dark.png) |

| 我的文件 | 与我共享 | 分享管理 |
| --- | --- | --- |
| [<img src=".github/screenshots/web-phone.png" width="263" alt="手机浏览器中的文件列表和上传入口">](.github/screenshots/web-phone.png) | [<img src=".github/screenshots/web-phone-dark-shared.png" width="263" alt="其他成员共享的只读和可编辑文件">](.github/screenshots/web-phone-dark-shared.png) | [<img src=".github/screenshots/web-phone-dark-links.png" width="263" alt="限次链接、成员授权与阅后即焚入口">](.github/screenshots/web-phone-dark-links.png) |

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
3. 通过微服启动器打开应用，用上述账号登录，再为其他成员创建独立账号。**只有空库首次初始化时会创建管理员**，修改向导或重启不会重置已有密码。

保留懒猫网关鉴权和私屿网盘自身登录，启用 `Secure` 会话 Cookie。不向浏览器注入管理员密码，不向宿主机暴露 8080。分享链接也要通过懒猫网关；此包不开放匿名公网入口，也不额外映射 S3、SMB 或 NFS 端口。

## 域名与授权

私屿网盘是专有软件（`LicenseRef-Proprietary`），适用[官方软件许可条款](https://ca-x.github.io/bitbit-web/license.txt)。标准版二进制可免费用于非商业自托管；成员配额和自定义公网域名需要专业版或旗舰版授权。商业使用、再分发或对外提供托管服务须另获许可。既往授权和第三方许可不变。

- **家庭微服**：例如 `bitbit.<微服名>.heiyu.space`，属于标准版支持的 `*.heiyu.space`，通常无需手工绑定。标准版仅适用于上游允许的本地、私网地址和本地域名，例如 `*.local`、`*.lan`、`*.heiyu.space`。
- **实际绑定**：`BITBIT_DOMAIN` 由懒猫的 `{{ .S.AppDomain }}` 自动填入当前实例域名，不含协议、端口或路径。上游路由设置 `use_backend_host: false`，将真实入口 `Host` 传给私屿网盘。
- **其他域名**：必须具备包含相应域名能力的有效授权，并确认实际访问域名、实例域名和授权绑定一致。仅设置变量不会解锁。若自定义别名与实例域名不同，或新域名下还无法激活，请先联系上游确认绑定、激活或迁移流程。未授权时连 `/health` 都可能返回 `403`；不得改写 `Host` 或通过代理规避检查。

## 文件选择与备份

包内附[官方文件选择器脚本](https://developer.lazycat.cloud/lazycat-injects/lzc-file-chooser-inject.js)，按[两段式拦截规范](https://developer.lazycat.cloud/lazycat-file-picker-auto-intercept.html)接入浏览器和同源请求桥。桥只接受当前已登录实例的同源请求，向同一微服的 `file.<微服名>.heiyu.space/files/home/` 转发 `GET`、`HEAD`、`PUT`，保留懒猫网盘鉴权及共享目录 `Owner`，不转发私屿网盘会话。该桥仅针对标准微服域名，不是私屿网盘服务的反向代理。其他域名上的网盘桥接不作保证。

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

如已安装 `actionlint`，另运行 `actionlint .github/workflows/lazycat.yml`。本地 LazyCat Action CLI（v1.5.0 起）可用 `lazycat-action doctor` 离线检查配置和镜像目标。`dist/`、`*.lpk` 和本地 Action 结果不纳入版本控制。`icon.png` 由上游 `assets/bitbit.png` 等比缩放至 512 × 512，保留透明背景；README 截图不打入 LPK。

当前 CLI 2.0.9 项目检查会提示不识别 `run_as`，还会提示镜像不在 `registry.lazycat.cloud`。前者是 CLI 兼容提示，不能删除非 root 的目录映射；后者会使 **`lpk lint` 退出 1**。正式转存前保留真实的 GHCR 引用，不填写未经验证的仓库地址或摘要。转存后需对最终 LPK 重新检查。

## 双商店发布准备

[工作流](.github/workflows/lazycat.yml) 仅允许本仓 `main` 手动触发；默认 `publish=false` 只预检，不定时运行，不因 push 自动发布。预检也依赖 GHCR 有可访问的镜像。只有在获得发布授权并完成下列验收后，才可选择 `publish=true`。

1. 核对[镜像与商店配置](.github/lazycat-action.yml)选中的最新无 `v` 前缀三段稳定版本。版本取自 GHCR，更新说明取自[公开发行仓](https://github.com/ca-x/bitbit-web/releases)的同版本 Release。确认真实上游镜像可拉取、为 `linux/amd64`、以 `10001:10001` 运行且 `/data` 可写。正式运行会重新选取最新版本，不要把未测的新标签当作已验收版本。
2. 在微服实测向导生成、弱密码拒绝、首次登录、重启后文件和账号保留、实际域名检查，以及个人和共享目录的上传下载。首审前确认多人账号隔离的免密方案或审核要求，不能向所有访问者填入管理员密码。
3. 核对官方后台应用归属和审核状态。当前仅配置基础建档，不自动提交首发资料。请在真机验收后准备介绍和截图（电脑 2–8 张、手机 3–8 张）。若改用 Action 自动提交，需先检查 16:9 居中裁剪效果；直接使用上面的原图会裁掉云标或手机导航。
4. 由仓库管理者确认所需 GitHub Actions Secrets 对本仓有效：官方商店及镜像转存 `LZC_API_TOKEN`，喵喵懒猫 `APPSTORE_URL`、`APPSTORE_TOKEN`。按需配置 `LZC_API_HOST`、`PRIVATE_STORE_GROUP_CODES` 和用于仓库主页同步的 `GH_REPO_TOKEN`。值不得写入仓库或日志。

正式流程使用 [LazyCat GitHub Action v1](https://github.com/ca-x/lazycat-github-action)，将镜像转存到懒猫仓库后打包。GitHub Release 资产按 `community.lazycat.app.bitbit-v<版本>.lpk` 命名。喵喵懒猫使用经校验的 Release 下载地址和 SHA-256；官方商店上传同一份经校验的 LPK 文件。两个商店分别跳过已在线的相同或更高版本，不允许降级。请分别核对发布和审核结果。
