import customtkinter as ctk
from database.db import get_attendance_history
from tkinter import ttk

class AdminPage(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.label = ctk.CTkLabel(self, text="Attendance Logs", font=ctk.CTkFont(size=24, weight="bold"))
        self.label.pack(pady=20)
        
        # Table of logs
        # Using Treeview from standard tkinter because customtkinter doesn't have a table widget yet
        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        columns = ("timestamp", "name", "status")
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show="headings")
        self.tree.heading("timestamp", text="Time")
        self.tree.heading("name", text="Name")
        self.tree.heading("status", text="Status")
        
        self.tree.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Initial load
        self.refresh_data()
        
    def refresh_data(self):
        # clear existing
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        logs = get_attendance_history()
        for log in logs:
            self.tree.insert("", "end", values=log)
            
    def on_show(self):
        pass
        
    def on_hide(self):
        pass
