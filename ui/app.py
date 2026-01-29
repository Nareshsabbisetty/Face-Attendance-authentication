import tkinter as tk
import customtkinter as ctk
from .pages.register_page import RegisterPage
from .pages.attendance_page import AttendancePage
from .pages.admin_page import AdminPage

ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class FaceAuthApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Face Auth Attendance System")
        self.geometry("1000x700")
        
        # Shared resources or session state could go here
        
        # Grid layout 1x2 (Sidebar, Main Content)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Setup Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="FaceAuth\nSystem", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.sidebar_button_1 = ctk.CTkButton(self.sidebar_frame, text="Attendance", command=self.show_attendance)
        self.sidebar_button_1.grid(row=1, column=0, padx=20, pady=10)
        
        self.sidebar_button_2 = ctk.CTkButton(self.sidebar_frame, text="Register User", command=self.show_register)
        self.sidebar_button_2.grid(row=2, column=0, padx=20, pady=10)
        
        self.sidebar_button_3 = ctk.CTkButton(self.sidebar_frame, text="Admin / Logs", command=self.show_admin)
        self.sidebar_button_3.grid(row=3, column=0, padx=20, pady=10)

        # Main Content Area
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        self.frames = {}
        
        # Initialize Pages
        for F in (AttendancePage, RegisterPage, AdminPage):
            page_name = F.__name__
            frame = F(parent=self.main_frame, controller=self)
            self.frames[page_name] = frame
            # Stack them on top of each other
            frame.grid(row=0, column=0, sticky="nsew")

        # Start with Attendance Page
        self.show_attendance()

    def show_attendance(self):
        self._show_frame("AttendancePage")

    def show_register(self):
        self._show_frame("RegisterPage")

    def show_admin(self):
        self._show_frame("AdminPage")
        # Reload data when showing admin
        self.frames["AdminPage"].refresh_data()

    def _show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        
        # If the page has an 'on_show' method, call it (e.g. to start camera)
        if hasattr(frame, 'on_show'):
            frame.on_show()
            
        # Stop camera on other pages if they have 'on_hide'
        for name, other_frame in self.frames.items():
            if name != page_name and hasattr(other_frame, 'on_hide'):
                other_frame.on_hide()
