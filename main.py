# -*- coding: utf-8 -*-
"""简易计算器 V3.1 安卓图形界面版"""
import ast, csv, json, math, operator, os
from datetime import datetime
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
       ast.Mod: operator.mod, ast.Pow: operator.pow}

def checked(v):
    if isinstance(v, complex) or not isinstance(v, (int, float)):
        raise ValueError("计算结果无效")
    if isinstance(v, float) and not math.isfinite(v):
        raise ValueError("结果超出有效范围")
    if abs(v) > 1e100:
        raise ValueError("结果过大")
    return v

def fmt(v):
    if isinstance(v, float):
        if not math.isfinite(v): raise ValueError("结果超出有效范围")
        if v.is_integer(): return str(int(v))
        return f"{v:.12g}"
    return str(v)

class CalculatorApp(App):
    title = "简易计算器 V3.1"

    def build(self):
        self.history_path = os.path.join(self.user_data_dir, "calculator_history.json")
        self.history = self.load_history()
        self.memory, self.angle = 0.0, "DEG"
        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))
        top = BoxLayout(size_hint_y=None, height=dp(42))
        top.add_widget(Label(text="[b]简易计算器 V3.1[/b]", markup=True, font_size="20sp"))
        self.angle_btn = Button(text="DEG", size_hint_x=None, width=dp(72))
        self.angle_btn.bind(on_release=self.toggle_angle)
        top.add_widget(self.angle_btn)
        root.add_widget(top)

        self.expr = TextInput(hint_text="输入算式，例如 sin(30)+25*2",
                              multiline=False, halign="right", font_size="23sp",
                              size_hint_y=None, height=dp(58))
        root.add_widget(self.expr)
        self.result = Label(text="结果显示区", size_hint_y=None, height=dp(36),
                            font_size="19sp", halign="right", valign="middle")
        self.result.bind(size=lambda o, s: setattr(o, "text_size", s))
        root.add_widget(self.result)

        rows = [
            ["7","8","9","÷","⌫","清空"],
            ["4","5","6","×","(",")"],
            ["1","2","3","-","^","%"],
            ["0",".","pi","+","√","="],
            ["sin","cos","tan","log","历史","科学"],
        ]
        grid = GridLayout(cols=6, spacing=dp(4))
        for row in rows:
            for key in row:
                b = Button(text=key, font_size="16sp")
                b.bind(on_release=self.key)
                grid.add_widget(b)
        root.add_widget(grid)

        bar = GridLayout(cols=4, spacing=dp(4), size_hint_y=None, height=dp(46))
        for key in ["记忆","导出","清空历史","帮助"]:
            b = Button(text=key, font_size="14sp")
            b.bind(on_release=self.action)
            bar.add_widget(b)
        root.add_widget(bar)
        self.status = Label(text="", size_hint_y=None, height=dp(23), font_size="12sp")
        root.add_widget(self.status)
        self.update_status()
        return root

    def load_history(self):
        try:
            with open(self.history_path, encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except (OSError, ValueError):
            return []

    def save_history(self):
        with open(self.history_path, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
        self.update_status()

    def update_status(self):
        if hasattr(self, "status"):
            self.status.text = f"历史 {len(self.history)} 条   记忆值 {fmt(self.memory)}"

    def record(self, expr, value):
        self.history.append({"时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                             "表达式": expr, "结果": fmt(value)})
        self.save_history()

    def calculate_expr(self, source):
        source = source.replace("×", "*").replace("÷", "/").replace("^", "**")
        funcs = {
            "sqrt": math.sqrt,
            "sin": lambda x: math.sin(math.radians(x) if self.angle == "DEG" else x),
            "cos": lambda x: math.cos(math.radians(x) if self.angle == "DEG" else x),
            "tan": lambda x: math.tan(math.radians(x) if self.angle == "DEG" else x),
            "asin": lambda x: self.angle_out(math.asin(x)),
            "acos": lambda x: self.angle_out(math.acos(x)),
            "atan": lambda x: self.angle_out(math.atan(x)),
            "log": math.log, "log10": math.log10, "abs": abs,
            "round": round, "exp": math.exp, "factorial": math.factorial,
            "floor": math.floor, "ceil": math.ceil}
        constants = {"pi": math.pi, "e": math.e}
        def calc(n):
            if isinstance(n, ast.Expression): return calc(n.body)
            if isinstance(n, ast.Constant):
                if type(n.value) not in (int, float): raise ValueError("只允许数字")
                return n.value
            if isinstance(n, ast.Name):
                if n.id in constants: return constants[n.id]
                raise ValueError("未知常量")
            if isinstance(n, ast.BinOp):
                op = type(n.op)
                if op not in OPS: raise ValueError("不支持的运算符")
                a, b = calc(n.left), calc(n.right)
                if op is ast.Pow and abs(b) > 1000: raise ValueError("指数不能超过 1000")
                return checked(OPS[op](a, b))
            if isinstance(n, ast.UnaryOp):
                v = calc(n.operand)
                if isinstance(n.op, ast.UAdd): return v
                if isinstance(n.op, ast.USub): return -v
                raise ValueError("不支持的运算")
            if isinstance(n, ast.Call):
                if not isinstance(n.func, ast.Name): raise ValueError("非法函数")
                name = n.func.id
                if name not in funcs or n.keywords: raise ValueError("不支持的函数")
                return checked(funcs[name](*(calc(a) for a in n.args)))
            raise ValueError("表达式包含不允许的内容")
        return checked(calc(ast.parse(source, mode="eval")))

    def angle_out(self, x):
        return math.degrees(x) if self.angle == "DEG" else x

    def key(self, btn):
        k = btn.text
        if k == "=": self.calculate()
        elif k == "历史": self.show_history()
        elif k == "科学": self.scientific()
        elif k == "清空": self.expr.text = ""; self.result.text = "已清空"
        elif k == "⌫": self.expr.text = self.expr.text[:-1]
        elif k == "√": self.expr.text += "sqrt("
        else: self.expr.text += {"×":"*", "÷":"/"}.get(k, k)

    def calculate(self):
        source = self.expr.text.strip()
        if not source:
            self.result.text = "请输入算式"; return
        try:
            value = self.calculate_expr(source)
            self.result.text = "= " + fmt(value)
            self.record(source, value)
        except ZeroDivisionError:
            self.result.text = "错误：不能除以零"
        except Exception as e:
            self.result.text = "计算失败：" + str(e)

    def toggle_angle(self, *_):
        self.angle = "RAD" if self.angle == "DEG" else "DEG"
        self.angle_btn.text = self.angle
        self.update_status()

    def popup(self, title, message):
        box = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        box.add_widget(Label(text=message))
        close = Button(text="确定", size_hint_y=None, height=dp(44))
        box.add_widget(close)
        p = Popup(title=title, content=box, size_hint=(.88,.4))
        close.bind(on_release=p.dismiss); p.open()

    def action(self, btn):
        if btn.text == "记忆": self.memory_menu()
        elif btn.text == "导出": self.export_history()
        elif btn.text == "清空历史": self.clear_history()
        else: self.popup("使用帮助", "支持 + - * / // % ^、括号、pi、e，以及 sqrt、sin、cos、tan、asin、acos、atan、log、log10、exp、factorial、floor、ceil。角度模式可切换 DEG/RAD。")

    def scientific(self):
        box = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))
        p = Popup(title="科学计算", content=box, size_hint=(.88,.52))
        for label, mode in [("平方（当前输入）","square"),("开平方（当前输入）","sqrt"),("百分比：输入 基数*百分比/100","percent")]:
            b = Button(text=label, size_hint_y=None, height=dp(48))
            def run(_, m=mode):
                try:
                    if m == "percent":
                        self.popup("百分比", "请直接输入完整算式，例如：200*15/100，然后按等号计算。")
                        return
                    n = float(self.expr.text)
                    val = checked(n*n) if m == "square" else checked(math.sqrt(n))
                    expression = f"{n}**2" if m == "square" else f"sqrt({n})"
                    self.result.text = "= " + fmt(val); self.record(expression, val); p.dismiss()
                except Exception as e: self.popup("计算错误", str(e))
            b.bind(on_release=run); box.add_widget(b)
        close = Button(text="关闭", size_hint_y=None, height=dp(42))
        close.bind(on_release=p.dismiss); box.add_widget(close); p.open()

    def memory_menu(self):
        box = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(5))
        info = Label(text="当前记忆值：" + fmt(self.memory), size_hint_y=None, height=dp(35))
        box.add_widget(info)
        p = Popup(title="记忆功能", content=box, size_hint=(.88,.62))
        def update(mode):
            try:
                current = float(self.result.text.replace("= ","").strip())
                if mode == "M+": self.memory = checked(self.memory + current)
                elif mode == "M-": self.memory = checked(self.memory - current)
            except Exception:
                if mode in ("M+","M-"): self.popup("提示", "请先完成计算，再使用 M+ 或 M-。"); return
            if mode == "MR":
                self.expr.text = fmt(self.memory); self.result.text = "已读取记忆值"
            elif mode == "MC": self.memory = 0.0
            info.text = "当前记忆值：" + fmt(self.memory); self.update_status()
        for label in ["M+","M-","MR","MC"]:
            b = Button(text=label, size_hint_y=None, height=dp(43))
            b.bind(on_release=lambda _, m=label: update(m)); box.add_widget(b)
        close = Button(text="关闭", size_hint_y=None, height=dp(40))
        close.bind(on_release=p.dismiss); box.add_widget(close); p.open()

    def show_history(self):
        box = BoxLayout(orientation="vertical", padding=dp(7), spacing=dp(5))
        scroll = ScrollView()
        items = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(4))
        items.bind(minimum_height=items.setter("height"))
        p = Popup(title=f"计算历史（{len(self.history)} 条）", content=box, size_hint=(.95,.82))
        if not self.history:
            items.add_widget(Label(text="暂无记录", size_hint_y=None, height=dp(42)))
        for idx in range(len(self.history)-1, -1, -1):
            item = self.history[idx]
            row = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(4))
            lab = Label(text=f"{item.get('表达式','')} = {item.get('结果','')}\\n{item.get('时间','')}",
                        halign="left", valign="middle", font_size="12sp")
            lab.bind(size=lambda o,s: setattr(o,"text_size",s)); row.add_widget(lab)
            delete = Button(text="删除", size_hint_x=None, width=dp(58))
            delete.bind(on_release=lambda _, i=idx: self.delete_one(i, p))
            row.add_widget(delete); items.add_widget(row)
        scroll.add_widget(items); box.add_widget(scroll)
        close = Button(text="关闭", size_hint_y=None, height=dp(42))
        close.bind(on_release=p.dismiss); box.add_widget(close); p.open()

    def delete_one(self, index, popup):
        del self.history[index]; self.save_history(); popup.dismiss(); self.show_history()

    def clear_history(self):
        box = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(8))
        box.add_widget(Label(text="确定清空全部计算历史吗？"))
        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        p = Popup(title="确认清空", content=box, size_hint=(.85,.34))
        yes, no = Button(text="确定"), Button(text="取消")
        yes.bind(on_release=lambda *_: (self.history.clear(), self.save_history(), p.dismiss()))
        no.bind(on_release=p.dismiss)
        row.add_widget(yes); row.add_widget(no); box.add_widget(row); p.open()

    def export_history(self):
        if not self.history:
            self.popup("导出历史", "暂无历史记录，无法导出。"); return
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        txt = os.path.join(self.user_data_dir, f"计算历史_{stamp}.txt")
        csvfile = os.path.join(self.user_data_dir, f"计算历史_{stamp}.csv")
        with open(txt, "w", encoding="utf-8") as f:
            f.write("简易计算器 V3.1 历史记录\\n\\n")
            for x in self.history:
                f.write(f"{x['时间']} | {x['表达式']} = {x['结果']}\\n")
        with open(csvfile, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["时间","表达式","结果"])
            w.writeheader(); w.writerows(self.history)
        self.popup("导出成功", "TXT 和 CSV 文件已保存到应用数据目录。")

if __name__ == "__main__":
    CalculatorApp().run()
