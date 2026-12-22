# ORBIT S6  /  First Play

ClawHunt #5627 · BB-0473/2730 · 条形音箱使用演示 · 单镜头 10 秒

[成片](07_output/First_Play.mp4) · [小样](08_preview/S01_proxy.mp4) · [首中尾联系表](08_preview/S01_contact.png) · [工程](01_project/Orbit_S6.blend) · [分镜表](shotlist.csv)

两侧夹具从桌面拾起音箱，移至圆台并松开。镜头推进到播放键，触头按下后，灯阵按 120 BPM 的节拍变化。乐句结束，音箱回到待机。第 54 帧为搬运高点，第 79 帧落座，第 113 帧按键到底，第 114 帧音乐开始，第 230 帧恢复待机。

## 修改与复现

使用 Blender 5.0.0，选择场景 `S01 • First play`。场景内有 5 个集合。第一个集合的 `S6   |   travel` 控制音箱位移。第二个集合含播放键和 41 个灯条。第三个集合的 `Pick rig` 控制夹具、伸缩与按压。后两个集合是布景、灯光、相机和对焦目标。时间轴标记对应动作节点。工程无自动执行脚本。按小键盘 0 可切换相机视图。

镜头以 1280 × 720、24 fps、Cycles 20 samples、OptiX 降噪和 AgX High Contrast 渲染。选择 CPU 或无 OptiX 的机器请改用 OpenImageDenoise，降噪细节可能变化。按 F12 预览单帧。原始渲染路径为 `//../04_render/S01/S01_`，Blender 的 Render Animation 会写入该路径。下方复渲脚本改写到单独的 `rerender/` 目录。

在复制出的工作副本根目录执行，确保 blender、python、ffmpeg 和 ffprobe 在 PATH 中。检查脚本和后期脚本使用 Python 3.12、NumPy 和 OpenCV。Blender 自带的 Python 可完成场景部分。无需外部插件。

```powershell
blender -b --factory-startup --disable-autoexec 01_project/Orbit_S6.blend --python-exit-code 1 -P 01_project/check_scene.py
blender -b --factory-startup --disable-autoexec 01_project/Orbit_S6.blend --python-exit-code 1 -P 01_project/render.py -- 197 197
python 05_edit/verify.py
```

如需复建源场景、重新合成声音和编码，可在另一份工作副本中执行以下命令。生成器将工程写到新目录 `rebuild/`。声音和编码脚本会更新副本中同名 WAV、MP4 和核对图，读取的图像是 `04_render/S01/`。原始哈希清单只适用于未修改版本。

```powershell
blender -b --factory-startup --python-exit-code 1 -P 01_project/build_scene.py -- save
python 05_edit/score.py 06_audio
python 05_edit/assemble.py
```

`05_edit/assemble.py` 是单镜剪辑与封装工程，没有单独的 NLE 工程。音轨在后期加入，源三维场景内无声音。画面严格按帧号排序，无调速或插帧。核对图左侧为源 PNG 的 8 位显示版，右侧为成片的同帧解码结果。联系表从左至右为 1、120、240 帧。

## 权利状态

[制作与权属记录](rights/authorization_DRAFT.md) 尚未签署。[素材清单](rights/BOM.csv) 与 [工程清单](manifest.json) 记录文件来源和范围。不得将这份草稿表述为已经生效的授权。
