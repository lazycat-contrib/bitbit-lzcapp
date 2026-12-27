<p align="center"><img src="icon.png" width="96" height="96" alt="私屿网盘（Bitbit）云标"></p>

# 私屿网盘（Bitbit）

用[私屿网盘](https://ca-x.github.io/bitbit-web/)把文件保存在自己的懒猫微服上。你可以在浏览器里写笔记、与成员共享文件，为分享链接设置有效期和领取次数，或发送阅后即焚的文本。

[下载 LPK](https://github.com/lazycat-contrib/bitbit-lzcapp/releases/latest) · [上游离线包、Docker 与 Linux 桌面客户端](https://github.com/ca-x/bitbit-web/releases/tag/v0.1.0) · [查看构建与商店提交状态](https://github.com/lazycat-contrib/bitbit-lzcapp/actions/workflows/lazycat.yml)

LPK 包含完整的服务端镜像，安装时无需登录 GitHub 或从 GHCR 拉取。下载 `community.lazycat.app.bitbit-v0.1.0.lpk`，不要使用 GitHub 自动生成的源码压缩包。商店上架情况以各自的审核和搜索结果为准。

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

## 离线镜像的来源

`package.yml` 锁定版本，[校验脚本](scripts/upstream.py)只下载上游公开发行包，核对固定 SHA-256、构建记录和镜像配置，验证唯一文件系统层的 `diff_id`。不下载私有源码，不执行上游包中的安装脚本。`image/Dockerfile` 以 `scratch` 封装原始层，保留原始服务端、Web、CA、许可、第三方声明、非 root 身份与健康检查。重新封装后镜像 ID 可能不同。安装包通过 `embed:bitbit` 携带完整 OCI 内容，无外部镜像层。

更新版本时，请同步 `package.yml`、`scripts/upstream.py` 中的版本与归档摘要、`image/Dockerfile` 中的版本和修订，并对照上游 `BUILD.txt`、容器运行参数、许可与[第三方来源](https://github.com/ca-x/bitbit-web/blob/main/THIRD_PARTY.md)进行检查。不得修改已发行的同名包。

## 验证和发布

在 Linux amd64 上使用 Python 3.12+、curl、Docker、Buildx（支持 OCI 导出的 builder）、Skopeo 和 [LazyCat Action CLI 1.5.2](https://github.com/ca-x/lazycat-github-action/releases/tag/v1.5.2)。下列命令不会提交商店。运行实测需要本地 Docker 权限；使用随机命名的临时卷和回环端口。

```sh
lazycat-action doctor
lazycat-action plan
lazycat-action build
python3 -I scripts/smoke.py dist/application.lpk
npx --yes --package=@lazycatcloud/lzc-cli@2.0.9 lzc-cli lpk lint dist/application.lpk
```

[工作流](.github/workflows/lazycat.yml) 仅在本仓 `main` 手动运行，不因 push 自动发布。

- `publish=false`（默认）：在无商店凭据的只读任务中打包，从 LPK 内部取出镜像，检查平台、UID、家庭域名、Cookie 属性与两账号隔离，写入文件并重建容器，逐字节核对。此项不替代微服真机上的部署向导、网关、文件选择器和个人/共享网盘测试。CLI 2.0.9 可能提示未知的 `run_as`，不要删除目录映射或改用 root。
- `publish=true`：同一提交先通过以上检查，再构建发行包并核对 GitHub 资产。喵喵懒猫使用经核对的下载地址与 SHA-256；官方商店上传同一份 LPK，首次提交时附[简介与实拍](.github/lazycat-action.yml)。电脑和手机横屏各 3 张，均为标准版浏览器实拍。已提交、待审和已上架是不同状态。
- `LZC_API_TOKEN` 用于官方商店，`APPSTORE_URL`、`APPSTORE_TOKEN` 用于喵喵懒猫。按需配置 `LZC_API_HOST`、`PRIVATE_STORE_GROUP_CODES` 和 `GH_REPO_TOKEN`。只通过 Actions Secrets 提供，不写入仓库、安装包或日志。
