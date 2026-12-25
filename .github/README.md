# 澄明设置 · Opal

面向网易版《我的世界》的横屏设置页。左栏搜索分类，右栏分组显示原生设置。开关和滑杆支持按压、拖动与回弹，数值和可用状态跟随游戏。

进入世界后按 **Esc → 游戏设置**。首次打开默认显示“显示与亮度”。试着拖动亮度滑杆，或在左栏搜索“声音”。点右上角“完成”返回暂停菜单。

这里的操作会修改实际设置。只想体验交互效果，可使用独立的 [液态玻璃控件库](https://github.com/Zhi-Ma-Hu-8848/liquid-glass-mc-addon)。

## 加载 1.0.0

1. 使用网易 Windows 基岩版 **3.10.0.448891**，选择 **OpenGL** 渲染引擎。
2. [下载源码包](https://github.com/Zhi-Ma-Hu-8848/opal-settings-mc-addon/archive/refs/heads/main.zip) 并解压，在开发环境为同一个世界加载 [行为包](../addon/behavior_pack/) 和 [资源包](../addon/resource_pack/)。
3. 打开游戏内设置。主菜单、暂停菜单、HUD 和背包保留原界面。

本模组与液态玻璃控件库都提供 `graphics_settings/post_process.json`，建议分开加载，避免覆盖。其他渲染引擎和移动设备尚未验证。

## 许可与致谢

项目原创部分采用 [MIT 许可](../LICENSE)，允许修改、再分发和商用。分发副本或实质性部分时，请保留版权和许可声明。单独打包 `addon/` 时，请一并附上根目录的 `LICENSE` 和 [THIRD_PARTY_NOTICES.txt](../THIRD_PARTY_NOTICES.txt)。

玻璃渲染和动效改编自 Bilal Abdullah Gürşen 的 [Liquid Glass](https://github.com/bilalgursen/liquid-glass/tree/eb79ea775ff7f099145a2731c4468dc756337fbf)，包内保留了[上游许可](../addon/resource_pack/LICENSE-liquid-glass.txt)。第三方声明列出了边缘折射、滚动数字和字形的来源与适用条款。

本项目由社区独立开发，与 Mojang、Microsoft 及网易均无隶属关系。
