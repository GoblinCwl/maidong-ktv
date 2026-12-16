# 麦动 Deck · Steam 图包

![麦动 Deck 整套素材预览](preview.png)

| 用途 | 素材 | 像素 | Steam grid 文件名 |
|---|---|---|---|
| 竖版封面 | [portrait.png](portrait.png) | 600 × 900 | `<AppID>p.png` |
| 横版封面 | [landscape.png](landscape.png) | 920 × 430 | `<AppID>.png` |
| 游戏详情页背景 | [hero.png](hero.png) | 3840 × 1240 | `<AppID>_hero.png` |
| 透明标志 | [logo.png](logo.png) | 1250 × 300 | `<AppID>_logo.png` |
| 应用图标 | [icon.png](icon.png) | 512 × 512 | `<AppID>_icon.png` |

可直接用 Steam 桌面客户端的自定义封面、背景和标志功能选取图片。手动部署时，退出 Steam，将五张素材按本机非 Steam 快捷方式的 AppID 重命名并放入 `userdata/<账户编号>/config/grid/`。标志建议固定在左下角，宽度 40%、高度 42%。在快捷方式属性中选择应用图标。

## 重新生成

[source/master.png](source/master.png) 是为本分支生成的麦克风与黑胶唱片底图。排版与图标由 [render.py](source/render.py) 绘制。安装 Python 3、librsvg 的 rsvg-convert、Noto Sans CJK SC 和 DejaVu Sans 后，在仓库根目录运行下列命令即可覆盖生成本目录的六张 PNG。

```sh
python3 artwork/steam/source/render.py
```

遵循项目的[非商用许可](../../LICENSE)。
