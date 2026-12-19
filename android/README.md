# Android 版

把仓库根目录的 `Longshan.html` 和 `Longshan.glb` 封装成 Android 应用。应用使用系统 WebView 离线运行，固定横屏，不申请任何权限，保留原网页的触屏摇杆、步行/飞行、昼夜切换等操作。

- 应用名：龙山中学漫游
- 包名：com.dsh.longshan
- 版本：1.1（versionCode 2）
- 最低系统：Android 7.0

## 在 GitHub 上构建

仓库带有 `.github/workflows/android.yml`。推送修改后，或手动触发：

1. 打开仓库的 **Actions** 页面，选择 **Build Android APK**。
2. 等构建完成，在该次运行页面下载 **Longshan-Campus-APK** artifact。
3. 解压并安装里面的 `Longshan-Campus-v1.1.apk`。

需要长期发布时，可以把构建出的 APK 上传到 Releases。

## 本地构建

需要：

- JDK 17
- Python 3
- Android SDK，设置 `ANDROID_HOME` 或 `ANDROID_SDK_ROOT`，并安装 `platforms;android-34` 和 `build-tools;34.0.0`

```sh
bash android/build.sh
```

脚本会先运行 `android/tools/make_html.py`，读取仓库根目录的 `Longshan.html` 与 `Longshan.glb`，生成 `app/src/main/assets/` 下的网页和模型；这些生成文件不提交到仓库。随后脚本用 aapt2、javac、d8、zipalign、apksigner 生成并签名 APK，输出到 `android/build/Longshan-Campus-v1.1.apk`。

这个工程不需要 Gradle。手机端由系统 WebView 渲染，需要 WebView 支持 WebGL。

## 签名

`android/longshan.keystore` 是本地分发用的签名密钥（别名 `longshan`，store/key 密码都是 `android`）。保留它可以让 GitHub Actions 每次构建出的 APK 与已发布的 v1.1 签名一致，方便覆盖升级。它不是应用商店级密钥，请不要用于正式上架；如需公开上架，请换成自己的密钥并妥善保存。

图标由 `tools/make_icon.py` 根据 `views/sky.png` 生成（需要 Pillow）；生成后的 PNG 已提交，正常构建不需要运行它。
