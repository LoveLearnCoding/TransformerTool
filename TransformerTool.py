import tkinter as tk
from tkinter import ttk, simpledialog, scrolledtext
import re # 用於正則表達式進行輸入清理

class NumberConverterApp:
    """數字格式轉換器的 Tkinter 應用程式，支持多進制輸入和輸出"""

    def __init__(self, master):
        self.master = master
        master.title("數字格式轉換器 (多進制支援)")
        master.geometry("650x500")

        # --- 變數定義 ---
        self.input_base_var = tk.StringVar(master)
        self.input_base_var.set("2 進制")  # 預設輸入進制
        self.group_size_var = tk.StringVar(master)
        self.group_size_var.set("4")  # 預設分組大小
        self.output_format_var = tk.StringVar(master)
        self.output_format_var.set("顯示為 10 進制")  # 預設輸出格式

        # --- 初始化界面 ---
        self.create_widgets()
        # 初始更新
        self.update_grouped_text(None)


    def create_widgets(self):
        # 設置基礎樣式和 padding
        main_frame = ttk.Frame(self.master, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- 1. 上方輸入文字框 (原始輸入) ---
        input_control_frame = ttk.Frame(main_frame)
        input_control_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(input_control_frame, text="1. 輸入進制:").pack(side=tk.LEFT, padx=5)
        input_base_options = ["2 進制", "8 進制", "10 進制", "16 進制"]
        
        self.input_base_menu = ttk.Combobox(input_control_frame, textvariable=self.input_base_var,
                                             values=input_base_options, width=10, state="readonly")
        self.input_base_menu.pack(side=tk.LEFT, padx=5)
        self.input_base_menu.bind("<<ComboboxSelected>>", self.update_grouped_text)
        
        ttk.Label(input_control_frame, text="輸入原始文字:").pack(anchor='w', pady=(5, 0))
        
        self.input_text = scrolledtext.ScrolledText(main_frame, height=5, width=70)
        self.input_text.pack(fill=tk.X, padx=5, pady=5)
        # 綁定按鍵釋放事件，實時更新
        self.input_text.bind("<KeyRelease>", self.update_grouped_text)
        self.add_edit_menu(self.input_text)

        # --- 2. 中間分組邏輯 (分組大小選擇與顯示) ---
        group_frame = ttk.Frame(main_frame)
        group_frame.pack(fill=tk.X, pady=5)

        ttk.Label(group_frame, text="2. 分組大小:").pack(side=tk.LEFT, padx=5)

        group_options = ["2", "4", "8", "自訂..."]
        
        self.group_size_menu = ttk.Combobox(group_frame, textvariable=self.group_size_var, 
                                             values=group_options, width=10, state="readonly")
        self.group_size_menu.pack(side=tk.LEFT, padx=5)
        self.group_size_menu.bind("<<ComboboxSelected>>", self.handle_group_size_change)
        
        ttk.Label(group_frame, text="分組結果 (已清理無效字元):").pack(side=tk.LEFT, padx=(20, 5))
        
        self.grouped_text = scrolledtext.ScrolledText(main_frame, height=3, width=70)
        self.grouped_text.pack(fill=tk.X, padx=5, pady=5)
        self.grouped_text.config(state=tk.DISABLED) 

        # --- 3. 下方轉換邏輯 (輸出格式選擇與顯示) ---
        output_frame = ttk.Frame(main_frame)
        output_frame.pack(fill=tk.X, pady=5)

        ttk.Label(output_frame, text="3. 轉換格式:").pack(side=tk.LEFT, padx=5)
        
        output_options = ["顯示為 16 進制", "顯示為 10 進制", "顯示為 8 進制", "顯示為 2 進制"]
        
        self.output_format_menu = ttk.Combobox(output_frame, textvariable=self.output_format_var, 
                                               values=output_options, width=15, state="readonly")
        self.output_format_menu.pack(side=tk.LEFT, padx=5)
        self.output_format_menu.bind("<<ComboboxSelected>>", self.update_output_text)
        
        ttk.Label(main_frame, text="轉換結果:").pack(anchor='w', pady=(5, 0))
        
        self.output_text = scrolledtext.ScrolledText(main_frame, height=5, width=70)
        self.output_text.pack(fill=tk.X, padx=5, pady=5)
        self.output_text.config(state=tk.DISABLED)


    def add_edit_menu(self, widget):
        """為文字框增加右鍵菜單 (剪下、複製、貼上、復原、重做)"""
        # 注意：ScrolledText (Tkinter Text Widget) 需要額外的設定來啟用 undo/redo
        widget.config(undo=True) 
        
        menu = tk.Menu(self.master, tearoff=0)
        menu.add_command(label="剪下 (Cut)", command=lambda: widget.event_generate("<<Cut>>"))
        menu.add_command(label="複製 (Copy)", command=lambda: widget.event_generate("<<Copy>>"))
        menu.add_command(label="貼上 (Paste)", command=lambda: widget.event_generate("<<Paste>>"))
        menu.add_separator()
        menu.add_command(label="復原 (Undo)", command=lambda: widget.event_generate("<<Undo>>"))
        menu.add_command(label="重做 (Redo)", command=lambda: widget.event_generate("<<Redo>>"))
        
        widget.bind("<Button-3>", lambda event: menu.post(event.x_root, event.y_root))

    def _get_base_value(self, format_str):
        """從進制字串中提取數字進制 (2, 8, 10, 16)"""
        if "16 進制" in format_str: return 16
        if "10 進制" in format_str: return 10
        if "8 進制" in format_str: return 8
        if "2 進制" in format_str: return 2
        return 10 # 預設值

    def _clean_input_by_base(self, raw_text, base):
        """根據選定的進制清理輸入文字，只保留有效字符"""
        
        # 移除所有空白字符 (空格、換行等)
        text = raw_text.replace(" ", "").replace("\n", "").replace("\t", "").upper()
        
        if base == 2:
            # 僅保留 0-1
            return re.sub(r'[^01]', '', text)
        elif base == 8:
            # 僅保留 0-7
            return re.sub(r'[^0-7]', '', text)
        elif base == 10:
            # 僅保留 0-9
            return re.sub(r'[^0-9]', '', text)
        elif base == 16:
            # 僅保留 0-9 和 A-F (因為已經轉大寫)
            return re.sub(r'[^0-9A-F]', '', text)
        return text


    def handle_group_size_change(self, event):
        """處理分組大小下拉選單的變更"""
        if self.group_size_var.get() == "自訂...":
            custom_size = simpledialog.askinteger("自訂分組大小", "請輸入分組的數字 (1-32):", 
                                                parent=self.master, minvalue=1, maxvalue=32)
            if custom_size is not None:
                self.group_size_var.set(str(custom_size))
            else:
                self.group_size_var.set("4") # 如果取消，恢復到預設值
        
        # 觸發更新
        self.update_grouped_text(None)


    def update_grouped_text(self, event):
        """根據輸入和分組大小，更新中間的分組結果"""
        
        group_size = int(self.group_size_var.get())
        input_base = self._get_base_value(self.input_base_var.get())

        raw_text = self.input_text.get("1.0", tk.END)
        # 核心：根據選擇的進制進行清理
        cleaned_text = self._clean_input_by_base(raw_text, input_base)

        # 執行分組
        grouped_result = []
        for i in range(0, len(cleaned_text), group_size):
            grouped_result.append(cleaned_text[i:i + group_size])
        
        # 顯示分組結果
        display_text = " ".join(grouped_result)
        self.grouped_text.config(state=tk.NORMAL)
        self.grouped_text.delete("1.0", tk.END)
        self.grouped_text.insert("1.0", display_text)
        self.grouped_text.config(state=tk.DISABLED)
        
        # 接著更新最終輸出
        self.update_output_text(None)


    def update_output_text(self, event):
        """根據中間的分組內容和選擇的格式，更新最終輸出"""
        
        grouped_content = self.grouped_text.get("1.0", tk.END).strip()
        if not grouped_content:
            self._update_output_display("")
            return

        groups = grouped_content.split()
        
        # 取得輸入和輸出進制
        input_base = self._get_base_value(self.input_base_var.get())
        output_format = self.output_format_var.get()
        
        converted_values = []
        for group in groups:
            if not group: continue # 避免空字串

            # 步驟 1: 將組內容轉換為十進制 (Decimal)
            try:
                decimal_value = int(group, input_base)
            except ValueError:
                # 理論上在 cleaned_text 階段已過濾，但作為安全防護
                converted_values.append(f"<!錯誤>")
                continue

            # 步驟 2: 根據目標格式轉換
            if output_format == "顯示為 16 進制":
                # hex(decimal) 會得到 '0x...'
                converted_values.append(hex(decimal_value)[2:].upper())
            elif output_format == "顯示為 10 進制":
                converted_values.append(str(decimal_value))
            elif output_format == "顯示為 8 進制":
                # oct(decimal) 會得到 '0o...'
                converted_values.append(oct(decimal_value)[2:])
            elif output_format == "顯示為 2 進制":
                # bin(decimal) 會得到 '0b...'
                # 需用 format 函數來確保前面不補零，並移除 '0b'
                converted_values.append(bin(decimal_value)[2:].zfill(len(group))) 
            else:
                converted_values.append("格式錯誤")

        # 顯示結果
        self._update_output_display(" ".join(converted_values))


    def _update_output_display(self, text):
        """私有方法：更新最終輸出文字框"""
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", text)
        self.output_text.config(state=tk.DISABLED)


# --- 執行應用程式 ---
if __name__ == "__main__":
    root = tk.Tk()
    app = NumberConverterApp(root)
    root.mainloop()