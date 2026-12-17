# SteamOS 启动与手柄

适用于已安装麦动 Deck 和使用 Cage 的 Waydroid 启动器。需要 Python 3、xprop、xdotool、xdpyinfo、wlr-randr 以及当前用户可读的 /dev/input/js* 设备。

在本目录执行以下命令。补丁只给麦动增加启动分支，若预检失败请先对照本机启动脚本。

```sh
set -e
dir="$HOME/Android_Waydroid"
git -C "$dir" apply --check -p0 "$PWD/launcher.patch"
install -m755 launch-deck.sh maidong-pad.py "$dir/"
cp -n "$dir/Android_Waydroid_Cage.sh" "$dir/Android_Waydroid_Cage.sh.bak"
git -C "$dir" apply -p0 "$PWD/launcher.patch"
```

将该目录的 Android_Waydroid_Cage.sh 作为非 Steam 游戏添加，启动选项填 `STEAMDECL=1 com.local.ktv.deck`。在 Steam Input 选择「带摇杆的游戏手柄」。若快捷方式编号不同，请将 maidong-pad.py 中的 2840525477 改为本机快捷方式的 AppID，供游戏模式检查窗口焦点。

启动日志位于 `~/.cache/maidong-start.log`，按键转换日志位于 `~/.cache/maidong-pad.log`。
