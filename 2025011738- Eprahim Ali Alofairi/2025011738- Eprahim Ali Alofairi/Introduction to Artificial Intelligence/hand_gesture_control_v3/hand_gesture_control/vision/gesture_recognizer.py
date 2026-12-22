"""Explainable normalized gesture recognition plus data for academic visualization."""
from collections import deque
from dataclasses import dataclass
import math
from typing import Dict, Tuple

TIP={"thumb":4,"index":8,"middle":12,"ring":16,"pinky":20}; PIP={"index":6,"middle":10,"ring":14,"pinky":18}; MCP={"index":5,"middle":9,"ring":13,"pinky":17}; FINGERS=("index","middle","ring","pinky")
def distance(a,b): return math.hypot(a.x-b.x,a.y-b.y)
def _safe_scale(lm): return max(distance(lm[0],lm[9]),distance(lm[5],lm[17]),1e-6)
def pinch_distance(landmarks): return distance(landmarks[4],landmarks[8])/_safe_scale(landmarks)
def hand_orientation(landmarks): return math.degrees(math.atan2(landmarks[9].y-landmarks[0].y,landmarks[9].x-landmarks[0].x))
def _finger_extended(lm,finger):
    tip,pip,mcp=TIP[finger],PIP[finger],MCP[finger]; scale=_safe_scale(lm)
    return distance(lm[0],lm[tip])>distance(lm[0],lm[pip])+0.20*scale
def finger_states(landmarks):
    if len(landmarks)<21: return {f:False for f in FINGERS}
    return {f:_finger_extended(landmarks,f) for f in FINGERS}
def _thumb_direction(lm):
    dy=lm[4].y-lm[2].y; scale=_safe_scale(lm)
    if dy < -0.35*scale:return "up"
    if dy > 0.35*scale:return "down"
    return "neutral"
def analyze_landmarks(landmarks):
    states=finger_states(landmarks); normalized_pinch=pinch_distance(landmarks) if len(landmarks)>=21 else 0.0
    coordinates=[(round(point.x,4),round(point.y,4),round(getattr(point,"z",0.0),4)) for point in landmarks[:21]]
    return {"coordinates":coordinates,"finger_states":states,"thumb_direction":_thumb_direction(landmarks) if len(landmarks)>=21 else "neutral","pinch_distance":distance(landmarks[4],landmarks[8]) if len(landmarks)>=21 else 0.0,"normalized_pinch_distance":normalized_pinch,"hand_scale":_safe_scale(landmarks) if len(landmarks)>=21 else 0.0,"orientation_degrees":hand_orientation(landmarks) if len(landmarks)>=21 else 0.0}
def classify(landmarks,pinch_threshold=0.42)->Tuple[str,Dict[str,float]]:
    if len(landmarks)<21:return "Unknown",{"confidence":0.0}
    states=finger_states(landmarks); pinch=pinch_distance(landmarks); count=sum(states.values()); thumb=_thumb_direction(landmarks)
    if pinch<=pinch_threshold and states["index"] and not states["middle"]: return "Pinch",{"pinch_ratio":pinch,"confidence":min(1.0,pinch_threshold/max(pinch,1e-6))}
    if count==4:return "Open Palm",{"confidence":.95,"pinch_ratio":pinch}
    if count==0 and thumb=="up":return "Thumb Up",{"confidence":.9,"pinch_ratio":pinch}
    if count==0 and thumb=="down":return "Thumb Down",{"confidence":.9,"pinch_ratio":pinch}
    if count==0:return "Closed Fist",{"confidence":.85,"pinch_ratio":pinch}
    if states["index"] and states["middle"] and not states["ring"] and not states["pinky"]:return "Two Fingers",{"confidence":.9,"pinch_ratio":pinch}
    if states["index"] and not any(states[f] for f in ("middle","ring","pinky")):return "Index Finger",{"confidence":.9,"pinch_ratio":pinch}
    return "Unknown",{"confidence":.35,"pinch_ratio":pinch}
@dataclass
class StableGesture:
    gesture:str="None"; confidence:float=0.0; samples:int=0
class GestureStabilizer:
    def __init__(self,window_size=5,min_samples=3): self.window_size,self.min_samples=window_size,min_samples; self._history=deque(maxlen=window_size); self.current=StableGesture()
    def update(self,gesture,confidence=0.0):
        self._history.append((gesture,confidence)); counts={}
        for name,_ in self._history: counts[name]=counts.get(name,0)+1
        winner,count=max(counts.items(),key=lambda item:item[1])
        if count>=self.min_samples and winner!="Unknown":
            scores=[s for n,s in self._history if n==winner]; self.current=StableGesture(winner,sum(scores)/len(scores),count)
        return self.current
    def reset(self): self._history.clear(); self.current=StableGesture()
