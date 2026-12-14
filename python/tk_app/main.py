"""Run with python python/tk_app/main.py."""

import math
import tkinter as tk
from tkinter import ttk

import analysis

PAGES = [
    ("煞車力分配", "brake_ratio", analysis.bias),
    ("踏板比", "Pedal_ratio", analysis.pedal),
    ("踏板機構", "pedal_box", analysis.motion),
    ("煞車力", "Brake_force", analysis.force),
    ("油管膨脹", "Brake_hydraulic_pressure", analysis.hydraulic),
]
LABELS = dict(m="車重 (kg)", rf="前重心比 rf", rr="後重心比 rr", h="重心高度 (m)",
              L="軸距 (m)", mu="輪胎摩擦係數", mu_w="輪胎摩擦係數", r_w="輪胎半徑 (m)",
              r_disc_o="碟盤外徑 (m)", d_gap="外緣間距 (m)", mu_pad="來令片摩擦係數",
              F_driver="車手踏力 (N)", balance_bar="前軸分配比例", PR="踏板比 PR", SF="安全係數",
              r_pedal="踏板長度 (mm)", r_sensor="感測器力臂 (mm)", pedal_i_angle_deg="踏板初始角 (°)",
              sensor_i_angle_deg="感測器初始角 (°)", px="固定點 X (mm)", py="固定點 Y (mm)",
              pedal_push_theta_deg="踏板推角 (°)", pressure="查詢壓力 (MPa)")
for axle, side in (("f", "前"), ("r", "後")):
    LABELS["D_mc_"+axle] = side+"主缸直徑 (m)"
    LABELS["D_caliper_"+axle] = side+"卡鉗活塞直徑 (m)"
    LABELS["N_caliper_"+axle] = side+"卡鉗活塞數"
for i in range(1, 4):
    LABELS[f"p{i}"] = f"標準壓力 {i} (MPa)"
    LABELS[f"low{i}"] = f"低膨脹 {i} (mm³/m)"
    LABELS[f"high{i}"] = f"高膨脹 {i} (mm³/m)"

INK = "#172f46"
TEAL = "#007c77"
COLORS = (TEAL, "#da671d", "#385dc1", "#9b51ad", "#598229", "#bb4257")
FONT = "Microsoft JhengHei UI"


def parse(fields):
    data = {}
    for key, field in fields.items():
        name = LABELS[key]
        try:
            value = float(field.get())
        except ValueError:
            raise ValueError(f"{name} 請輸入數字") from None
        if not math.isfinite(value):
            raise ValueError(f"{name} 請輸入有限數值")
        if key in ("rf", "rr", "balance_bar"):
            if not 0 <= value <= 1:
                raise ValueError(f"{name} 須介於 0 和 1")
        elif key in ("h", "d_gap", "pressure", "p1", "F_driver") and not (key == "F_driver" and "SF" in fields):
            if value < 0:
                raise ValueError(f"{name} 不可為負值")
        elif key not in ("px", "py", "pedal_i_angle_deg", "sensor_i_angle_deg") and value <= 0:
            raise ValueError(f"{name} 須大於 0")
        if key.startswith("N_caliper") and not value.is_integer():
            raise ValueError(f"{name} 須為整數")
        data[key] = value
    if "rf" in data and not math.isclose(data["rf"]+data["rr"], 1):
        raise ValueError("前後重心比相加須為 1")
    if "d_gap" in data and data["r_disc_o"]/2 <= data["d_gap"]:
        raise ValueError("外緣間距須小於碟盤外徑的一半")
    return data


def bounds(values):
    low, high = min(values), max(values)
    padding = (high-low)*0.07 if high > low else max(abs(low)*0.05, 1)
    return low-padding, high+padding


def draw(canvas, chart, levels):
    title, xlabel, ylabel, series = chart
    canvas.delete("all")
    width, height = canvas.winfo_width(), canvas.winfo_height()
    if width < 250 or height < 180:
        return
    columns = min(len(series), max(1, (width-30)//135))
    left, right = 94, width-35
    top, bottom = 42 + 24*math.ceil(len(series)/columns), height-57
    if bottom <= top:
        return
    xmin, xmax = bounds([x for _, xs, _ in series for x in xs])
    ymin, ymax = bounds([y for _, _, ys in series for y in ys])
    if title == "機構運動軌跡":
        scale = max((xmax-xmin)/(right-left), (ymax-ymin)/(bottom-top))
        xmid, ymid = (xmin+xmax)/2, (ymin+ymax)/2
        xmin, xmax = [xmid + sign*scale*(right-left)/2 for sign in (-1, 1)]
        ymin, ymax = [ymid + sign*scale*(bottom-top)/2 for sign in (-1, 1)]

    def label(x, y, text, anchor="center", color=INK):
        canvas.create_text(x, y, text=text, anchor=anchor, font=(FONT, 9), fill=color)

    label(18, top-21, ylabel, "w")
    label((left+right)/2, height-15, xlabel)
    for i in range(6):
        fraction = i/5
        y = bottom - fraction*(bottom-top)
        canvas.create_line(left, y, right, y, fill="#dee7ed")
        label(left-8, y, f"{ymin+fraction*(ymax-ymin):.5g}", "e")
    ticks = min(6, max(2, (right-left)//85))
    for i in range(ticks+1):
        fraction = i/ticks
        x = left + fraction*(right-left)
        canvas.create_line(x, top, x, bottom, fill="#edf1f5")
        label(x, bottom+17, f"{xmin+fraction*(xmax-xmin):.4g}")
    for index, (name, xs, ys) in enumerate(series):
        color = COLORS[index]
        row, column = divmod(index, columns)
        x, y = 22+column*135, 19+row*24
        canvas.create_line(x, y, x+21, y, width=3, fill=color)
        label(x+28, y, name, "w")
        points = [(left+(x-xmin)/(xmax-xmin)*(right-left),
                   bottom-(y-ymin)/(ymax-ymin)*(bottom-top)) for x, y in zip(xs, ys)]
        if len(points) > 1:
            canvas.create_line(points, fill=color, width=2.5)
        if len(points) <= 10:
            for j, (x, y) in enumerate(points):
                canvas.create_oval(x-4, y-4, x+4, y+4, fill=color, outline="white")
                if levels and index == 0:
                    label(x, y-14 if j % 2 == 0 else y+14, f"{levels[j]:.1f}g", color=color)


class PedalPlayer(tk.Frame):
    def __init__(self, parent, canvas):
        super().__init__(parent, bg="white")
        self.canvas = canvas
        self.timer = None
        self.playing = True
        self.readout = tk.Label(self, bg="white", fg=INK, font=(FONT, 10, "bold"))
        self.readout.pack(pady=(0, 6))
        self.button = ttk.Button(self, text="暫停", width=5, style="Primary.TButton", command=self.toggle)
        self.button.pack(side="left")
        ttk.Button(self, text="回起點", width=6, command=lambda: self.seek(0)).pack(side="right")
        self.progress = tk.DoubleVar()
        slider = ttk.Scale(self, from_=0, to=100, variable=self.progress, command=self.seek)
        slider.pack(fill="x", expand=True, padx=12)
        self.bind("<Map>", self.schedule)
        self.bind("<Unmap>", self.stop_timer)

    def load(self, data):
        self.angles, self.px, self.py, self.sx, self.sy, self.lengths = analysis.motion_samples(data)
        self.base = data["px"], data["py"]
        self.index = 0
        self.direction = 1

    def schedule(self, event=None):
        if self.playing and self.winfo_ismapped() and self.timer is None:
            self.timer = self.after(20, self.tick)

    def stop_timer(self, event=None):
        if self.timer is not None:
            self.after_cancel(self.timer)
            self.timer = None

    def tick(self):
        self.timer = None
        if not self.winfo_ismapped():
            return
        self.index += self.direction
        if self.index in (0, len(self.angles)-1):
            self.direction *= -1
        self.render()
        self.schedule()

    def toggle(self):
        self.playing = not self.playing
        self.button.configure(text="暫停" if self.playing else "播放")
        if self.playing:
            self.schedule()
        else:
            self.stop_timer()

    def seek(self, value):
        if self.playing:
            self.toggle()
        self.index = round(float(value)*(len(self.angles)-1)/100)
        self.direction = -1 if self.index == len(self.angles)-1 else 1
        self.render()

    def render(self):
        i = self.index
        self.progress.set(100*i/(len(self.angles)-1))
        self.readout.configure(text=f"推角  {self.angles[i]:.2f}°     水平位移  {self.px[i]-self.px[0]:.2f} mm"
                                    f"     感測器長度  {self.lengths[i]:.2f} mm")
        c = self.canvas
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 200 or h < 140:
            return
        # Fit the entire stroke at a fixed scale so both anchors stay stationary.
        xmin, xmax = bounds(self.px+self.sx+[0, self.base[0]])
        ymin, ymax = bounds(self.py+self.sy+[0, self.base[1]])
        scale = min((w-80)/(xmax-xmin), (h-84)/(ymax-ymin))

        def point(x, y):
            return (w/2 + (x-(xmin+xmax)/2)*scale, h/2+14 - (y-(ymin+ymax)/2)*scale)

        pivot, base = point(0, 0), point(*self.base)
        foot, joint = point(self.px[i], self.py[i]), point(self.sx[i], self.sy[i])
        blue, orange = COLORS[2], COLORS[1]
        for j, (name, color) in enumerate((("踏板", blue), ("踩踏點", orange), ("感測器", TEAL), ("固定點", INK))):
            x = w*(j+0.5)/4
            c.create_oval(x-29, 15, x-19, 25, fill=color, outline="")
            c.create_text(x-12, 20, text=name, anchor="w", fill=INK, font=(FONT, 10))
        for xs, ys, color in ((self.px, self.py, orange), (self.sx, self.sy, TEAL)):
            c.create_line([point(x, y) for x, y in zip(xs, ys)], fill=color, dash=(4, 3), width=2)
        c.create_polygon(pivot, foot, joint, fill="#dbe6ff", outline=blue, width=5, joinstyle="round")
        # The housing stays the same length while the shaft slides inside it.
        length = self.lengths[i]
        if length:
            ratio = 0.58*min(self.lengths)/length
            end = tuple(a+(b-a)*ratio for a, b in zip(base, joint))
            c.create_line(base, joint, width=6, fill="#72b9b5")
            c.create_line(base, end, width=15, fill=TEAL, capstyle="round")
        for (x, y), color in ((pivot, INK), (base, INK), (foot, orange), (joint, TEAL)):
            c.create_oval(x-8, y-8, x+8, y+8, fill=color, outline="white", width=2)
            c.create_oval(x-2, y-2, x+2, y+2, fill="white", outline="")


class Page(ttk.Frame):
    def __init__(self, parent, module, calculate):
        super().__init__(parent, padding=14)
        self.module = module
        self.calculate = calculate
        self.fields = {}
        self.charts = []
        sidebar = tk.Frame(self, bg="white", width=322)
        sidebar.pack(side="left", fill="y", padx=(0, 14))
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="參數設定", bg="white", fg=INK, font=(FONT, 14, "bold")).pack(
            anchor="w", padx=16, pady=14)
        actions = tk.Frame(sidebar, bg="white")
        actions.pack(side="bottom", fill="x", padx=14, pady=14)
        ttk.Button(actions, text="還原預設", command=self.reset).pack(side="left")
        ttk.Button(actions, text="更新分析", style="Primary.TButton", command=self.update_analysis).pack(
            side="right", fill="x", expand=True, padx=(10, 0))
        self.status = tk.Label(sidebar, bg="white", fg="#b43d29", wraplength=290, font=(FONT, 9))
        self.status.pack(side="bottom", fill="x")
        self.scroll = tk.Canvas(sidebar, bg="white", highlightthickness=0)
        bar = ttk.Scrollbar(sidebar, command=self.scroll.yview)
        bar.pack(side="right", fill="y")
        self.scroll.configure(yscrollcommand=bar.set)
        self.scroll.pack(fill="both", expand=True)
        form = tk.Frame(self.scroll, bg="white")
        self.scroll.create_window(0, 0, anchor="nw", window=form)
        form.bind("<Configure>", lambda e: self.scroll.configure(scrollregion=self.scroll.bbox("all")))
        for row, key in enumerate(analysis.defaults(module)):
            tk.Label(form, text=LABELS[key], bg="white", fg=INK, font=(FONT, 10), anchor="w").grid(
                row=row, column=0, padx=(16, 6), pady=7, sticky="w")
            field = tk.StringVar()
            self.fields[key] = field
            entry = ttk.Entry(form, textvariable=field, width=11, font=("Consolas", 11), justify="right")
            entry.grid(row=row, column=1, padx=5, pady=5)
            field.trace_add("write", self.mark_dirty)
            entry.bind("<Return>", self.update_analysis)
            entry.bind("<FocusIn>", self.reveal)
        self.sidebar = sidebar
        right = tk.Frame(self, bg="white")
        right.pack(fill="both", expand=True)
        self.selector = ttk.Combobox(right, state="readonly", font=(FONT, 12, "bold"))
        self.selector.pack(fill="x", padx=18, pady=(16, 6))
        self.selector.bind("<<ComboboxSelected>>", self.redraw)
        self.summary = tk.Frame(right, bg="#e6f4f2")
        self.summary.pack(side="bottom", fill="x", padx=14, pady=12)
        self.canvas = tk.Canvas(right, bg="white", highlightthickness=0, width=1, height=1)
        self.player = PedalPlayer(right, self.canvas) if module == "pedal_box" else None
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.redraw)
        self.reset()

    def reveal(self, event):
        y = event.widget.winfo_y()
        height = self.scroll.winfo_height()
        if y < self.scroll.canvasy(0) or y+34 > self.scroll.canvasy(height):
            self.scroll.yview_moveto(max(0, y-height/2)/self.scroll.bbox("all")[3])

    def mark_dirty(self, *_):
        self.status.config(text="參數已修改，按 Enter 更新圖表", fg="#946019")

    def reset(self):
        for key, value in analysis.defaults(self.module).items():
            self.fields[key].set(f"{value:.15g}")
        self.scroll.yview_moveto(0)
        self.update_analysis()

    def update_analysis(self, event=None):
        try:
            data = parse(self.fields)
            charts, results = self.calculate(data)
            for _, _, _, series in charts:
                for _, xs, ys in series:
                    if not all(math.isfinite(v) for v in xs+ys):
                        raise ValueError("計算結果超出範圍")
        except (ValueError, ArithmeticError) as error:
            self.status.config(text=f"{error}，圖表尚未更新", fg="#b43d29")
            return
        self.status.config(text="")
        self.charts = charts
        self.levels = analysis.grid(0.1, data["mu"], 10) if "mu" in data else []
        index = max(0, self.selector.current())
        titles = [c[0] for c in charts]
        if self.player:
            self.player.load(data)
            titles.insert(0, "踏板機構動畫")
        self.selector.configure(values=titles)
        self.selector.current(index)
        for widget in self.summary.winfo_children():
            widget.destroy()
        for i, result in enumerate(results):
            tk.Label(self.summary, text=result, bg="#e6f4f2", fg=TEAL if i == 0 else INK,
                     font=(FONT, 10, "bold" if i == 0 else "normal")).grid(
                         row=i//3, column=i%3, padx=8, pady=4, sticky="w")
            self.summary.columnconfigure(i%3, weight=1)
        self.redraw()

    def redraw(self, event=None):
        if not self.charts:
            return
        index = self.selector.current()
        if self.player:
            if index == 0:
                self.player.pack(side="bottom", fill="x", padx=18, before=self.canvas)
                self.player.render()
                return
            self.player.stop_timer()
            self.player.pack_forget()
            index -= 1
        draw(self.canvas, self.charts[index], self.levels)


def create_app():
    root = tk.Tk()
    root.title("煞車系統分析")
    root.geometry(f"{min(1180, root.winfo_screenwidth()-40)}x{min(810, root.winfo_screenheight()-100)}")
    root.minsize(940, 620)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=(FONT, 10), background="#edf2f6", foreground=INK)
    style.configure("TNotebook", borderwidth=0)
    style.configure("TNotebook.Tab", padding=(18, 10))
    style.map("TNotebook.Tab", background=[("selected", TEAL)], foreground=[("selected", "white")])
    style.configure("TButton", padding=(10, 7))
    style.configure("Primary.TButton", background=TEAL, foreground="white")
    style.map("Primary.TButton", background=[("active", "#00655f")])
    style.configure("TEntry", padding=5)
    style.configure("TCombobox", padding=6)
    tk.Label(root, text="煞車系統分析", font=(FONT, 17, "bold"), bg=INK, fg="white",
             anchor="w", padx=23, pady=12).pack(fill="x")
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)
    for title, module, calculate in PAGES:
        notebook.add(Page(notebook, module, calculate), text=title)

    def scroll_form(event):
        page = notebook.nametowidget(notebook.select())
        if str(event.widget).startswith(str(page.sidebar)):
            if page.scroll.bbox("all")[3] > page.scroll.winfo_height():
                page.scroll.yview_scroll(-int(event.delta/120)*3, "units")

    root.bind("<MouseWheel>", scroll_form)
    return root


if __name__ == "__main__":
    create_app().mainloop()
