from ui.app import FaceAuthApp
from database.db import verify_db_exists
import os

if __name__ == "__main__":
    # Ensure database exists
    if not os.path.exists("attendance_system.db"):
        print("Initializing Database...")
        verify_db_exists()
    
    app = FaceAuthApp()
    app.mainloop()
