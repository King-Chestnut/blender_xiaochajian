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
    "version": (1, 16, 3),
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

EN = {
    "通用": "General",
    "物体模式": "Object Mode",
    "编辑模式": "Edit Mode",
    "视图导航": "Navigation",
    "节点与材质": "Nodes & Materials",
    "小抄": "Cheatsheet",
    "快捷键小抄": "Shortcut Cheatsheet",
    "按键查询": "Key Lookup",
    "按键提示": "Key Hint",
    "按键": "Key",
    "原生绑定": "Native binding",
    "小抄里没有这条": "not in the cheatsheet",
    "按任意键查看它的作用，Esc 退出": "Press any key to see what it does. Esc to exit",
    "这个键没有可列出的组合": "no combos to list for this key",
    "完整清单看侧栏": "see sidebar for the full list",
    "视口中显示": "Show in viewport",
    "视口中显示通用": "Show general section",
    "字号": "Font size",
    "像素": "px",
    "底板透明度 %": "Panel opacity %",
    "文字透明度 %": "Text opacity %",
    "提示停留（秒）": "Hint hold (s)",
    "工作时监听（不吞键）": "Listen while working",
    "按键查询模式": "Key lookup mode",
    "输入中：按键只显示说明，Esc 退出": "Capturing: keys only show hints, Esc to exit",
    "没有匹配的快捷键": "No matching shortcuts",
    "提示：悬停按钮也能看快捷键": "Tip: hover any button to see its shortcut",
    "Tab  进入编辑模式": "Tab  enter Edit Mode",
    "Tab  回到物体模式": "Tab  back to Object Mode",
    "Tab  切换物体 / 编辑模式": "Tab  toggle Object / Edit Mode",
    "移动 / 旋转 / 缩放": "Move / Rotate / Scale",
    "约束单轴 + 精确数值": "constrain axis + type value",
    "微调 / 吸附": "fine-tune / snap",
    "复制 / 关联复制": "duplicate / linked duplicate",
    "合并物体": "join objects",
    "清除位置/旋转/缩放": "clear location/rotation/scale",
    "应用变换": "apply transform",
    "重命名 / 上一步参数": "rename / last operator",
    "撤销": "undo",
    "重做": "redo",
    "取消当前操作": "cancel current action",
    "着色模式（再按 1 线框）": "shading pie (then 1 = wireframe)",
    "添加": "add",
    "侧栏 / 工具栏": "sidebar / toolbar",
    "最大化当前区域": "maximize area",
    "单独显示（局部视图）": "isolate (local view)",
    "看全部": "frame all",
    "添加物体": "add object",
    "快速加细分级别": "quick subdivision level",
    "移动到集合": "move to collection",
    "隐藏 / 显示全部": "hide / reveal all",
    "隐藏未选中": "hide unselected",
    "游标归位并看全部": "cursor to origin + frame all",
    "设置游标位置": "set cursor location",
    "挤出（可接轴向）": "extrude (then axis)",
    "内插面（II 各自内插）": "inset (II for individual)",
    "倒角": "bevel",
    "循环切割（滚轮加段）": "loop cut (wheel = segments)",
    "切割（Knife）": "knife",
    "合并顶点 / 分离": "merge / separate",
    "边 / 点 / 面菜单": "edge / vertex / face menu",
    "选循环边": "select edge loop",
    "选相连元素 / 扩展": "select linked / expand",
    "比例编辑开关": "toggle proportional editing",
    "UV 展开菜单": "UV unwrap menu",
    "边折痕": "edge crease",
    "旋转视角": "orbit",
    "平移视角": "pan",
    "缩放": "zoom",
    "前 / 右 / 顶视图": "front / right / top",
    "透视 / 正交切换": "perspective / ortho",
    "摄像机视角": "camera view",
    "聚焦选中": "frame selected",
    "四视图": "quad view",
    "添加节点": "add node",
    "连接选中的两个节点": "link selected nodes",
    "静音 / 恢复节点": "mute / unmute node",
    "选中节点打组": "group nodes",
    "全览所有节点": "frame all nodes",
    "…（完整清单看侧栏）": "…(full list in sidebar)",
    "按住 %s · %s": "Hold %s · %s",
    "语言": "UI lang",
    "跟随界面": "Follow UI",
}



JA = {
    "通用": "一般",
    "物体模式": "オブジェクトモード",
    "编辑模式": "編集モード",
    "视图导航": "ビュー操作",
    "节点与材质": "ノードとマテリアル",
    "小抄": "チートシート",
    "快捷键小抄": "ショートカットチートシート",
    "按键查询": "キー検索",
    "按键提示": "キーヒント",
    "按键": "キー",
    "原生绑定": "Blender 標準機能",
    "小抄里没有这条": "チートシートに未登録",
    "按任意键查看它的作用，Esc 退出": "任意のキーで機能を表示、Esc で終了",
    "这个键没有可列出的组合": "このキーの組み合わせはありません",
    "…（完整清单看侧栏）": "…（全リストはサイドバー）",
    "视口中显示": "ビューポートに表示",
    "视口中显示通用": "一般項目も表示",
    "字号": "サイズ",
    "像素": "px",
    "底板透明度 %": "背景の不透明度 %",
    "文字透明度 %": "文字の不透明度 %",
    "提示停留（秒）": "ヒント表示時間（秒）",
    "工作时监听（不吞键）": "作業中も監視（キーは通す）",
    "按键查询模式": "キー検索モード",
    "输入中：按键只显示说明，Esc 退出": "入力中：キーは説明のみ、Esc で終了",
    "没有匹配的快捷键": "一致する項目なし",
    "提示：悬停按钮也能看快捷键": "ヒント：ボタンにカーソルでも確認可",
    "语言": "UI lang",
    "跟随界面": "UI に合わせる",
    "按住 %s · %s": "%s 押下 · %s",
    "Tab  进入编辑模式": "Tab  編集モードへ",
    "Tab  回到物体模式": "Tab  オブジェクトモードへ",
    "Tab  切换物体 / 编辑模式": "Tab  モード切替",
    "移动 / 旋转 / 缩放": "移動 / 回転 / スケール",
    "约束单轴 + 精确数值": "軸拘束＋数値入力",
    "微调 / 吸附": "微調整 / スナップ",
    "复制 / 关联复制": "複製 / リンク複製",
    "合并物体": "オブジェクトを結合",
    "清除位置/旋转/缩放": "位置/回転/スケールをリセット",
    "应用变换": "トランスフォームを適用",
    "重命名 / 上一步参数": "名前変更 / 直前の設定",
    "撤销": "取り消し",
    "重做": "やり直し",
    "取消当前操作": "操作をキャンセル",
    "着色模式（再按 1 线框）": "シェーディング（1 でワイヤー）",
    "添加": "追加",
    "侧栏 / 工具栏": "サイドバー / ツールバー",
    "最大化当前区域": "現在の領域を最大化",
    "单独显示（局部视图）": "単独表示（ローカルビュー）",
    "看全部": "全体を表示",
    "添加物体": "オブジェクトを追加",
    "快速加细分级别": "細分割レベルを追加",
    "移动到集合": "コレクションへ移動",
    "隐藏 / 显示全部": "非表示 / すべて表示",
    "隐藏未选中": "選択以外を非表示",
    "游标归位并看全部": "カーソルを原点へ＋全体表示",
    "设置游标位置": "カーソル位置を設定",
    "挤出（可接轴向）": "押し出し（軸指定可）",
    "内插面（II 各自内插）": "インセット（II で個別）",
    "倒角": "ベベル",
    "循环切割（滚轮加段）": "ループカット（ホイールで本数）",
    "切割（Knife）": "ナイフ",
    "合并顶点 / 分离": "頂点結合 / 分離",
    "边 / 点 / 面菜单": "辺 / 頂点 / 面メニュー",
    "选循环边": "ループ辺を選択",
    "选相连元素 / 扩展": "連結を選択 / 拡張",
    "比例编辑开关": "プロポーショナル編集",
    "UV 展开菜单": "UV 展開メニュー",
    "边折痕": "辺のクリース",
    "旋转视角": "視点回転",
    "平移视角": "視点移動",
    "缩放": "ズーム",
    "前 / 右 / 顶视图": "正面 / 右 / 上面",
    "透视 / 正交切换": "透視 / 平行投影",
    "摄像机视角": "カメラ視点",
    "聚焦选中": "選択を拡大表示",
    "四视图": "4 分割ビュー",
    "添加节点": "ノードを追加",
    "连接选中的两个节点": "選択ノードを接続",
    "静音 / 恢复节点": "ミュート / 解除",
    "选中节点打组": "ノードをグループ化",
    "全览所有节点": "全ノードを表示",
}

ZH_HANT = {
    "通用": "一般",
    "物体模式": "物體模式",
    "编辑模式": "編輯模式",
    "视图导航": "視圖導覽",
    "节点与材质": "節點與材質",
    "小抄": "小抄",
    "快捷键小抄": "快速鍵小抄",
    "按键查询": "按鍵查詢",
    "按键提示": "按鍵提示",
    "按键": "按鍵",
    "原生绑定": "原生綁定",
    "小抄里没有这条": "小抄裡沒有這條",
    "按任意键查看它的作用，Esc 退出": "按任意鍵查看它的作用，Esc 退出",
    "这个键没有可列出的组合": "這個鍵沒有可列出的組合",
    "…（完整清单看侧栏）": "…（完整清單看側欄）",
    "视口中显示": "視口中顯示",
    "视口中显示通用": "視口中顯示一般",
    "字号": "字號",
    "像素": "像素",
    "底板透明度 %": "底板透明度 %",
    "文字透明度 %": "文字透明度 %",
    "提示停留（秒）": "提示停留（秒）",
    "工作时监听（不吞键）": "工作時監聽（不吞鍵）",
    "按键查询模式": "按鍵查詢模式",
    "输入中：按键只显示说明，Esc 退出": "輸入中：按鍵只顯示說明，Esc 退出",
    "没有匹配的快捷键": "沒有符合的快速鍵",
    "提示：悬停按钮也能看快捷键": "提示：懸停按鈕也能看快速鍵",
    "语言": "UI lang",
    "跟随界面": "跟隨介面",
    "按住 %s · %s": "按住 %s · %s",
    "Tab  进入编辑模式": "Tab  進入編輯模式",
    "Tab  回到物体模式": "Tab  回到物體模式",
    "Tab  切换物体 / 编辑模式": "Tab  切換物體 / 編輯模式",
    "移动 / 旋转 / 缩放": "移動 / 旋轉 / 縮放",
    "约束单轴 + 精确数值": "約束單軸 + 精確數值",
    "微调 / 吸附": "微調 / 吸附",
    "复制 / 关联复制": "複製 / 關聯複製",
    "合并物体": "合併物體",
    "清除位置/旋转/缩放": "清除位置/旋轉/縮放",
    "应用变换": "套用變換",
    "重命名 / 上一步参数": "重新命名 / 上一步參數",
    "撤销": "復原",
    "重做": "重做",
    "取消当前操作": "取消目前操作",
    "着色模式（再按 1 线框）": "著色模式（再按 1 線框）",
    "添加": "新增",
    "侧栏 / 工具栏": "側欄 / 工具列",
    "最大化当前区域": "最大化目前區域",
    "单独显示（局部视图）": "單獨顯示（局部視圖）",
    "看全部": "看全部",
    "添加物体": "新增物體",
    "快速加细分级别": "快速加細分級別",
    "移动到集合": "移至集合",
    "隐藏 / 显示全部": "隱藏 / 顯示全部",
    "隐藏未选中": "隱藏未選取",
    "游标归位并看全部": "游標歸位並看全部",
    "设置游标位置": "設定游標位置",
    "挤出（可接轴向）": "擠出（可接軸向）",
    "内插面（II 各自内插）": "內插面（II 各自內插）",
    "倒角": "倒角",
    "循环切割（滚轮加段）": "循環切割（滾輪加段）",
    "切割（Knife）": "切割（Knife）",
    "合并顶点 / 分离": "合併頂點 / 分離",
    "边 / 点 / 面菜单": "邊 / 點 / 面選單",
    "选循环边": "選循環邊",
    "选相连元素 / 扩展": "選相連元素 / 擴展",
    "比例编辑开关": "比例編輯開關",
    "UV 展开菜单": "UV 展開選單",
    "边折痕": "邊折痕",
    "旋转视角": "旋轉視角",
    "平移视角": "平移視角",
    "缩放": "縮放",
    "前 / 右 / 顶视图": "前 / 右 / 頂視圖",
    "透视 / 正交切换": "透視 / 正交切換",
    "摄像机视角": "攝影機視角",
    "聚焦选中": "聚焦選取",
    "四视图": "四視圖",
    "添加节点": "新增節點",
    "连接选中的两个节点": "連接選取的兩個節點",
    "静音 / 恢复节点": "靜音 / 恢復節點",
    "选中节点打组": "選取節點打組",
    "全览所有节点": "全覽所有節點",
}


RU = {
    '通用': 'Общее',
    '物体模式': 'Режим объекта',
    '编辑模式': 'Режим редактирования',
    '视图导航': 'Навигация',
    '节点与材质': 'Ноды и материалы',
    '小抄': 'Шпаргалка',
    '快捷键小抄': 'Шпаргалка сочетаний',
    '按键查询': 'Поиск по клавише',
    '按键提示': 'Подсказка клавиши',
    '按键': 'Клавиша',
    '原生绑定': 'Встроенное действие',
    '小抄里没有这条': 'нет в шпаргалке',
    '按任意键查看它的作用，Esc 退出': 'Нажмите любую клавишу, Esc — выход',
    '这个键没有可列出的组合': 'для этой клавиши нет сочетаний',
    '…（完整清单看侧栏）': '…(полный список в панели)',
    '视口中显示': 'Показывать во вьюпорте',
    '视口中显示通用': 'Показывать общие',
    '字号': 'Размер',
    '像素': 'px',
    '底板透明度 %': 'Прозрачность фона %',
    '文字透明度 %': 'Прозрачность текста %',
    '提示停留（秒）': 'Задержка подсказки (с)',
    '工作时监听（不吞键）': 'Следить при работе',
    '按键查询模式': 'Режим поиска клавиш',
    '输入中：按键只显示说明，Esc 退出': 'Ввод: клавиши только показывают, Esc — выход',
    '没有匹配的快捷键': 'нет совпадений',
    '提示：悬停按钮也能看快捷键': 'Подсказка: наведите на кнопку',
    '语言': 'Язык',
    '跟随界面': 'Как в интерфейсе',
    '按住 %s · %s': '%s удерживать · %s',
    'Tab  进入编辑模式': 'Tab  в режим редактирования',
    'Tab  回到物体模式': 'Tab  в режим объекта',
    'Tab  切换物体 / 编辑模式': 'Tab  объект / редактирование',
    '移动 / 旋转 / 缩放': 'Перемещение / вращение / масштаб',
    '约束单轴 + 精确数值': 'ось + точное значение',
    '微调 / 吸附': 'точная настройка / привязка',
    '复制 / 关联复制': 'копия / связанная копия',
    '合并物体': 'объединить объекты',
    '清除位置/旋转/缩放': 'сбросить положение/поворот/масштаб',
    '应用变换': 'применить трансформацию',
    '重命名 / 上一步参数': 'переименовать / настройки действия',
    '撤销': 'отменить',
    '重做': 'повторить',
    '取消当前操作': 'отменить действие',
    '着色模式（再按 1 线框）': 'режимы отображения (1 — каркас)',
    '添加': 'добавить',
    '侧栏 / 工具栏': 'панель / панель инструментов',
    '最大化当前区域': 'развернуть область',
    '单独显示（局部视图）': 'изолировать (локальный вид)',
    '看全部': 'показать всё',
    '添加物体': 'добавить объект',
    '快速加细分级别': 'уровень подразбиения',
    '移动到集合': 'в коллекцию',
    '隐藏 / 显示全部': 'скрыть / показать всё',
    '隐藏未选中': 'скрыть невыделенное',
    '游标归位并看全部': 'курсор в ноль и показать всё',
    '设置游标位置': 'задать позицию курсора',
    '挤出（可接轴向）': 'выдавить (с осью)',
    '内插面（II 各自内插）': 'вставка (II — по отдельности)',
    '倒角': 'фаска',
    '循环切割（滚轮加段）': 'петля (колесо — число)',
    '切割（Knife）': 'нож',
    '合并顶点 / 分离': 'слить вершины / разделить',
    '边 / 点 / 面菜单': 'меню рёбер / вершин / граней',
    '选循环边': 'выбрать петлю рёбер',
    '选相连元素 / 扩展': 'связное / расширить',
    '比例编辑开关': 'пропорциональное редактирование',
    'UV 展开菜单': 'меню UV-развёртки',
    '边折痕': 'складка ребра',
    '旋转视角': 'орбита',
    '平移视角': 'панорама',
    '缩放': 'масштаб',
    '前 / 右 / 顶视图': 'вид спереди / справа / сверху',
    '透视 / 正交切换': 'перспектива / ортогонально',
    '摄像机视角': 'вид камеры',
    '聚焦选中': 'приблизить выделенное',
    '四视图': 'четыре вида',
    '添加节点': 'добавить нод',
    '连接选中的两个节点': 'соединить ноды',
    '静音 / 恢复节点': 'заглушить / включить нод',
    '选中节点打组': 'сгруппировать ноды',
    '全览所有节点': 'показать все ноды',
    '按住 Shift / Ctrl': 'Удерживать Shift / Ctrl',
    'G 后 X Y Z': 'G затем X Y Z',
    '中键拖动': 'СКМ + перетаскивание',
    'Shift+中键': 'Shift+СКМ',
    '滚轮': 'Колесо',
    '小键盘 1 / 3 / 7': 'Нумпад 1 / 3 / 7',
    '小键盘 5': 'Нумпад 5',
    '小键盘 0': 'Нумпад 0',
    '小键盘 .': 'Нумпад .',
    '左键 / Shift+左键': 'ЛКМ / Shift+ЛКМ',
    'Alt+左键': 'Alt+ЛКМ',
    'Shift+右键': 'Shift+ПКМ',
}

KO = {
    '通用': '일반',
    '物体模式': '오브젝트 모드',
    '编辑模式': '편집 모드',
    '视图导航': '뷰 조작',
    '节点与材质': '노드와 재질',
    '小抄': '치트시트',
    '快捷键小抄': '단축키 치트시트',
    '按键查询': '키 조회',
    '按键提示': '키 힌트',
    '按键': '키',
    '原生绑定': '기본 기능',
    '小抄里没有这条': '치트시트에 없음',
    '按任意键查看它的作用，Esc 退出': '아무 키나 누르면 기능 표시, Esc 종료',
    '这个键没有可列出的组合': '이 키의 조합이 없습니다',
    '…（完整清单看侧栏）': '…(전체 목록은 사이드바)',
    '视口中显示': '뷰포트에 표시',
    '视口中显示通用': '일반 항목도 표시',
    '字号': '크기',
    '像素': 'px',
    '底板透明度 %': '배경 불투명도 %',
    '文字透明度 %': '텍스트 불투명도 %',
    '提示停留（秒）': '힌트 유지(초)',
    '工作时监听（不吞键）': '작업 중 감시',
    '按键查询模式': '키 조회 모드',
    '输入中：按键只显示说明，Esc 退出': '입력 중: 키는 설명만, Esc 종료',
    '没有匹配的快捷键': '일치하는 항목 없음',
    '提示：悬停按钮也能看快捷键': '팁: 버튼에 마우스를 올려도 확인',
    '语言': 'UI lang',
    '跟随界面': '인터페이스 따르기',
    '按住 %s · %s': '%s 누름 · %s',
    'Tab  进入编辑模式': 'Tab  편집 모드로',
    'Tab  回到物体模式': 'Tab  오브젝트 모드로',
    'Tab  切换物体 / 编辑模式': 'Tab  모드 전환',
    '移动 / 旋转 / 缩放': '이동 / 회전 / 크기',
    '约束单轴 + 精确数值': '축 고정 + 수치 입력',
    '微调 / 吸附': '미세 조정 / 스냅',
    '复制 / 关联复制': '복사 / 연결 복사',
    '合并物体': '오브젝트 결합',
    '清除位置/旋转/缩放': '위치/회전/크기 초기화',
    '应用变换': '변형 적용',
    '重命名 / 上一步参数': '이름 변경 / 이전 설정',
    '撤销': '실행 취소',
    '重做': '다시 실행',
    '取消当前操作': '작업 취소',
    '着色模式（再按 1 线框）': '셰이딩 모드 (1 = 와이어)',
    '添加': '추가',
    '侧栏 / 工具栏': '사이드바 / 툴바',
    '最大化当前区域': '현재 영역 최대화',
    '单独显示（局部视图）': '단독 표시 (로컬 뷰)',
    '看全部': '전체 보기',
    '添加物体': '오브젝트 추가',
    '快速加细分级别': '세분화 레벨 추가',
    '移动到集合': '컬렉션으로 이동',
    '隐藏 / 显示全部': '숨기기 / 모두 표시',
    '隐藏未选中': '선택 외 숨기기',
    '游标归位并看全部': '커서를 원점으로 + 전체 보기',
    '设置游标位置': '커서 위치 설정',
    '挤出（可接轴向）': '돌출 (축 지정 가능)',
    '内插面（II 各自内插）': '인셋 (II = 개별)',
    '倒角': '베벨',
    '循环切割（滚轮加段）': '루프 컷 (휠 = 개수)',
    '切割（Knife）': '나이프',
    '合并顶点 / 分离': '버텍스 병합 / 분리',
    '边 / 点 / 面菜单': '에지 / 버텍스 / 면 메뉴',
    '选循环边': '루프 에지 선택',
    '选相连元素 / 扩展': '연결 선택 / 확장',
    '比例编辑开关': '비례 편집',
    'UV 展开菜单': 'UV 펼치기 메뉴',
    '边折痕': '에지 크리즈',
    '旋转视角': '뷰 회전',
    '平移视角': '뷰 이동',
    '缩放': '확대/축소',
    '前 / 右 / 顶视图': '정면 / 오른쪽 / 위',
    '透视 / 正交切换': '투시 / 직교 전환',
    '摄像机视角': '카메라 뷰',
    '聚焦选中': '선택 항목 확대',
    '四视图': '4분할 뷰',
    '添加节点': '노드 추가',
    '连接选中的两个节点': '선택한 노드 연결',
    '静音 / 恢复节点': '노드 음소거 / 해제',
    '选中节点打组': '노드 그룹화',
    '全览所有节点': '모든 노드 보기',
    '按住 Shift / Ctrl': 'Shift / Ctrl 누르기',
    'G 后 X Y Z': 'G 다음 X Y Z',
    '中键拖动': '휠 드래그',
    'Shift+中键': 'Shift+휠',
    '滚轮': '휠',
    '小键盘 1 / 3 / 7': '넘패드 1 / 3 / 7',
    '小键盘 5': '넘패드 5',
    '小键盘 0': '넘패드 0',
    '小键盘 .': '넘패드 .',
    '左键 / Shift+左键': '좌클릭 / Shift+좌클릭',
    'Alt+左键': 'Alt+좌클릭',
    'Shift+右键': 'Shift+우클릭',
}

# ---- 键名列里的中文也要翻译（这些是键位写法，不是说明文字） ----
KEYS_EN = {
    "按住 Shift / Ctrl": "Hold Shift / Ctrl",
    "G 后 X Y Z": "G then X Y Z",
    "中键拖动": "MMB drag",
    "Shift+中键": "Shift+MMB",
    "滚轮": "Wheel",
    "小键盘 1 / 3 / 7": "Numpad 1 / 3 / 7",
    "小键盘 5": "Numpad 5",
    "小键盘 0": "Numpad 0",
    "小键盘 .": "Numpad .",
    "左键 / Shift+左键": "LMB / Shift+LMB",
    "Alt+左键": "Alt+LMB",
    "Shift+右键": "Shift+RMB",
}
KEYS_JA = {
    "按住 Shift / Ctrl": "Shift / Ctrl 長押し",
    "G 后 X Y Z": "G → X Y Z",
    "中键拖动": "中ボタンドラッグ",
    "Shift+中键": "Shift+中ボタン",
    "滚轮": "ホイール",
    "小键盘 1 / 3 / 7": "テンキー 1 / 3 / 7",
    "小键盘 5": "テンキー 5",
    "小键盘 0": "テンキー 0",
    "小键盘 .": "テンキー .",
    "左键 / Shift+左键": "左クリック / Shift+左クリック",
    "Alt+左键": "Alt+左クリック",
    "Shift+右键": "Shift+右クリック",
}
KEYS_HANT = {
    "按住 Shift / Ctrl": "按住 Shift / Ctrl",
    "G 后 X Y Z": "G 後 X Y Z",
    "中键拖动": "中鍵拖曳",
    "Shift+中键": "Shift+中鍵",
    "滚轮": "滾輪",
    "小键盘 1 / 3 / 7": "數字鍵盤 1 / 3 / 7",
    "小键盘 5": "數字鍵盤 5",
    "小键盘 0": "數字鍵盤 0",
    "小键盘 .": "數字鍵盤 .",
    "左键 / Shift+左键": "左鍵 / Shift+左鍵",
    "Alt+左键": "Alt+左鍵",
    "Shift+右键": "Shift+右鍵",
}

# ---- 用词校正（贴近 Blender 各语言界面） ----
RU.update({
    "快速加细分级别": "уровень подразделения",
    "移动 / 旋转 / 缩放": "Перемещение / вращение / масштабирование",
    "游标归位并看全部": "курсор в начало координат и показать всё",
    "复制 / 关联复制": "дубликат / связанный дубликат",
    "移动到集合": "переместить в коллекцию",
})
JA.update({
    "隐藏未选中": "選択していないものを非表示",
    "游标归位并看全部": "カーソルを原点に戻して全体表示",
    "撤销": "元に戻す",
    "重做": "やり直す",
    "快速加细分级别": "サブディビジョン階数を上げる",
})

EN.update(KEYS_EN)
JA.update(KEYS_JA)
ZH_HANT.update(KEYS_HANT)


def _ui_lang():
    try:
        ui = str(bpy.context.preferences.view.language).lower()
    except Exception:
        return "ZH"
    if ui.startswith("ja"):
        return "JA"
    if ui.startswith("ru"):
        return "RU"
    if ui.startswith("ko"):
        return "KO"
    if "zh_hant" in ui or "zh_tw" in ui or "zh_hk" in ui:
        return "ZH_HANT"
    if ui.startswith("zh"):
        return "ZH"
    return "EN"


def _op_label(kmi):
    """原生绑定显示名：界面语言与所选语言一致时用本地化名，否则用官方英文名。"""
    lang = _lang(bpy.context)
    if _ui_lang() == lang and lang != "EN":
        return kmi.name or kmi.idname
    return _op_en_name(kmi.idname)


def _lang(context):
    try:
        setting = getattr(context.scene, "cheatsheet_lang", "AUTO")
    except Exception:
        setting = "AUTO"
    if setting in {"ZH", "EN", "JA", "ZH_HANT", "RU", "KO"}:
        return setting
    try:
        ui = str(context.preferences.view.language).lower()
    except Exception:
        ui = "zh_hans"
    if ui.startswith("ja"):
        return "JA"
    if ui.startswith("ru"):
        return "RU"
    if ui.startswith("ko"):
        return "KO"
    if "zh_hant" in ui or "zh_tw" in ui or "zh_hk" in ui:
        return "ZH_HANT"
    if ui.startswith("zh"):
        return "ZH"
    return "EN"


def _t(s, context=None):
    ctx = context or bpy.context
    lang = _lang(ctx)
    if lang == "ZH":
        return s
    if lang == "JA":
        return JA.get(s, EN.get(s, s))
    if lang == "ZH_HANT":
        return ZH_HANT.get(s, s)
    if lang == "RU":
        return RU.get(s, EN.get(s, s))
    if lang == "KO":
        return KO.get(s, EN.get(s, s))
    return EN.get(s, s)

_handle = None
_kmi = None
_FONT_CACHE = {}
_FONT_CANDIDATES = {
    "LATIN": [
        os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "bahnschrift.ttf"),
        os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "segoeuisl.ttf"),
        os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "msyh.ttc"),
    ],
    "CJK": [
        os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "simhei.ttf"),
        os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "msyh.ttc"),
        os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "Deng.ttf"),
    ],
}


def _log(msg):
    try:
        print("[快捷键小抄]", msg)
    except Exception:
        pass

def _font_kind(lang):
    return "LATIN" if lang in ("EN", "RU") else "CJK"


def _get_font(lang=None):
    if lang is None:
        try:
            lang = _lang(bpy.context)
        except Exception:
            lang = "ZH"
    kind = _font_kind(lang)
    if kind in _FONT_CACHE:
        return _FONT_CACHE[kind]
    for path in _FONT_CANDIDATES[kind]:
        if os.path.exists(path):
            try:
                fid = blf.load(path)
                if fid is not None and fid >= 0:
                    _FONT_CACHE[kind] = fid
                    _log("字体(%s): %s" % (kind, os.path.basename(path)))
                    return fid
            except Exception as exc:
                _log("字体加载失败 %s: %s" % (path, exc))
    _FONT_CACHE[kind] = 0
    _log("字体(%s) 回退内置" % kind)
    return 0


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


MAX_TEXT_W = 900  # 逻辑宽度上限（会乘界面缩放）


def _max_width(region, scale):
    try:
        return int(min(region.width - 40, MAX_TEXT_W * scale))
    except Exception:
        return int(MAX_TEXT_W * scale)


def _fit(font_id, text, max_w):
    """超出宽度就折成省略号。"""
    try:
        if blf.dimensions(font_id, text)[0] <= max_w:
            return text
        s = text
        while len(s) > 2 and blf.dimensions(font_id, s + "…")[0] > max_w:
            s = s[:-1]
        return s + "…"
    except Exception:
        return text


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
_OP_OVERRIDES = {
    "select_all": "Select / Deselect All",
    "hide_view_set": "Hide Selected",
    "hide_view_clear": "Reveal Hidden",
    "view_all": "Frame All",
    "view_selected": "Frame Selected",
    "view_persportho": "Toggle Perspective / Ortho",
    "view_camera": "Camera View",
    "view_center_cursor": "Center on Cursor",
    "localview": "Local View",
    "cursor3d": "Set Cursor",
    "loopcut_slide": "Loop Cut",
    "extrude_region_move": "Extrude",
    "inset": "Inset Faces",
    "subdivide": "Subdivide",
    "normals_make_consistent": "Recalculate Normals",
    "select_more": "Select More",
    "select_less": "Select Less",
    "select_linked": "Select Linked",
    "select_grouped": "Select Grouped",
    "duplicate_move": "Duplicate",
    "duplicate_linked_move": "Linked Duplicate",
    "transform_apply": "Apply Transform",
    "origin_set": "Set Origin",
    "mode_set": "Switch Mode",
    "snap_selected_to_cursor": "Snap to Cursor",
    "toggle_xray": "Toggle X-Ray",
}


def _pretty_op(idname):
    if not idname:
        return ""
    op = idname.split(".")[-1]
    if op in _OP_OVERRIDES:
        return _OP_OVERRIDES[op]
    return " ".join(w.capitalize() for w in op.split("_") if w)


def _op_en_name(idname):
    """取操作符的官方英文名（RNA 里的 bl_rna.name），拿不到再退回 id 美化。"""
    if not idname:
        return ""
    try:
        mod, op = idname.split(".", 1)
        cls = getattr(bpy.types, "%s_OT_%s" % (mod.upper(), op))
        name = cls.bl_rna.name
        if name:
            return name
    except Exception:
        pass
    return _pretty_op(idname)


_KEY_PRETTY = {
    "LEFT_BRACKET": "[", "RIGHT_BRACKET": "]", "SEMI_COLON": ";", "QUOTE": "'",
    "COMMA": ",", "PERIOD": ".", "SLASH": "/", "BACK_SLASH": "\\",
    "MINUS": "-", "EQUAL": "=", "GRAVE": "`", "SPACE": "Space",
    "TAB": "Tab", "RETURN": "Enter", "BACK_SPACE": "Backspace",
    "UP_ARROW": "Up", "DOWN_ARROW": "Down", "LEFT_ARROW": "Left", "RIGHT_ARROW": "Right",
}


def _pretty_key(key):
    return _KEY_PRETTY.get(key, _NUM_TOKENS.get(key, key))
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
    parts.append(_pretty_key(event.type))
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
            label = _op_label(kmi)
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
    max_w = _max_width(region, scale)
    for line_text, color in lines:
        _text(font_id, x, y, _fit(font_id, line_text, max_w), color)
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
                label = _op_label(kmi)
                if not label or label in seen:
                    continue
                seen.add(label)
                key_txt = "%s+%s" % (mod_name, _pretty_key(kmi.type))
                rows.append((key_txt, label))
                if len(rows) >= 12:
                    break
            if len(rows) >= 12:
                break
    return rows[:12]


def _mode_switch_hint(context):
    m = context.mode
    if m == 'OBJECT':
        return _t("Tab  进入编辑模式", context)
    if m in {"EDIT_MESH", "EDIT_CURVE", "EDIT_SURFACE", "EDIT_ARMATURE", "EDIT_TEXT"}:
        return _t("Tab  回到物体模式", context)
    return _t("Tab  切换物体 / 编辑模式", context)


def _draw_modifier(font_id, region, scale, base, scene):
    mode = _mode_label(bpy.context)
    lines = [(_t("按住 %s · %s") % (_mod["name"], _t(mode)), (0.55, 0.85, 0.65, 1.0))]
    if not _mod["rows"]:
        lines.append((_t("这个键没有可列出的组合"), (0.7, 0.7, 0.74, 0.9)))
    for key_txt, desc in _mod["rows"]:
        lines.append(("%s   %s" % (_t(key_txt), _t(desc)), (0.85, 0.88, 0.9, 0.95)))
    lines.append((_mode_switch_hint(bpy.context), (0.62, 0.72, 0.85, 0.9)))
    _draw_text_block(font_id, region, scale, base, lines)


def _draw_hint(font_id, region, scale, base, scene, state, prefix):
    mode = _mode_label(bpy.context)
    lines = [("%s · %s" % (_t(prefix), _t(mode)), (0.95, 0.72, 0.30, 1.0))]
    if not state["chord"]:
        lines.append((_t("按任意键查看它的作用，Esc 退出"), (0.85, 0.85, 0.88, 0.95)))
        _draw_text_block(font_id, region, scale, base, lines)
        return
    lines.append((_t("按键") + "  " + state["chord"], (1.0, 1.0, 1.0, 0.98)))
    if state["curated"]:
        for key, desc in state["curated"]:
            lines.append(("%s   %s" % (_t(key), _t(desc)), (0.80, 0.80, 0.85, 0.95)))
    else:
        lines.append((_t("小抄里没有这条"), (0.62, 0.62, 0.66, 0.9)))
    if state["native"]:
        lines.append((_t("原生绑定"), (0.55, 0.72, 1.0, 0.95)))
        for name in state["native"]:
            lines.append(("· " + name, (0.72, 0.82, 1.0, 0.9)))
    if prefix == "按键查询":
        lines.append((_mode_switch_hint(bpy.context), (0.62, 0.72, 0.85, 0.9)))
        lines.append(("Esc", (0.6, 0.6, 0.65, 0.9)))
    _draw_text_block(font_id, region, scale, base, lines)


def _is_main_view():
    """决定哪个 3D 视图画 HUD：面积最大；一样大取最左；再一样取最上。"""
    try:
        ctx = bpy.context
        region = getattr(ctx, "region", None)
        if region is None or getattr(region, "type", "") != "WINDOW":
            return True
        screen = getattr(ctx, "screen", None)
        if screen is None:
            return True
        views = []
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            for r in area.regions:
                if r.type == 'WINDOW':
                    try:
                        views.append((r.width * r.height, r.x, r.y, r.width, r.height))
                    except Exception:
                        continue
        if not views:
            return True
        best = max(v[0] for v in views)
        cands = [v for v in views if v[0] >= best * 0.995]
        # 先最左（x 小），再最上（y 大）
        cands.sort(key=lambda v: (v[1], -v[2]))
        win = cands[0]
        try:
            cur = (region.width * region.height, region.x, region.y, region.width, region.height)
        except Exception:
            return True
        return abs(cur[0] - win[0]) < 2 and abs(cur[1] - win[1]) < 2 and abs(cur[2] - win[2]) < 2
    except Exception:
        return True


def _draw_hud():
    if not _is_main_view():
        return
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

        font_id = _get_font(_lang(context))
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
        title = "%s · %s" % (_t("小抄"), _t(mode_name))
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

        max_w = _max_width(region, scale)
        try:
            alpha = max(0, min(100, int(getattr(scene, "cheatsheet_opacity", 72)))) / 100.0
            w = blf.dimensions(font_id, title)[0]
            for kind, k, d in rows:
                txt = ("— %s —" % _t(k)) if kind == "head" else (_t(k) + "  " + _t(d))
                w = max(w, blf.dimensions(font_id, txt)[0])
            w = max(w, blf.dimensions(font_id, _mode_switch_hint(context))[0])
            box = [x - 6, y - base * 0.4 - line_h * (len(rows) + 2) - 5,
                   x + w + 10, y + base * 1.35]
            _draw_box(box, alpha)
        except Exception:
            pass

        _text(font_id, x, y, title, (0.95, 0.72, 0.30, 1.0))
        y -= line_h
        _text(font_id, x, y, _mode_switch_hint(context), (0.62, 0.72, 0.85, 0.9))
        y -= line_h
        for kind, k, d in rows:
            if kind == "head":
                _text(font_id, x, y, "— %s —" % _t(k), (0.95, 0.72, 0.30, 0.9))
            else:
                key_txt = _t(k)
                _text(font_id, x, y, key_txt, (1.0, 1.0, 1.0, 0.95))
                kw = blf.dimensions(font_id, key_txt)[0]
                desc_txt = _fit(font_id, _t(d), max_w - kw - int(8 * scale))
                _text(font_id, x + kw + int(5 * scale), y, desc_txt, (0.78, 0.78, 0.82, 0.95))
            y -= line_h
        if clipped:
            _text(font_id, x, y, _t("…（完整清单看侧栏）"), (0.62, 0.62, 0.66, 0.9))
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
    bl_label = "快捷键小抄（Shortcut Cheatsheet）"
    bl_idname = "VIEW3D_PT_shortcut_cheatsheet"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "小抄（Cheatsheet）"

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        needle = getattr(scene, "cheatsheet_search", "") or ""

        top = layout.row()
        top.prop(scene, "cheatsheet_overlay", text=_t("视口中显示", context))
        top.operator("cheatsheet.selfcheck", text="", icon='CONSOLE')
        layout.prop(scene, "cheatsheet_lang", text=_t("语言", context))
        layout.prop(scene, "cheatsheet_show_general", text=_t("视口中显示通用", context))

        hint_row = layout.row()
        hint_row.operator("cheatsheet.hint_mode", text=_t("按键查询模式", context), icon='QUESTION')
        layout.prop(scene, "cheatsheet_passive", text=_t("工作时监听（不吞键）", context))
        layout.prop(scene, "cheatsheet_hint_hold", text=_t("提示停留（秒）", context))
        if scene.cheatsheet_hint_mode:
            layout.label(text=_t("输入中：按键只显示说明，Esc 退出", context), icon='INFO')
        if scene.cheatsheet_overlay or scene.cheatsheet_hint_mode:
            row = layout.row(align=True)
            row.prop(scene, "cheatsheet_overlay_size", text=_t("字号", context))
            row = layout.row(align=True)
            row.prop(scene, "cheatsheet_offset_x", text="X")
            row.prop(scene, "cheatsheet_offset_y", text="Y")
            row.label(text=_t("像素", context))
            layout.prop(scene, "cheatsheet_opacity", text=_t("底板透明度 %", context), slider=True)
            layout.prop(scene, "cheatsheet_text_opacity", text=_t("文字透明度 %", context), slider=True)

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
            hits = [(k, d) for k, d in items if _matches(k, d, needle) or _matches(_t(k, context), _t(d, context), needle)]
            if not hits:
                continue
            any_hit = True
            box = layout.box()
            header = box.row()
            header.label(text=_t(name, context), icon='KEYFRAME')
            col = box.column(align=True)
            for key, desc in hits:
                split = col.split(factor=0.40)
                split.row().label(text=_t(key, context))
                split.row().label(text=_t(desc, context))

        if not any_hit:
            layout.label(text=_t("没有匹配的快捷键", context), icon='ERROR')

        layout.separator()
        layout.label(text=_t("提示：悬停按钮也能看快捷键", context), icon='INFO')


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
    bpy.types.Scene.cheatsheet_lang = bpy.props.EnumProperty(
        name="语言",
        description="界面语言：跟随 Blender，或手动指定中文 / English",
        items=[("AUTO", "跟随界面（Auto）", "Follow Blender UI language"),
               ("ZH", "中文（Chinese）", "Chinese"),
               ("ZH_HANT", "繁體中文（Traditional）", "Traditional Chinese"),
               ("EN", "English（英文）", "English"),
               ("JA", "日本語（Japanese）", "Japanese"),
               ("RU", "Русский（Russian）", "Russian"),
               ("KO", "한국어（Korean）", "Korean")],
        default="AUTO",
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
                 "cheatsheet_hint_hold", "cheatsheet_show_general", "cheatsheet_lang"):
        if hasattr(bpy.types.Scene, prop):
            delattr(bpy.types.Scene, prop)


if __name__ == "__main__":
    register()
