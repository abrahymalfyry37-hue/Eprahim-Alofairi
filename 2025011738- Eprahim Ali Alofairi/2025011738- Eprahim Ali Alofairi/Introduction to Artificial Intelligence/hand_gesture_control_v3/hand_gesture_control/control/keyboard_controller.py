"""Small keyboard helper kept separate for future shortcuts."""
class KeyboardController:
    def press(self, key):
        try:
            import pyautogui; pyautogui.press(key); return True
        except Exception: return False
