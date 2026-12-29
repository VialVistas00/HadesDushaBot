"""Low-priority decoder adapter for the standalone prefetch worker."""
import fullvideo

cancelled=None

def gate(size=0):
 raise RuntimeError('prefetch resource gate not installed')

def recognizer():
 gate()
 return fullvideo.recognizer(threads=2)

def scan(bv,page,out,asr):
 return fullvideo.scan(bv,page,out,asr,gate,video_threads=3,throttle=gate,cancelled=cancelled)
