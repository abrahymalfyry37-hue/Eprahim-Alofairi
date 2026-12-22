"""Windows volume control with a cross-platform fallback."""
class VolumeController:
    def __init__(self): self.available=False; self._volume=None
    def _ensure(self):
        if self._volume is not None: return
        try:
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            from comtypes import CLSCTX_ALL
            device=AudioUtilities.GetSpeakers(); interface=device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            self._volume=interface.QueryInterface(IAudioEndpointVolume); self.available=True
        except Exception: self._volume=False; self.available=False
    def change(self, delta):
        self._ensure()
        if not self._volume: return False
        current=self._volume.GetMasterVolumeLevelScalar()
        self._volume.SetMasterVolumeLevelScalar(max(0,min(1,current+delta)), None); return True
