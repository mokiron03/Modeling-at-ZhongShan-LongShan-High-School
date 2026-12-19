# 中山市龙山中学校园三维建模 | Modeling at ZhongShan LongShan High School

这是广东省中山市龙山中学的三维校园模型。可以从校门走进龙山书院，在院子里看主楼和雕像，也可以飞到校园上空，切换昼夜，看看教学楼和操场的全貌。

![龙山中学校园鸟瞰](views/sky.png)

## 建模范围

**高三区域做了较细致的建模**，包括主楼、东西翼楼、走廊、楼梯和天台。西翼楼二楼中间的一间教室还原了高三备考时的样子，课桌上堆着书和试卷，黑板旁挂着高考倒计时牌。

其余区域主要做了简单的建筑外立面，用来呈现校园布局。**目前没有做地形**，建筑尺寸和位置也可能与实景有出入。

## 开始漫游

下载仓库 ZIP 并解压，双击 `Longshan.html` 即可离线漫游。用鼠标转向，WASD 移动，F 切换步行和飞行。飞行时空格上升，Shift 下降，E 加速。按 N 切换昼夜，H 隐藏界面。详见[使用说明](使用说明.md)。

![夜间的操场和体育馆](views/flight-night.png)

## Android 手机版

`android/` 里是 Android 封装工程，交给 GitHub Actions 自动构建 APK。推送到 GitHub 后，在 **Actions** 页面运行 **Build Android APK**，完成后下载 **Longshan-Campus-APK** artifact 即可安装。需要本地构建时运行 `bash android/build.sh`，环境要求和说明见 [android/README.md](android/README.md)。

Android 版离线运行、不申请任何权限，固定横屏，保留网页版的触屏控制、步行/飞行和昼夜切换。

## 一起完善校园

`Longshan.glb` 是三维模型，`src/` 里有建模脚本、素材和漫游代码。欢迎大家在这个项目的基础上继续优化，补上地形、完善其他楼栋的内部空间，或根据记忆和照片修正细节。也欢迎通过 Issue 或 Pull Request 分享改进。
同时欢迎大家使用这个建模开发各种小游戏，进行二创等等。
