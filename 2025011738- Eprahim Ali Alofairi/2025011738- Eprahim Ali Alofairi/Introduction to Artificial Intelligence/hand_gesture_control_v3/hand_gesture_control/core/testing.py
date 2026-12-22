"""Offline/interactive gesture testing counters; never executes computer control."""
class GestureTestSession:
    EXPECTED=("Open Palm","Closed Fist","Thumb Up","Thumb Down","Index Finger","Two Fingers","Pinch")
    def __init__(self): self.reset()
    def reset(self): self.results={name:{"success":0,"failed":0,"last":"-"} for name in self.EXPECTED}; self.expected=self.EXPECTED[0]; self.active=False
    def set_expected(self,name):
        if name in self.results:self.expected=name
    def observe(self,recognized):
        if not self.active:return False
        row=self.results[self.expected]; row["last"]=recognized
        if recognized==self.expected:row["success"]+=1; return True
        row["failed"]+=1; return False
    def summary(self):
        success=sum(v["success"] for v in self.results.values()); failed=sum(v["failed"] for v in self.results.values())
        return {"success":success,"failed":failed,"total":success+failed}
