# Blender 快捷键小抄 (Shortcut Cheatsheet)

一个给 Blender 用的中文快捷键提示插件：3D 视图侧栏里有完整清单，视口里还能浮着一块按当前模式变化的快捷键提示。

面向的场景很简单：刚开始学建模，快捷键记不住，抬头看清单比翻文档快。

## 下载

**最新版一键下载 → [shortcut_cheatsheet.zip](https://github.com/King-Chestnut/blender_xiaochajian/releases/latest/download/shortcut_cheatsheet.zip)**

历史版本在 [Releases](https://github.com/King-Chestnut/blender_xiaochajian/releases) 页。

## 功能

- **侧栏清单**：`N` 面板 → 「小抄」标签，按当前模式（物体 / 编辑）分组显示，支持搜索
- **视口叠加**：勾选「视口中显示」后，视图左上角常驻一块提示，切模式自动换内容
- **按键查询**：`Ctrl+Shift+H` 进入，按任意键显示它的作用（小抄说明 + Blender 原生绑定），`Esc` 退出
- **工作时监听**：勾选后边建模边提示，按 A–Z / 0–9 和 Shift / Ctrl / Alt 都会显示对应说明，不拦截原本操作
- **外观可调**：字号、XY 偏移、底板透明度、文字透明度、提示停留时长

## 安装

1. 下载 release 里的 `shortcut_cheatsheet-x.y.z.zip`
2. Blender → 编辑 → 偏好设置 → 插件 → 右上角下拉 → 从磁盘安装
3. 选中 zip，勾选启用（会出现在「旧式插件」分类里）
4. 回到 3D 视图按 `N`，侧栏出现「小抄」标签

## 快捷键

| 操作 | 按键 |
| --- | --- |
| 打开/关闭侧栏清单 | `N` |
| 进入按键查询 | `Ctrl+Shift+H` |
| 退出按键查询 | `Esc` |

## 兼容性

- Blender 4.0 及以上（在 5.1 上验证通过）
- Windows（中文叠加字体走系统黑体，其他平台会退回内置字体）

## 说明

- 「工作时监听」在启动后约一秒才注册键位（Blender 启动早期 keyconfig 还没就绪），属正常现象
- 按住鼠标中键转视角时按键不触发，因为此时 Blender 处于模态导航，任何插件都收不到键盘事件

## 许可

MIT
