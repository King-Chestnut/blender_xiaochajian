# -*- coding: utf-8 -*-
"""快捷键小抄 — Blender add-on.

1) 3D 视图侧栏（N 面板）里列出快捷键，可搜索；
2) 勾选后可在视口左上角按当前模式叠加显示（HUD）。
"""

import os
import re
import time

import bpy
import blf

bl_info = {
    "name": "快捷键小抄 (Shortcut Cheatsheet)",
    "author": "小蓝",
    "version": (1, 12, 1),
    "blender": (4, 0, 0),
    "location": "3D 视图 > 侧栏 (N) > 小抄",
    "description": "侧栏快捷键清单 + 视口内按模式叠加显示",
    "category": "Interface",
}

GROUPS = [
    ("通用", [
        ("G / R / S", "移动 / 旋转 / 缩放"),
        ("G 后 X Y Z", "约束单轴 + 精确数值"),
        ("按住 Shift / Ctrl", "微调 / 吸附"),
        ("Shift+D / Alt+D", "复制 / 关联复制"),
        ("Ctrl+J", "合并物体"),
        ("Alt+G / R / S", "清除位置/旋转/缩放"),
        ("Ctrl+A", "应用变换"),
        ("F2 / F9", "重命名 / 上一步参数"),
        ("Ctrl+Z", "撤销"),
        ("Ctrl+Shift+Z", "重做"),
        ("Esc", "取消当前操作"),
        ("Z", "着色模式（再按 1 线框）"),
        ("Shift+A", "添加"),
        ("N / T", "侧栏 / 工具栏"),
        ("Ctrl+Space", "最大化当前区域"),
        ("/", "单独显示（局部视图）"),
        ("Home", "看全部"),
    ]),
    ("物体模式", [
        ("Shift+A", "添加物体"),
        ("Ctrl+1 / 2 / 3", "快速加细分级别"),
        ("M", "移动到集合"),
        ("H / Alt+H", "隐藏 / 显示全部"),
        ("Shift+H", "隐藏未选中"),
        ("Shift+C", "游标归位并看全部"),
        ("Shift+右键", "设置游标位置"),
    ]),
    ("编辑模式", [
        ("E", "挤出（可接轴向）"),
        ("I", "内插面（II 各自内插）"),
        ("Ctrl+B", "倒角"),
        ("Ctrl+R", "循环切割（滚轮加段）"),
        ("K", "切割（Knife）"),
        ("M / P", "合并顶点 / 分离"),
        ("Ctrl+E / V / F", "边 / 点 / 面菜单"),
        ("Alt+左键", "选循环边"),
        ("L / Ctrl+L", "选相连元素 / 扩展"),
        ("O", "比例编辑开关"),
        ("U", "UV 展开菜单"),
        ("Shift+E", "边折痕"),
    ]),
    ("视图导航", [
        ("中键拖动", "旋转视角"),
        ("Shift+中键", "平移视角"),
        ("滚轮", "缩放"),
        ("小键盘 1 / 3 / 7", "前 / 右 / 顶视图"),
        ("小键盘 5", "透视 / 正交切换"),
        ("小键盘 0", "摄像机视角"),
        ("小键盘 .", "聚焦选中"),
        ("Ctrl+Alt+Q", "四视图"),
    ]),
    ("节点与材质", [
        ("Shift+A", "添加节点"),
        ("F", "连接选中的两个节点"),
        ("M", "静音 / 恢复节点"),
        ("Ctrl+G", "选中节点打组"),
        ("Home", "全览所有节点"),
    ]),
]

MODE_GROUP = {
    "OBJECT": "物体模式",
    "EDIT_MESH": "编辑模式",
    "EDIT_CURVE": "编辑模式",
    "EDIT_SURFACE": "编辑模式",
    "EDIT_ARMATURE": "编辑模式",
    "EDIT_TEXT": "编辑模式",
}

_handle = None
_kmi = None
_font_id = None
_font_tried = False

_FONT_CANDIDATES = [
    os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "simhei.ttf"),
    os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "msyh.ttc"),
    os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "Deng.ttf"),
]


def _log(msg):
    try:
        print("[快捷键小抄]", msg)
    except Exception:
        pass


def _get_font():
    global _font_id, _font_tried
    if _font_tried:
        return _font_id
    _font_tried = True
    for path in _FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                fid = blf.load(path)
                if fid is not None and fid >= 0:
                    _font_id = fid
                    _log("字体已加载: %s" % path)
                    return _font_id
            except Exception as exc:
                _log("字体加载失败 %s: %s" % (path, exc))
    _log("没有可用中文字体，退回内置字体")
    _font_id = 0
    return _font_id


def _mode_label(context):
    return MODE_GROUP.get(context.mode, "通用")


def _overlay_items(context):
    label = _mode_label(context)
    if label == "通用":
        for name, items in GROUPS:
            if name == "通用":
                return items
        return []
    for name, items in GROUPS:
        if name == label:
            return items
    return []


def _draw_box(box, alpha=0.72):
    import gpu
    from gpu_extras.batch import batch_for_shader

    x1, y1, x2, y2 = box
    shader = gpu.shader.from_builtin('UNIFORM_COLOR')
    batch = batch_for_shader(
        shader, 'TRIS',
        {"pos": [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]},
        indices=[(0, 1, 2), (0, 2, 3)],
    )
    gpu.state.blend_set('ALPHA')
    shader.uniform_float("color", (0.06, 0.06, 0.07, alpha))
    batch.draw(shader)
    gpu.state.blend_set('NONE')


def _text_scale():
    try:
        v = int(getattr(bpy.context.scene, "cheatsheet_text_opacity", 100))
    except Exception:
        v = 100
    return max(0, min(100, v)) / 100.0


def _text(font_id, x, y, s, rgba):
    a = rgba[3] * _text_scale()
    blf.color(font_id, 0.0, 0.0, 0.0, min(0.85, a + 0.2))
    blf.position(font_id, x + 1.5, y - 1.5, 0)
    blf.draw(font_id, s)
    blf.color(font_id, rgba[0], rgba[1], rgba[2], a)
    blf.position(font_id, x, y, 0)
    blf.draw(font_id, s)


_MOD_KEYS = {
    "LEFT_SHIFT", "RIGHT_SHIFT", "LEFT_CTRL", "RIGHT_CTRL",
    "LEFT_ALT", "RIGHT_ALT", "LEFT_OSKEY", "RIGHT_OSKEY",
}
_NUM_TOKENS = {
    "ZERO": "0", "ONE": "1", "TWO": "2", "THREE": "3", "FOUR": "4",
    "FIVE": "5", "SIX": "6", "SEVEN": "7", "EIGHT": "8", "NINE": "9",
}
_hint = {"chord": "", "curated": [], "native": []}
_passive = {"chord": "", "curated": [], "native": [], "ts": 0.0}
_mod = {"name": "", "rows": [], "ts": 0.0, "down": False}
_passive_kmi = []
_passive_tried = False

_PASSIVE_KEYS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + [
    "ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE",
]


def _key_chord(event):
    parts = []
    if event.ctrl:
        parts.append("Ctrl")
    if event.shift:
        parts.append("Shift")
    if event.alt:
        parts.append("Alt")
    if event.type in _MOD_KEYS:
        return "+".join(parts)
    parts.append(_NUM_TOKENS.get(event.type, event.type))
    return "+".join(parts)


def _curated_for(token):
    out = []
    for _name, items in GROUPS:
        for key, desc in items:
            parts = [p for p in re.split(r'[^A-Z0-9]+', key.upper()) if p]
            if token in parts or token in key.upper():
                out.append((key, desc))
    return out[:5]


def _native_bindings(key_type, mode_label):
    res = []
    try:
        kc = bpy.context.window_manager.keyconfigs.user
    except Exception:
        return res
    wanted = {"3D View", "Object Mode", "Mesh", "Sculpt", "UV Editor"}
    if mode_label == "物体模式":
        wanted.discard("Mesh")
    for km in kc.keymaps:
        if km.name not in wanted:
            continue
        for kmi in km.keymap_items:
            if (kmi.type or "") != key_type:
                continue
            label = kmi.name or kmi.idname
            if label and label not in res:
                res.append(label)
        if len(res) >= 4:
            break
    return res[:4]


def _draw_text_block(font_id, region, scale, base, lines):
    line_h = int(base * 1.6)
    x = int(max(0, int(getattr(bpy.context.scene, "cheatsheet_offset_x", 73))) * scale)
    y = region.height - int(max(0, int(getattr(bpy.context.scene, "cheatsheet_offset_y", 116))) * scale) - base
    try:
        blf.size(font_id, base)
    except TypeError:
        blf.size(font_id, base, 72)
    try:
        alpha = max(0, min(100, int(getattr(bpy.context.scene, "cheatsheet_opacity", 72)))) / 100.0
        w = max(blf.dimensions(font_id, t)[0] for t, _c in lines)
        box = [x - 8, y - base * 0.4 - line_h * (len(lines) - 1) - 6, x + w + 14, y + base * 1.35]
        _draw_box(box, alpha)
    except Exception:
        pass
    for text, color in lines:
        _text(font_id, x, y, text, color)
        y -= line_h


def _modifier_rows(mod_name, mode_label):
    rows = []
    upper = mod_name.upper()
    for _name, items in GROUPS:
        for key, desc in items:
            if upper in key.upper() and len(rows) < 6:
                rows.append((key, desc))
    try:
        kc = bpy.context.window_manager.keyconfigs.user
    except Exception:
        kc = None
    if kc:
        wanted = {"3D View", "Object Mode", "Mesh"}
        if mode_label == "物体模式":
            wanted.discard("Mesh")
        seen = set()
        for km in kc.keymaps:
            if km.name not in wanted:
                continue
            for kmi in km.keymap_items:
                flag = {"SHIFT": kmi.shift, "CTRL": kmi.ctrl, "ALT": kmi.alt}.get(upper)
                if not flag:
                    continue
                if (kmi.type or "") in _MOD_KEYS:
                    continue
                label = kmi.name or kmi.idname
                if not label or label in seen:
                    continue
                seen.add(label)
                key_txt = "%s+%s" % (mod_name, _NUM_TOKENS.get(kmi.type, kmi.type))
                rows.append((key_txt, label))
                if len(rows) >= 12:
                    break
            if len(rows) >= 12:
                break
    return rows[:12]


def _mode_switch_hint(context):
    m = context.mode
    if m == 'OBJECT':
        return "Tab  进入编辑模式"
    if m in {"EDIT_MESH", "EDIT_CURVE", "EDIT_SURFACE", "EDIT_ARMATURE", "EDIT_TEXT"}:
        return "Tab  回到物体模式"
    return "Tab  切换物体 / 编辑模式"


def _draw_modifier(font_id, region, scale, base, scene):
    mode = _mode_label(bpy.context)
    lines = [("按住 %s · %s" % (_mod["name"], mode), (0.55, 0.85, 0.65, 1.0))]
    if not _mod["rows"]:
        lines.append(("这个键没有可列出的组合", (0.7, 0.7, 0.74, 0.9)))
    for key_txt, desc in _mod["rows"]:
        lines.append(("%s   %s" % (key_txt, desc), (0.85, 0.88, 0.9, 0.95)))
    lines.append((_mode_switch_hint(bpy.context), (0.62, 0.72, 0.85, 0.9)))
    _draw_text_block(font_id, region, scale, base, lines)


def _draw_hint(font_id, region, scale, base, scene, state, prefix):
    mode = _mode_label(bpy.context)
    lines = [("%s · %s" % (prefix, mode), (0.95, 0.72, 0.30, 1.0))]
    if not state["chord"]:
        lines.append(("按任意键查看它的作用，Esc 退出", (0.85, 0.85, 0.88, 0.95)))
        _draw_text_block(font_id, region, scale, base, lines)
        return
    lines.append(("按键  " + state["chord"], (1.0, 1.0, 1.0, 0.98)))
    if state["curated"]:
        for key, desc in state["curated"]:
            lines.append(("%s   %s" % (key, desc), (0.80, 0.80, 0.85, 0.95)))
    else:
        lines.append(("小抄里没有这条", (0.62, 0.62, 0.66, 0.9)))
    if state["native"]:
        lines.append(("原生绑定", (0.55, 0.72, 1.0, 0.95)))
        for name in state["native"]:
            lines.append(("· " + name, (0.72, 0.82, 1.0, 0.9)))
    if prefix == "按键查询":
        lines.append((_mode_switch_hint(bpy.context), (0.62, 0.72, 0.85, 0.9)))
        lines.append(("Esc 退出", (0.6, 0.6, 0.65, 0.9)))
    _draw_text_block(font_id, region, scale, base, lines)


def _draw_hud():
    try:
        context = bpy.context
        scene = getattr(context, "scene", None)
        if scene is None:
            return
        if not (getattr(scene, "cheatsheet_overlay", False)
                or getattr(scene, "cheatsheet_hint_mode", False)):
            return
        region = getattr(context, "region", None)
        if region is None or region.type != 'WINDOW':
            return

        font_id = _get_font()
        if font_id is None or font_id < 0:
            return

        try:
            scale = context.preferences.system.ui_scale
        except Exception:
            scale = 1.0

        base = int(max(10, int(getattr(scene, "cheatsheet_overlay_size", 15))) * scale)
        if getattr(scene, "cheatsheet_hint_mode", False):
            _draw_hint(font_id, region, scale, base, scene, _hint, "按键查询")
            return
        hold = max(0.2, float(getattr(scene, "cheatsheet_hint_hold", 0.2)))
        if (getattr(scene, "cheatsheet_passive", False)
                and _passive["chord"]
                and (time.time() - _passive["ts"]) < hold):
            _draw_hint(font_id, region, scale, base, scene, _passive, "按键提示")
            return
        if (getattr(scene, "cheatsheet_passive", False)
                and _mod["name"]
                and (_mod["down"] or (time.time() - _mod["ts"]) < hold)):
            _draw_modifier(font_id, region, scale, base, scene)
            return
        mode_name = _mode_label(context)
        title = "小抄 · " + mode_name
        rows = [("item", k, d) for k, d in _overlay_items(context)]
        if mode_name != "通用" and getattr(scene, "cheatsheet_show_general", True):
            general = []
            for gname, gitems in GROUPS:
                if gname == "通用":
                    general = gitems
                    break
            if general:
                rows.append(("head", "通用", ""))
                rows.extend(("item", k, d) for k, d in general)
        if not rows:
            return

        avail = region.height - int(70 * scale)
        line_h = int(base * 1.6)
        max_rows = max(4, avail // max(1, line_h))
        clipped = len(rows) > max_rows - 3
        if clipped:
            rows = rows[: max(3, max_rows - 4)]

        try:
            blf.size(font_id, base)
        except TypeError:
            blf.size(font_id, base, 72)

        pad_x = int(max(0, int(getattr(scene, "cheatsheet_offset_x", 73))) * scale)
        pad_y = int(max(0, int(getattr(scene, "cheatsheet_offset_y", 116))) * scale)
        x = pad_x
        y = region.height - pad_y - base

        try:
            alpha = max(0, min(100, int(getattr(scene, "cheatsheet_opacity", 72)))) / 100.0
            w = blf.dimensions(font_id, title)[0]
            for kind, k, d in rows:
                txt = ("— %s —" % k) if kind == "head" else (k + "  " + d)
                w = max(w, blf.dimensions(font_id, txt)[0])
            w = max(w, blf.dimensions(font_id, _mode_switch_hint(context))[0])
            box = [x - 8, y - base * 0.4 - line_h * (len(rows) + 2) - 6,
                   x + w + 14, y + base * 1.35]
            _draw_box(box, alpha)
        except Exception:
            pass

        _text(font_id, x, y, title, (0.95, 0.72, 0.30, 1.0))
        y -= line_h
        _text(font_id, x, y, _mode_switch_hint(context), (0.62, 0.72, 0.85, 0.9))
        y -= line_h
        for kind, k, d in rows:
            if kind == "head":
                _text(font_id, x, y, "— %s —" % k, (0.95, 0.72, 0.30, 0.9))
            else:
                _text(font_id, x, y, k, (1.0, 1.0, 1.0, 0.95))
                kw = blf.dimensions(font_id, k)[0]
                _text(font_id, x + kw + int(10 * scale), y, d, (0.78, 0.78, 0.82, 0.95))
            y -= line_h
        if clipped:
            _text(font_id, x, y, "…（完整清单看侧栏）", (0.62, 0.62, 0.66, 0.9))
    except Exception as exc:
        _log("绘制出错: %s" % exc)


def _tag_redraw():
    try:
        for win in bpy.context.window_manager.windows:
            screen = getattr(win, "screen", None)
            if not screen:
                continue
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    area.tag_redraw()
    except Exception:
        pass


def _tick():
    _tag_redraw()
    _ensure_passive()
    return 0.8


def _ensure_passive():
    """启动后补装监听键位：register() 执行时 keyconfigs.addon 可能还没就绪。"""
    global _passive_tried
    if _passive_kmi or _passive_tried:
        return
    try:
        scene = bpy.context.scene
        if scene is None or not getattr(scene, "cheatsheet_passive", False):
            return
        kc = bpy.context.window_manager.keyconfigs.addon
        if not kc:
            return
        _install_passive()
        _passive_tried = True
    except Exception:
        pass


def _matches(key, desc, needle):
    if not needle:
        return True
    n = needle.lower()
    return n in key.lower() or n in desc.lower()


class VIEW3D_PT_shortcut_cheatsheet(bpy.types.Panel):
    bl_label = "快捷键小抄"
    bl_idname = "VIEW3D_PT_shortcut_cheatsheet"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "小抄"

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        needle = getattr(scene, "cheatsheet_search", "") or ""

        top = layout.row()
        top.prop(scene, "cheatsheet_overlay", text="视口中显示")
        top.operator("cheatsheet.selfcheck", text="", icon='CONSOLE')
        layout.prop(scene, "cheatsheet_show_general", text="视口中显示通用")

        hint_row = layout.row()
        hint_row.operator("cheatsheet.hint_mode", text="按键查询模式", icon='QUESTION')
        layout.prop(scene, "cheatsheet_passive", text="工作时监听（不吞键）")
        layout.prop(scene, "cheatsheet_hint_hold", text="提示停留（秒）")
        if scene.cheatsheet_hint_mode:
            layout.label(text="输入中：按键只显示说明，Esc 退出", icon='INFO')
        if scene.cheatsheet_overlay or scene.cheatsheet_hint_mode:
            row = layout.row(align=True)
            row.prop(scene, "cheatsheet_overlay_size", text="字号")
            row = layout.row(align=True)
            row.prop(scene, "cheatsheet_offset_x", text="X")
            row.prop(scene, "cheatsheet_offset_y", text="Y")
            row.label(text="像素")
            layout.prop(scene, "cheatsheet_opacity", text="底板透明度 %", slider=True)
            layout.prop(scene, "cheatsheet_text_opacity", text="文字透明度 %", slider=True)

        row = layout.row()
        row.prop(scene, "cheatsheet_search", text="", icon='VIEWZOOM')

        active = MODE_GROUP.get(context.mode, "")
        shown = ["通用", "视图导航"]
        if active and active not in shown:
            shown.insert(1, active)

        any_hit = False
        for name, items in GROUPS:
            if name not in shown and not needle:
                continue
            hits = [(k, d) for k, d in items if _matches(k, d, needle)]
            if not hits:
                continue
            any_hit = True
            box = layout.box()
            header = box.row()
            header.label(text=name, icon='KEYFRAME')
            col = box.column(align=True)
            for key, desc in hits:
                split = col.split(factor=0.40)
                split.row().label(text=key)
                split.row().label(text=desc)

        if not any_hit:
            layout.label(text="没有匹配的快捷键", icon='ERROR')

        layout.separator()
        layout.label(text="提示：悬停按钮也能看快捷键", icon='INFO')


class CHEATSHEET_OT_selfcheck(bpy.types.Operator):
    bl_idname = "cheatsheet.selfcheck"
    bl_label = "自检"
    bl_description = "把叠加显示的状态打印到系统控制台"

    def execute(self, context):
        scene = context.scene
        _log("—— 自检 ——")
        _log("版本 %s" % (bl_info["version"],))
        _log("叠加开关 = %s" % (getattr(scene, "cheatsheet_overlay", None),))
        _log("字号 = %s" % (getattr(scene, "cheatsheet_overlay_size", None),))
        _log("HUD 处理器 = %s" % ("已注册" if _handle else "未注册",))
        _log("字体 id = %s" % (_get_font(),))
        _log("当前模式 = %s -> %s" % (context.mode, _mode_label(context)))
        _log("条目数 = %s" % (len(_overlay_items(context)),))
        self.report({'INFO'}, "状态已打印到系统控制台")
        return {'FINISHED'}


def _on_overlay_toggle(self, context):
    try:
        for win in bpy.context.window_manager.windows:
            screen = getattr(win, "screen", None)
            if not screen:
                continue
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    area.tag_redraw()
        _log("叠加显示：%s" % ("开" if self.cheatsheet_overlay else "关",))
    except Exception:
        pass


class CHEATSHEET_OT_hint_mode(bpy.types.Operator):
    bl_idname = "cheatsheet.hint_mode"
    bl_label = "按键查询模式"
    bl_description = "进入按键查询：按任意键查看它的作用（临时吞掉按键），Esc 退出"

    def invoke(self, context, event):
        area = getattr(context, "area", None)
        if area is None or area.type != 'VIEW_3D':
            self.report({'WARNING'}, "请在 3D 视图里使用")
            return {'CANCELLED'}
        context.scene.cheatsheet_hint_mode = True
        _hint["chord"] = ""
        _hint["curated"] = []
        _hint["native"] = []
        context.window_manager.modal_handler_add(self)
        _log("按键查询：开")
        _tag_redraw()
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        scene = context.scene
        if event.type == 'ESC':
            scene.cheatsheet_hint_mode = False
            _log("按键查询：关")
            _tag_redraw()
            return {'FINISHED'}
        if event.value != 'PRESS':
            return {'RUNNING_MODAL'}
        if event.type in _MOD_KEYS:
            _hint["chord"] = _key_chord(event)
            _tag_redraw()
            return {'RUNNING_MODAL'}
        token = _NUM_TOKENS.get(event.type, event.type)
        _hint["chord"] = _key_chord(event)
        _hint["curated"] = _curated_for(token)
        _hint["native"] = _native_bindings(event.type, _mode_label(context))
        _tag_redraw()
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        try:
            context.scene.cheatsheet_hint_mode = False
        except Exception:
            pass


class CHEATSHEET_OT_modifier_key(bpy.types.Operator):
    bl_idname = "cheatsheet.modifier_key"
    bl_label = "修饰键提示"
    mod_name: bpy.props.StringProperty()
    down: bpy.props.BoolProperty()

    def execute(self, context):
        if self.down:
            _mod["name"] = self.mod_name
            _mod["rows"] = _modifier_rows(self.mod_name, _mode_label(context))
            _mod["down"] = True
        else:
            _mod["down"] = False
        _mod["ts"] = time.time()
        _tag_redraw()
        return {'PASS_THROUGH'}


class CHEATSHEET_OT_passive_key(bpy.types.Operator):
    bl_idname = "cheatsheet.passive_key"
    bl_label = "按键提示（后台）"
    bl_description = "后台记录按键并给出提示，不拦截原本功能"
    key_type: bpy.props.StringProperty()

    def execute(self, context):
        token = _NUM_TOKENS.get(self.key_type, self.key_type)
        _passive["chord"] = self.key_type
        _passive["curated"] = _curated_for(token)
        _passive["native"] = _native_bindings(self.key_type, _mode_label(context))
        _passive["ts"] = time.time()
        _tag_redraw()
        return {'PASS_THROUGH'}


def _install_passive():
    global _passive_kmi
    if _passive_kmi:
        return
    try:
        kc = bpy.context.window_manager.keyconfigs.addon
        if not kc:
            return
        km = kc.keymaps.new(name='3D View', space_type='VIEW_3D')
        for key in _PASSIVE_KEYS:
            try:
                kmi = km.keymap_items.new(CHEATSHEET_OT_passive_key.bl_idname, key, 'PRESS')
                kmi.properties.key_type = key
                _passive_kmi.append((km, kmi))
            except Exception as exc:
                _log("监听键注册失败 %s: %s" % (key, exc))
        for ktype, mod_name in (("LEFT_SHIFT", "Shift"), ("RIGHT_SHIFT", "Shift"),
                                ("LEFT_CTRL", "Ctrl"), ("RIGHT_CTRL", "Ctrl"),
                                ("LEFT_ALT", "Alt"), ("RIGHT_ALT", "Alt")):
            for value, is_down in (("PRESS", True), ("RELEASE", False)):
                try:
                    kmi = km.keymap_items.new(CHEATSHEET_OT_modifier_key.bl_idname, ktype, value)
                    kmi.properties.mod_name = mod_name
                    kmi.properties.down = is_down
                    _passive_kmi.append((km, kmi))
                except Exception as exc:
                    _log("修饰键注册失败 %s/%s: %s" % (ktype, value, exc))
        _log("后台监听已开启：%d 个键" % len(_passive_kmi))
    except Exception as exc:
        _log("后台监听安装失败: %s" % exc)


def _remove_passive():
    global _passive_kmi, _passive_tried
    for km, kmi in _passive_kmi:
        try:
            km.keymap_items.remove(kmi)
        except Exception:
            pass
    _passive_kmi = []
    _passive_tried = False
    _log("后台监听已关闭")


def _on_passive_toggle(self, context):
    if self.cheatsheet_passive:
        _install_passive()
    else:
        _remove_passive()
    _tag_redraw()


CLASSES = (VIEW3D_PT_shortcut_cheatsheet, CHEATSHEET_OT_selfcheck,
           CHEATSHEET_OT_hint_mode, CHEATSHEET_OT_passive_key,
           CHEATSHEET_OT_modifier_key)


def register():
    bpy.types.Scene.cheatsheet_search = bpy.props.StringProperty(
        name="搜索", description="按快捷键或说明过滤", default="")
    bpy.types.Scene.cheatsheet_overlay = bpy.props.BoolProperty(
        name="视口中显示",
        description="在 3D 视图左上角按当前模式叠加显示快捷键",
        default=True,
        update=_on_overlay_toggle,
    )
    bpy.types.Scene.cheatsheet_overlay_size = bpy.props.IntProperty(
        name="字号", description="视口叠加文字大小", default=15, min=10, max=40)
    bpy.types.Scene.cheatsheet_offset_x = bpy.props.IntProperty(
        name="X", description="距视口左边的像素（会随界面缩放换算）", default=73, min=0, max=3000,
        update=_on_overlay_toggle)
    bpy.types.Scene.cheatsheet_offset_y = bpy.props.IntProperty(
        name="Y", description="距视口顶部的像素（会随界面缩放换算）", default=116, min=0, max=3000,
        update=_on_overlay_toggle)
    bpy.types.Scene.cheatsheet_hint_mode = bpy.props.BoolProperty(
        name="按键查询中", description="按键查询模式是否正在运行", default=False)
    bpy.types.Scene.cheatsheet_passive = bpy.props.BoolProperty(
        name="工作时监听", description="按任意键时提示它的作用，不拦截原本功能", default=True,
        update=_on_passive_toggle)
    bpy.types.Scene.cheatsheet_opacity = bpy.props.IntProperty(
        name="底板透明度", description="叠加显示底板的不透明度", default=72, min=0, max=100,
        update=_on_overlay_toggle)
    bpy.types.Scene.cheatsheet_text_opacity = bpy.props.IntProperty(
        name="文字透明度", description="叠加显示文字的不透明度", default=100, min=0, max=100,
        update=_on_overlay_toggle)
    bpy.types.Scene.cheatsheet_hint_hold = bpy.props.FloatProperty(
        name="提示停留", description="按键提示在松开后停留多少秒", default=0.2,
        min=0.2, max=10.0, soft_min=0.2, soft_max=5.0, step=10,
        update=_on_overlay_toggle)
    bpy.types.Scene.cheatsheet_show_general = bpy.props.BoolProperty(
        name="视口中显示通用", description="视口清单里是否附带通用快捷键", default=True,
        update=_on_overlay_toggle)

    for cls in CLASSES:
        bpy.utils.register_class(cls)

    global _handle, _kmi
    if _kmi is None:
        try:
            kc = bpy.context.window_manager.keyconfigs.addon
            if kc:
                km = kc.keymaps.new(name='3D View', space_type='VIEW_3D')
                _kmi = km.keymap_items.new(
                    CHEATSHEET_OT_hint_mode.bl_idname, 'H', 'PRESS', ctrl=True, shift=True)
                _log("热键已注册：Ctrl+Shift+H")
        except Exception as exc:
            _kmi = None
            _log("热键注册失败: %s" % exc)
    if _handle is None:
        try:
            _handle = bpy.types.SpaceView3D.draw_handler_add(
                _draw_hud, (), 'WINDOW', 'POST_PIXEL')
        except Exception as exc:
            _handle = None
            _log("HUD 处理器注册失败: %s" % exc)
    _log("已加载 v%s，HUD 处理器=%s" % (
        bl_info["version"], "已注册" if _handle else "未注册"))

    try:
        bpy.app.timers.register(_tick, first_interval=1.0, persistent=True)
    except Exception:
        pass

    try:
        if bpy.context.scene is not None and getattr(bpy.context.scene, "cheatsheet_passive", False):
            _ensure_passive()
    except Exception:
        pass


def unregister():
    global _handle, _kmi
    _remove_passive()
    if _kmi is not None:
        try:
            kc = bpy.context.window_manager.keyconfigs.addon
            for km in kc.keymaps:
                try:
                    km.keymap_items.remove(_kmi)
                except Exception:
                    pass
        except Exception:
            pass
        _kmi = None
    if _handle is not None:
        try:
            bpy.types.SpaceView3D.draw_handler_remove(_handle, 'WINDOW')
        except Exception:
            pass
        _handle = None
    try:
        bpy.app.timers.unregister(_tick)
    except Exception:
        pass
    for cls in CLASSES:
        bpy.utils.unregister_class(cls)
    for prop in ("cheatsheet_search", "cheatsheet_overlay", "cheatsheet_overlay_size",
                 "cheatsheet_offset_x", "cheatsheet_offset_y", "cheatsheet_hint_mode",
                 "cheatsheet_passive", "cheatsheet_opacity", "cheatsheet_text_opacity",
                 "cheatsheet_hint_hold", "cheatsheet_show_general"):
        if hasattr(bpy.types.Scene, prop):
            delattr(bpy.types.Scene, prop)


if __name__ == "__main__":
    register()
