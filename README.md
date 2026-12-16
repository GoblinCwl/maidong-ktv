# 麦动 Deck 1.6.5 · Steam Deck 测试版

原作者 [杨家三郎](https://gitee.com/yangyachao-X/maidong-ktv)。基于 [麦动 KTV 1.5.10](https://github.com/ktv668899/maidong-ktv/tree/v1.5.10) 修改。沿用原项目许可和免费非商用限制。以下为本分支说明，后附原项目资料。

[Steam 图包与制作源文件](artwork/steam/README.md) · [项目许可](LICENSE)

## 实机截图

以下画面截自 Steam Deck 上的 Waydroid，点击图片可查看原图。

| 首页 · 常用入口与轮播专题 | 排行榜 · 手柄选中歌曲 |
| --- | --- |
| [![点歌首页](docs/screenshots/home.png)](docs/screenshots/home.png) | [![飙升榜与手柄焦点](docs/screenshots/charts.png)](docs/screenshots/charts.png) |
| **快搜 · 歌名和歌手首字母** | **猜你喜欢 · 单曲或整组点歌** |
| [![ABC 点歌键盘](docs/screenshots/search.png)](docs/screenshots/search.png) | [![猜你喜欢](docs/screenshots/recommendations.png)](docs/screenshots/recommendations.png) |
| **戏曲 · 按剧种浏览** | **广场舞 · 边播边点** |
| [![戏曲剧种选择](docs/screenshots/opera.png)](docs/screenshots/opera.png) | [![广场舞歌单和播放小窗](docs/screenshots/dance.png)](docs/screenshots/dance.png) |

<details>
<summary>展开查看 Steam 封面、背景、图标和透明 Logo</summary>

[![麦动 Deck 整套 Steam 图包](artwork/steam/preview.png)](artwork/steam/README.md)

</details>

## Steam Deck 版

- 包名 `com.local.ktv.deck`，独立目录 `MaidongDeck`。可与原版共存，首次运行按照提示授权、同步。原版的收藏及下载不自动迁移。后续升级请使用同一签名的 Deck 版 APK。
- 横屏按 1280×720 逻辑尺寸缩放，兼顾 1280×800、1920×1080、2560×1440、3840×2160。实际清晰度取决于 Waydroid 输出和投屏设备。
- 方向键或左摇杆移动，A 确认，B 返回，X 快搜，Y 已点，Start 播放或暂停。若 Waydroid 只收到键盘事件，可在 Steam 输入中将这些键依次映射为方向键、Enter、Esc、F3、F4、空格。系统弹窗由 Android 处理。
- 目录中的「专题」直达戏曲和广场舞。播放时右上角显示二维码，点击可放大。调音时用方向键选滑杆，A 进入调节，左右增减，再按 A 完成。
- View（F2）打开或收起目录，B 也可退出。分页列表用 LB / RB（PageUp / PageDown）翻页。歌曲卡片上按右摇杆 R3（F5）、长按或点击省略号，可打开歌曲操作。全屏播放器保留原遥控逻辑。
- 使用 JDK 17、Android SDK 35、Gradle 8.13 执行 `gradle :app:assembleDebug`。

### 允许手机点歌

1. SteamOS 首次部署时将 tools/systemd 中两个文件复制到 ~/.config/systemd/user/，将 tools/deck_lan.py 复制到 ~/.config/systemd/user/maidong-deck/，执行 `systemctl --user daemon-reload && systemctl --user enable --now maidong-deck.socket`。默认 Waydroid 子网为 192.168.240.0/24。
2. 此后直接打开麦动 Deck，选择扫码点歌。手机连同一家庭网络，访客网络隔离可能阻止访问。切换网络或服务重启后重新扫码。
3. 应用停止发送心跳约 45 秒后自动关闭手机端口。仅在可信网络使用，点歌页面使用明文 HTTP，持链接的人可操作队列和播放。Deck 端口 18765 用于手机，虚拟网桥端口 18764 用于应用注册。无须 root，不修改防火墙。不要在路由器上做公网端口映射。

### 手机麦克风（实验功能）

微信扫码后可以直接点歌。开麦时按右上角菜单在系统浏览器打开，或复制接续链接到浏览器。链接绑定本次会话和手机局域网地址，5 分钟内仅可兑换一次。过期可在微信引导中刷新。

在 SteamOS 用户服务的 maidong-deck 目录内同时部署 deck_lan.py、deck_mic.py 和 mic.js。用与系统 Python 版本相同的 pip 运行 `python -m pip install --only-binary=:all: --target miclibs aiortc==1.17.2`。依赖 openssl、pw-cat，首次激活时自动生成 private 目录。禁止发布或同步其中的私钥。系统 Python 升级后若模块无法加载，请按新版本重新安装依赖。

普通点歌继续走 18765，点「开启麦克风」会检测 18766 的 HTTPS。仅在可信家庭网络使用。安装前通过独立可信渠道核对下载文件的 SHA-256 与 Deck 上 `openssl x509 -in private/root.pem -noout -fingerprint -sha256` 的输出。不要仅凭同一网页显示的指纹信任证书。根证书会改变手机的系统信任，部分平台对根证书的名称限制处理不同。无需使用时请删除。如私钥泄漏，所有安装过的手机均应立即移除证书。不要开放公网访问。

重新检测通过后，点开启并授权录音。最多支持四部手机同时接入，音频经局域网 WebRTC 直达 SteamOS 默认输出，使用独立音量、静音和停止按钮，不录制音频。先降低音量，远离扬声器，避免啸叫。网络隔离、UDP 限制或不信任用户证书的浏览器可能导致不可用。关闭后应用继续保留普通点歌。

---

<p align="center">
  <img src="app/src/main/res/drawable-nodpi/ktv_logo.png" width="140" alt="麦动 KTV Logo">
</p>

<h1 align="center">麦动 KTV</h1>

<p align="center">面向 Android TV 与横屏点歌设备的本地 KTV 应用</p>

<p align="center">遥控器操作 · 歌曲检索 · 点播队列 · 下载管理 · 稳定播放</p>

## 📌 项目说明

> **本仓库（主）**：[http://ck.ac19.cn:6699/admin/maidong-ktv](http://ck.ac19.cn:6699/admin/maidong-ktv)
>
> **开源镜像（Gitee）**：[https://gitee.com/weishilong/maidong-ktv](https://gitee.com/weishilong/maidong-ktv)
>
> **内容框架来源**：[https://gitee.com/yangyachao-X/maidong-ktv](https://gitee.com/yangyachao-X/maidong-ktv)
>
> 本仓库基于上游「麦动 KTV」的界面与功能框架进行改造，并使用 **DSH（DeepSeek Harness）** 重写内核与数据源：重新实现曲库同步、歌曲源接入、设备认证、风控应对、远程日志与广告屏蔽等底层逻辑。上游框架的版权归原作者所有，本项目仅作学习与技术交流。

## ⚠️ 严正声明

本软件是**完全免费且公开源码**的个人学习与技术交流项目。

- **【禁止任何形式的营利性使用】**：本软件（包括源码和编译后的 APK）严禁任何商家或个人进行打包售卖、硬件预装、收费技术支持或商业运营。
- **【侵权必究】**：如果您是付费购买的本软件，说明您已被骗，请立即向平台举报商家并退款。
- 完整授权条款请参见项目根目录下的 [LICENSE](./LICENSE) 文件。

## 核心功能

- TV 遥控器全局导航，支持方向键、确认键、返回键和长按操作。
- 统一焦点反馈，按钮、列表、卡片、开关和弹窗均提供清晰的选中状态。
- 首页提供排行榜、歌名、歌星、常唱、收藏、分类和本地歌曲入口。
- 支持全网与本地歌曲检索、语种筛选、分页浏览和首字母键盘输入。
- 歌星页面支持头像标签分类和歌手歌曲浏览。
- 支持歌曲点播、批量点歌、置顶、收藏、取消收藏和文件管理。
- 已点、已唱和下载列表实时同步歌曲状态。
- 已下载歌曲直接加入队列；未下载歌曲完成下载后自动加入，不打断当前播放。
- 已点列表存在歌曲时自动开始播放，并在切歌后同步队列与播放状态。
- 手机扫码点歌（局域网 HTTP 服务 + 二维码）。

## 播放功能

- 使用 IJK 播放器处理本地与下载歌曲（双 ABI：arm64-v8a / armeabi-v7a）。
- 支持小窗播放与全屏播放，切换页面和执行点歌操作时保持视频连续播放。
- 支持播放、暂停、切歌、重唱、进度显示和拖动。
- 支持原唱与伴唱切换，并保持当前播放或暂停状态。
- 支持歌曲片头信息、播放提示和暂停常驻提示。
- 支持视频比例、自动全屏和音画同步设置。

## 内核与数据源（DSH 重写部分）

- **曲库**：统一走**官方 Muse 同步**（`mconn.cherryonline.cn` `mls-api/v1/sqlite/sync`，RSA 登录 + 增量文件校验），不再依赖代码托管仓库承载数据库。
- **歌曲源**：接入 `w.w345.my`（`i.php` 取 token → `do.php` 解析播放地址），固定设备标识并复刻签名算法；广告/错号资源（如返回 `wb66.cn/.../719.ts` 或文件名与 musicno 不一致）会被拦截并重试。
- **风控应对**：源对陌生出口 IP 存在试用窗口（约 10 分钟，403"检测到异常行为"），App 检测到 403 后弹窗提示更换公网 IP；同 token 退避重试，不放大请求量。
- **JS 热更新**：歌曲接口逻辑在 `app/src/main/assets/mobile/ktv_api.js`，安装后从本仓库自动拉取兼容版本（须保留 `KTV_BRIDGE_API: 8` 标记）。
- **应用更新**：以 Gitea Release 标签作为版本号（如 `1.3.0`），Release 需附带一个 `.apk` 附件；仅当标签高于当前 `BuildConfig.VERSION_NAME` 时提示下载。

## 🔧 编译教程

### 1. 环境要求

| 项目 | 要求 |
|---|---|
| JDK | OpenJDK **17** |
| Android SDK | `compileSdk 35`、`minSdk 21`、`targetSdk 25` |
| Gradle | 使用仓库自带 wrapper（**8.13**），无需单独安装 |
| 构建系统 | Linux / macOS / Windows（命令行） |

### 2. 准备 Android SDK

安装 `platforms;android-35`、`build-tools`（≥ 34）与平台工具，并接受许可：

```bash
export ANDROID_HOME=/path/to/android-sdk
export ANDROID_SDK_ROOT=$ANDROID_HOME
yes | sdkmanager --licenses > /dev/null
sdkmanager "platforms;android-35" "build-tools;35.0.0" "platform-tools"
```

### 3. 配置签名密钥

`app/build.gradle` 的 release 签名默认读取仓库外相对路径的密钥：

```groovy
storeFile file("../../ktv_keystore.jks")
storePassword "123456"
keyAlias "ktv"
keyPassword "123456"
```

即密钥位于仓库根目录的上一级（`<项目根>/../ktv_keystore.jks`）。若没有该密钥，可用 keytool 生成并放到对应位置（或直接改 `app/build.gradle` 中的路径与口令）：

```bash
keytool -genkeypair -v \
  -keystore ../ktv_keystore.jks \
  -alias ktv -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass 123456 -keypass 123456 \
  -dname "CN=Maidong KTV, OU=Dev, O=Maidong, L=Beijing, ST=Beijing, C=CN"
```

> 若只想快速跑通、不关心签名，可把 `app/build.gradle` 的 `signingConfigs.release` 临时替换为 `signingConfigs.debug`。

### 4. 执行编译

```bash
# 仓库根目录
cd maidong-ktv

export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64   # 按本机实际 JDK 路径调整
export ANDROID_HOME=/path/to/android-sdk
export ANDROID_SDK_ROOT=$ANDROID_HOME

./gradlew assembleRelease
```

首次运行会自动下载 Gradle 8.13 与依赖，耗时取决于网络。构建成功后在：

```
app/build/outputs/apk/release/app-release.apk
```

产物为已签名的 release APK，包含 `armeabi-v7a` 与 `arm64-v8a` 双 ABI。

### 5. 安装到设备

```bash
adb install -r app/build/outputs/apk/release/app-release.apk
```

首次启动会自动初始化曲库（官方 Muse 同步，需联网）；播放歌曲时由 `ktv_api.js` 实时解析 `w.w345.my` 播放地址并下载到本地。

### 6. 常见问题

- **曲库初始化失败**：检查设备网络能否访问 `mconn.cherryonline.cn`；已在设置页提供「重置数据库」。
- **点歌报 403 / 无播放地址**：多为歌曲源对当前公网 IP 的试用窗口到期，重启光猫/路由器更换公网 IP 后恢复。
- **热更新脚本不生效**：确认远端 `ktv_api.js` 保留 `KTV_BRIDGE_API: 8` 标记，否则内置版本优先。
- **想改签名/ABI**：编辑 `app/build.gradle` 的 `signingConfigs` 与 `ndk.abiFilters` 后重新编译。

## 项目结构

```
maidong-ktv/
├── app/
│   ├── src/main/java/com/local/ktv/   # Kotlin 源码
│   │   ├── MainActivity.kt            # 主界面 / 播放 / 下载编排
│   │   ├── MuseDbSync.kt              # 官方曲库同步
│   │   ├── MuseDatabase.kt            # 曲库访问
│   │   ├── KtvJsBridge.kt             # JS 桥(HTTP/RSA/热更新)
│   │   ├── MiliLog.kt                 # 远程日志上报(GlogCenter)
│   │   └── SongOkDownloadManager.kt   # 下载管理
│   ├── src/main/assets/mobile/ktv_api.js   # 歌曲源逻辑(热更新)
│   └── src/main/res/                  # 资源 / 证书
├── tools/                             # 辅助脚本
├── build.gradle / settings.gradle
└── gradlew
```

## 免责声明

本项目仅用于个人学习与技术交流。请遵守所在地区法律法规，尊重上游作者版权与歌曲版权；请勿将本软件用于任何商业或侵权用途。
