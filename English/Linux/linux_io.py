"""Linux: X11/XWayland Num Lock and SDL2 queued PCM audio."""
import ctypes as c
import sys

KEYS={"F1":112,"F2":113,"F3":114,"space":32,"Return":13,"KP_Enter":13}
KEYS.update({"KP_"+str(n):96+n for n in range(10)})

def translate(event):
    return KEYS.get(event.keysym)


class Lock:
    def __init__(self):
        self.display=None
        self.fallback=True
        try:
            x=self.x=c.CDLL("libX11.so.6")
            x.XOpenDisplay.argtypes=[c.c_char_p]
            x.XOpenDisplay.restype=c.c_void_p
            x.XInternAtom.argtypes=[c.c_void_p,c.c_char_p,c.c_int]
            x.XInternAtom.restype=c.c_ulong
            x.XkbGetNamedIndicator.argtypes=[c.c_void_p,c.c_ulong,c.c_void_p,c.POINTER(c.c_int),c.c_void_p,c.c_void_p]
            x.XQueryKeymap.argtypes=[c.c_void_p,c.c_void_p]
            x.XCloseDisplay.argtypes=[c.c_void_p]
            self.display=x.XOpenDisplay(None)
            if self.display:
                self.atom=x.XInternAtom(self.display,b"Num Lock",1)
        except (OSError,AttributeError):
            self.display=None

    def observe(self,event):
        if event.keysym.startswith("KP_"):
            if event.keysym[3:].isdigit():
                self.fallback=True
            elif event.keysym in ("KP_End","KP_Down","KP_Next","KP_Left","KP_Begin","KP_Right",
                                  "KP_Home","KP_Up","KP_Prior","KP_Insert"):
                self.fallback=False

    def __call__(self):
        if self.display and self.atom:
            state=c.c_int()
            if self.x.XkbGetNamedIndicator(self.display,self.atom,None,c.byref(state),None,None):
                return bool(state.value)
        return self.fallback

    def down(self):
        # Только состояние виртуальной клавиатуры гостя, без чтения текста.
        if self.display:
            bits=(c.c_ubyte*32)()
            if self.x.XQueryKeymap(self.display,bits):
                return bytes(bits)
        return None

    def close(self):
        if self.display:
            self.x.XCloseDisplay(self.display)
            self.display=None


class Spec(c.Structure):
    _fields_=[("freq",c.c_int),("format",c.c_uint16),("channels",c.c_uint8),
              ("silence",c.c_uint8),("samples",c.c_uint16),("padding",c.c_uint16),
              ("size",c.c_uint32),("callback",c.c_void_p),("userdata",c.c_void_p)]


class Sound:
    def __init__(self,rate,tune,synth):
        self.tune=tune
        self.error=True
        self.index=self.device=0
        self.buffer=b""
        self.initialized=False
        self.fmt=0x8010 if sys.byteorder=="little" else 0x9010
        try:
            s=self.s=c.CDLL("libSDL2-2.0.so.0")
            s.SDL_OpenAudioDevice.argtypes=[c.c_char_p,c.c_int,c.POINTER(Spec),c.POINTER(Spec),c.c_int]
            s.SDL_OpenAudioDevice.restype=c.c_uint32
            s.SDL_QueueAudio.argtypes=[c.c_uint32,c.c_void_p,c.c_uint32]
            s.SDL_GetQueuedAudioSize.restype=c.c_uint32
            s.SDL_MixAudioFormat.argtypes=[c.c_void_p,c.c_void_p,c.c_uint16,c.c_uint32,c.c_int]
            s.SDL_MixAudioFormat.restype=None
            if s.SDL_InitSubSystem(0x10)!=0:
                return
            self.initialized=True
            self.notes={n:synth(n).tobytes() for n in set(tune)}
            self.device=s.SDL_OpenAudioDevice(None,0,c.byref(Spec(rate,self.fmt,1,0,256)),None,0)
            if self.device:
                s.SDL_PauseAudioDevice(self.device,0)
                self.error=False
        except (OSError,AttributeError):
            self.close()

    def play(self):
        if self.error:
            return
        s=self.s
        new=self.notes[self.tune[self.index]]
        self.index=(self.index+1)%len(self.tune)
        left=min(len(self.buffer),s.SDL_GetQueuedAudioSize(self.device))
        if left:
            mix=c.create_string_buffer(new,len(new))
            s.SDL_MixAudioFormat(mix,self.buffer[-left:],self.fmt,left,100)
            new=mix.raw
        s.SDL_ClearQueuedAudio(self.device)
        self.buffer=new
        self.error=s.SDL_QueueAudio(self.device,new,len(new))!=0

    def close(self):
        if self.device:
            self.s.SDL_CloseAudioDevice(self.device)
            self.device=0
        if self.initialized:
            self.s.SDL_QuitSubSystem(0x10)
            self.initialized=False
