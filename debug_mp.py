import mediapipe as mp
print(f"File: {mp.__file__}")
print(f"Dir: {dir(mp)}")
try:
    import mediapipe.python.solutions
    print("Found mediapipe.python.solutions")
except ImportError as e:
    print(f"Error importing solutions: {e}")
