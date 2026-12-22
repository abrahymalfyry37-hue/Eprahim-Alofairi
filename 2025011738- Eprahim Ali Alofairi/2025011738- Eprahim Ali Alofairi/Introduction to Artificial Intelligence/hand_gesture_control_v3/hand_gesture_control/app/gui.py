"""Version 3 academic demonstration interface."""
import time
try: import customtkinter as ctk
except ImportError: ctk=None
from PIL import Image
from app.styles import COLORS
from core.config import AppConfig
from core.gesture_manager import GestureManager
from core.performance import PerformanceMonitor
from core.testing import GestureTestSession
from control.mouse_controller import MouseController
from control.volume_controller import VolumeController
from vision.camera import CameraWorker
from vision.hand_detector import HandDetector
from vision.gesture_recognizer import classify,analyze_landmarks,GestureStabilizer

class HandGestureApp:
    def __init__(self):
        if ctk is None: raise RuntimeError("CustomTkinter is not installed. Run: pip install -r requirements.txt")
        ctk.set_appearance_mode("dark"); ctk.set_default_color_theme("blue")
        self.config=AppConfig.load(); self.root=ctk.CTk(); self.root.title("Hand Gesture Control — Version 3"); self.root.geometry("1320x850"); self.root.minsize(1050,700); self.root.protocol("WM_DELETE_WINDOW",self.close)
        self.camera=None; self.detector=None; self.stabilizer=GestureStabilizer(); self.performance=PerformanceMonitor(); self.testing=GestureTestSession(); self._build()
    def label(self,p,text,size=14,bold=False): return ctk.CTkLabel(p,text=text,font=ctk.CTkFont(size=size,weight="bold" if bold else "normal"))
    def _build(self):
        self.root.grid_columnconfigure(1,weight=1); self.root.grid_rowconfigure(0,weight=1)
        nav=ctk.CTkFrame(self.root,width=200,corner_radius=0); nav.grid(row=0,column=0,sticky="nsew"); nav.grid_propagate(False); self.label(nav,"Gesture Control",20,True).pack(pady=(28,22))
        self.pages=ctk.CTkTabview(self.root); self.pages.grid(row=0,column=1,sticky="nsew",padx=16,pady=16)
        tabs=("Dashboard","Algorithm Visualization","Gesture Testing","Gesture Guide","Settings","Activity Log")
        for t in tabs:self.pages.add(t); ctk.CTkButton(nav,text=t,command=lambda x=t:self.pages.set(x),fg_color="transparent",anchor="w").pack(fill="x",padx=12,pady=3)
        self.build_dashboard(self.pages.tab("Dashboard")); self.build_visual(self.pages.tab("Algorithm Visualization")); self.build_testing(self.pages.tab("Gesture Testing")); self.build_guide(self.pages.tab("Gesture Guide")); self.build_settings(self.pages.tab("Settings")); self.build_log(self.pages.tab("Activity Log"))
        self.mouse=MouseController(self.config.mouse_sensitivity,self.config.smoothing,self.config.screen_margin,self.config.click_cooldown_seconds); self.volume=VolumeController(); self.manager=GestureManager(self.mouse,self.volume,self.config,self.log_action)
    def build_dashboard(self,p):
        p.grid_columnconfigure(0,weight=3); p.grid_columnconfigure(1,weight=1); p.grid_rowconfigure(1,weight=1); self.label(p,"Real-Time Dashboard",24,True).grid(row=0,column=0,columnspan=2,sticky="w",pady=12)
        self.preview=ctk.CTkLabel(p,text="Camera stopped",fg_color="#080a0d"); self.preview.grid(row=1,column=0,sticky="nsew",padx=(0,14)); panel=ctk.CTkFrame(p); panel.grid(row=1,column=1,sticky="nsew")
        self.status=self.label(panel,"● Camera: stopped"); self.status.pack(anchor="w",padx=15,pady=(18,6)); self.hand_status=self.label(panel,"Hand: not detected"); self.hand_status.pack(anchor="w",padx=15,pady=6); self.gesture=self.label(panel,"Gesture: None",19,True); self.gesture.pack(anchor="w",padx=15,pady=6); self.confidence=self.label(panel,"Confidence: 0% | Stability: 0%",13); self.confidence.pack(anchor="w",padx=15,pady=5); self.control_label=self.label(panel,"Control: DISABLED",14,True); self.control_label.pack(anchor="w",padx=15,pady=8); self.action=self.label(panel,"Action: None",13); self.action.pack(anchor="w",padx=15,pady=5)
        self.perf_label=self.label(panel,"FPS: 0.0\nFrame: 0.0 ms\nRecognition: 0.0 ms",13); self.perf_label.pack(anchor="w",padx=15,pady=15)
        box=ctk.CTkFrame(panel); box.pack(fill="x",padx=10,pady=10)
        for i,(t,cmd,col) in enumerate((("Start Camera",self.start,"#2563eb"),("Stop Camera",self.stop,"#4b5563"),("Enable Control",lambda:self.set_control(True),"#15803d"),("EMERGENCY STOP",lambda:self.set_control(False),"#b91c1c"))): ctk.CTkButton(box,text=t,command=cmd,fg_color=col).grid(row=i//2,column=i%2,sticky="ew",padx=3,pady=3)
    def build_visual(self,p):
        p.grid_columnconfigure(0,weight=2); p.grid_columnconfigure(1,weight=1); p.grid_rowconfigure(1,weight=1); self.label(p,"Algorithm Visualization",24,True).grid(row=0,column=0,columnspan=2,sticky="w",pady=10)
        self.visual_preview=ctk.CTkLabel(p,text="Start camera to visualize landmarks",fg_color="#080a0d"); self.visual_preview.grid(row=1,column=0,sticky="nsew",padx=(0,14)); self.visual_text=ctk.CTkTextbox(p,width=370); self.visual_text.grid(row=1,column=1,sticky="nsew"); self.visual_text.insert("end","Pipeline:\n1. MediaPipe detects 21 landmarks.\n2. Palm scale normalizes distances.\n3. Finger tip/PIP distances determine states.\n4. Thumb-index ratio detects Pinch.\n5. Temporal voting stabilizes output.\n\nLandmark data will appear here."); self.visual_text.configure(state="disabled")
    def build_testing(self,p):
        self.label(p,"Gesture Testing Mode",24,True).pack(anchor="w",pady=10); self.test_status=self.label(p,"Control actions are disabled in this mode",14,True); self.test_status.pack(anchor="w",pady=5)
        row=ctk.CTkFrame(p); row.pack(fill="x",pady=8); self.expected_var=ctk.StringVar(value=self.testing.expected); ctk.CTkOptionMenu(row,variable=self.expected_var,values=list(self.testing.results),command=self.choose_expected).pack(side="left",padx=8); ctk.CTkButton(row,text="Start Test Mode",command=self.start_testing,fg_color="#15803d").pack(side="left",padx=8); ctk.CTkButton(row,text="Stop / Reset",command=self.stop_testing,fg_color="#b91c1c").pack(side="left",padx=8)
        self.test_result=ctk.CTkTextbox(p,height=350); self.test_result.pack(fill="both",expand=True,pady=8); self.refresh_test()
    def build_guide(self,p):
        self.label(p,"Gesture Guide",24,True).pack(anchor="w",pady=10); ctk.CTkLabel(p,text="Open Palm — enable control\nClosed Fist — pause control\nIndex Finger — move cursor\nPinch — guarded mouse click\nTwo Fingers — screenshot\nThumb Up / Down — Windows volume",justify="left",font=ctk.CTkFont(size=16),text_color=COLORS["muted"]).pack(anchor="w",pady=15)
    def build_settings(self,p):
        self.label(p,"Settings",24,True).grid(row=0,column=0,columnspan=2,sticky="w",pady=10); p.grid_columnconfigure(1,weight=1); fields=[("Camera index","camera_index",str(self.config.camera_index)),("Detection confidence","detection_confidence",str(self.config.detection_confidence)),("Tracking confidence","tracking_confidence",str(self.config.tracking_confidence)),("Mouse sensitivity","mouse_sensitivity",str(self.config.mouse_sensitivity)),("Click cooldown","click_cooldown_seconds",str(self.config.click_cooldown_seconds)),("Screenshot directory","screenshot_directory",self.config.screenshot_directory)]; self.vars={}
        for r,(t,k,v) in enumerate(fields): self.label(p,t).grid(row=r+1,column=0,sticky="w",padx=8,pady=7); self.vars[k]=ctk.StringVar(value=v); ctk.CTkEntry(p,textvariable=self.vars[k]).grid(row=r+1,column=1,sticky="ew",padx=8,pady=7)
        row=len(fields)+2; self.gesture_vars={}; self.label(p,"Enabled gestures",16,True).grid(row=row,column=0,sticky="w",pady=10); row+=1
        for n,e in self.config.enabled_gestures.items(): self.gesture_vars[n]=ctk.BooleanVar(value=e); ctk.CTkCheckBox(p,text=n,variable=self.gesture_vars[n]).grid(row=row,column=0,sticky="w",padx=8,pady=2); row+=1
        ctk.CTkButton(p,text="Save Settings",command=self.save_settings,fg_color="#15803d").grid(row=row,column=0,columnspan=2,pady=15); self.settings_message=self.label(p,""); self.settings_message.grid(row=row+1,column=0,columnspan=2)
    def build_log(self,p): self.label(p,"Activity Log",24,True).pack(anchor="w",pady=10); self.log=ctk.CTkTextbox(p); self.log.pack(fill="both",expand=True); self.log.configure(state="disabled")
    def choose_expected(self,name): self.testing.set_expected(name); self.refresh_test()
    def start_testing(self): self.testing.active=True; self.set_control(False,write_log=False); self.test_status.configure(text="TEST MODE ACTIVE — no computer actions will execute",text_color=COLORS["warning"])
    def stop_testing(self): self.testing.reset(); self.testing.active=False; self.set_control(False,write_log=False); self.test_status.configure(text="Control actions are disabled in this mode"); self.refresh_test()
    def refresh_test(self):
        if not hasattr(self,"test_result"):return
        s=self.testing.summary(); text=f"Expected: {self.testing.expected}\nSummary: {s['success']} successful / {s['failed']} failed\n\n"
        for n,r in self.testing.results.items(): text+=f"{n}: success={r['success']} failed={r['failed']} last={r['last']}\n"
        self.test_result.configure(state="normal"); self.test_result.delete("1.0","end"); self.test_result.insert("end",text); self.test_result.configure(state="disabled")
    def save_settings(self):
        try:
            for k,v in self.vars.items(): setattr(self.config,k,int(v.get()) if k=="camera_index" else (float(v.get()) if k!="screenshot_directory" else v.get()))
            self.config.enabled_gestures={k:v.get() for k,v in self.gesture_vars.items()}; self.config.save(); self.mouse.sensitivity=self.config.mouse_sensitivity; self.mouse.click_cooldown=self.config.click_cooldown_seconds; self.settings_message.configure(text="Settings saved",text_color=COLORS["success"])
        except (ValueError,OSError) as e:self.settings_message.configure(text=f"Invalid settings: {e}",text_color=COLORS["danger"])
    def log_action(self,text):
        self.action.configure(text=f"Action: {text}"); self.log.configure(state="normal"); self.log.insert("end",f"{time.strftime('%H:%M:%S')}  {text}\n"); self.log.see("end"); self.log.configure(state="disabled")
    def set_control(self,value,write_log=True): self.manager.set_control(value); self.control_label.configure(text=f"Control: {'ACTIVE' if value else 'DISABLED'}",text_color=COLORS["success"] if value else COLORS["danger"]); write_log and self.log_action("Computer control enabled" if value else "EMERGENCY STOP — control disabled")
    def start(self):
        if self.camera and self.camera.running:return
        try:self.detector=HandDetector(self.config.max_hands,self.config.detection_confidence,self.config.tracking_confidence)
        except Exception as e:self.status.configure(text=f"● Error: {e}"); return
        self.camera=CameraWorker(self.config.camera_index,self.process_frame,lambda e:self.root.after(0,lambda:self.status.configure(text=f"● Camera error: {e}"))); self.camera.start(); self.status.configure(text="● Camera: running",text_color=COLORS["success"])
    def stop(self):
        if self.camera:self.camera.stop(); self.camera=None
        if self.detector:self.detector.close(); self.detector=None
        self.stabilizer.reset(); self.preview.configure(image=None,text="Camera stopped"); self.visual_preview.configure(image=None,text="Start camera to visualize landmarks"); self.status.configure(text="● Camera: stopped",text_color=COLORS["muted"])
    def process_frame(self,frame):
        started=time.perf_counter()
        try:
            hands=self.detector.process(frame); detection_conf=self.config.detection_confidence if hands else 0.0
            if hands:
                hand=hands[0]; self.detector.draw(frame,hand); rs=time.perf_counter(); raw,info=classify(hand.landmarks,self.config.pinch_threshold); recognition_ms=(time.perf_counter()-rs)*1000; stable=self.stabilizer.update(raw,info.get("confidence",0));
                if self.testing.active:self.testing.observe(stable.gesture); action=None
                else: action=self.manager.handle(stable.gesture,hand.landmarks)
                details=analyze_landmarks(hand.landmarks); self.root.after(0,lambda s=stable,a=action,d=details:self.update_ui(s,a,d,True))
            else: recognition_ms=0; self.root.after(0,lambda:self.update_ui(None,None,None,False))
            metrics=self.performance.record((time.perf_counter()-started)*1000,recognition_ms,detection_conf,self.stabilizer.current.confidence); self.root.after(0,lambda m=metrics:self.update_performance(m));
            import cv2
            rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB); image=Image.fromarray(rgb); image.thumbnail((900,650)); self.root.after(0,lambda im=image:self.show_frame(im))
        except Exception as e:self.root.after(0,lambda:self.status.configure(text=f"● Processing error: {e}"))
    def show_frame(self,image):
        try:
            from PIL import ImageTk; photo=ImageTk.PhotoImage(image); self.preview.configure(image=photo,text=""); self.preview.image=photo; self.visual_preview.configure(image=photo,text=""); self.visual_preview.image=photo
        except Exception: pass
    def update_ui(self,stable,action,details,detected):
        self.hand_status.configure(text="Hand: detected" if detected else "Hand: not detected")
        if stable:self.gesture.configure(text=f"Gesture: {stable.gesture}"); self.confidence.configure(text=f"Confidence: {stable.confidence:.0%} | Stability: {stable.samples} samples")
        if details:
            states=", ".join(f"{k}:{'UP' if v else 'DOWN'}" for k,v in details['finger_states'].items()); coords="\n".join(f"{i:02d}: ({x:.4f}, {y:.4f}, {z:.4f})" for i,(x,y,z) in enumerate(details['coordinates'])); text=f"Landmarks: 21\n\nCoordinates (x, y, z):\n{coords}\n\nOrientation: {details['orientation_degrees']:.1f}°\nThumb-index distance: {details['pinch_distance']:.4f}\nNormalized distance: {details['normalized_pinch_distance']:.4f}\nFinger states: {states}\n\nGesture: {stable.gesture}\nConfidence: {stable.confidence:.2%}\n\nClassification uses:\nnormalized distance = distance / palm scale\nfinger state = wrist-tip distance > wrist-PIP distance + threshold"
            self.visual_text.configure(state="normal"); self.visual_text.delete("1.0","end"); self.visual_text.insert("end",text); self.visual_text.configure(state="disabled")
        self.refresh_test()
    def update_performance(self,m): self.perf_label.configure(text=f"FPS: {m['fps']:.1f}\nFrame: {m['frame_processing_ms']:.2f} ms\nRecognition: {m['gesture_recognition_ms']:.2f} ms\nDetection threshold: {m['detection_confidence']:.0%}")
    def close(self): self.set_control(False,write_log=False); self.stop(); self.root.destroy()
    def run(self): self.root.mainloop()
