"""Optional street materials and directional sunlight for the streamed world."""
from pathlib import Path
from math import sin,cos,pi
import os
from panda3d.core import (Shader,Texture,OrthographicLens,BitMask32,Camera,
    ShaderAttrib,RenderState,AntialiasAttrib,SamplerState,Vec3)
NAMES=('Low','Medium','High','Ultra')
def read_level(folder):
    if os.getenv('YK_SAFE_GRAPHICS')=='1':return 0
    try:return NAMES.index((folder/'graphics.txt').read_text().strip())
    except (ValueError,OSError,UnicodeError):return 1

def sun(minutes):
    t=(minutes/60-6)*pi/12.5
    return cos(t),-.42,max(.31,sin(t)),max(0,min(1,sin(t)*4))

VERT="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
uniform vec4 p3d_ColorScale;
in vec4 p3d_Vertex;
in vec4 p3d_Color;
in vec4 p3d_MultiTexCoord0;
flat out float material;
out vec3 world;
out vec3 base;
out vec3 tint;
void main(){
 gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
 world=(p3d_ModelMatrix*p3d_Vertex).xyz;
 material=p3d_MultiTexCoord0.x;
 base=p3d_Color.rgb;
 tint=p3d_ColorScale.rgb;
}
"""
FRAG="""#version 130
uniform vec4 sunlight;
uniform vec4 fogtone;
uniform vec3 eye;
uniform vec3 hero;
uniform vec3 anchor;
uniform vec4 options;
uniform sampler2D sunmap;
flat in float material;
in vec3 world;
in vec3 base;
in vec3 tint;
out vec4 color;
float hash(vec2 v){
 vec3 a=fract(v.xyx*vec3(.1031,.11369,.13787));
 a+=dot(a,a.yzx+19.19);
 return fract((a.x+a.y)*a.z);
}
float noise(vec2 p){
 vec2 f=fract(p); f=f*f*(3.-2.*f);
 vec2 a=floor(p);
 return mix(mix(hash(a),hash(a+vec2(1,0)),f.x),mix(hash(a+vec2(0,1)),hash(a+1.),f.x),f.y);
}
float seam(float p,float w){
 float edge=abs(fract(p+.5)-.5);
 float aa=max(.002,fwidth(p));
 return (1.-smoothstep(w,w+aa,edge))*(1.-smoothstep(.12,.45,aa));
}
float shade(vec3 L,vec3 n){
 if(options.x<1.5 || sunlight.w<.001)return 0.;
 vec3 right=normalize(cross(-L,vec3(0,0,1)));
 vec3 up=cross(right,-L);
 vec3 delta=world-anchor;
 vec2 uv=vec2(dot(delta,right),dot(delta,up))/options.y+.5;
 float fade=1.-smoothstep(.38,.49,max(abs(uv.x-.5),abs(uv.y-.5)));
 if(fade<=0.)return 0.;
 float bias=options.w/max(.12,abs(dot(n,L)));
 float z=(89.-dot(delta,L)-bias)/179.;
 float s=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
   s+=step(texture(sunmap,uv+vec2(i,j)*options.z).r,z);
 }
 return fade*s/9.;
}
void main(){
 float dist=length(world-eye);
 vec3 n=normalize(cross(dFdx(world),dFdy(world)));
 vec3 L=normalize(sunlight.xyz);
 vec3 c=base;
 vec2 p=world.xy;
 float nearfade=1.-smoothstep(24.,90.,dist);
 float grain=noise(p*19.)-.5;
 float broad=noise(p*1.1)-.5;
 float fine=1.-smoothstep(.035,.16,length(fwidth(p)));
 bool green=c.g>c.r*1.12 && c.g>c.b*1.15;
 if(material==2. || material==3.){
   float across=abs(n.x)>.707?p.y:p.x;
   float bend=noise(vec2(across*6.,world.z*1.4));
   float fiber=noise(vec2(across*43.+bend*2.,world.z*2.8))-.5;
   c*=1.+fiber*nearfade*(material==2.?.34:.045);
 }else if(green){
   float tufts=noise(vec2(p.x*6.+p.y*2.,p.y*8.+world.z*4.))-.5;
   c*=vec3(.89,1.,.94)*(1.+.16*broad+.20*tufts*nearfade+.24*grain*fine);
   c+=vec3(.034,.025,0.)*sin(.88*p.x+.7*p.y);
 }else if(n.z>.94){
   if(distance(c,vec3(.396,.412,.439))<.04){
     c*=vec3(.86,.895,.94)*(1.+.13*broad+.24*grain*fine);
     c*=1.-.085*seam(p.x*.32+.025*noise(p),.003);
   }else if(c.r>.65 && c.r<.91 && c.b<c.r){
     c*=1.+.09*broad+.15*grain*fine-.12*max(seam(p.x/1.65,.004),seam(p.y/1.65,.004));
   }
 }else if(abs(n.z)<.12){
   float u=abs(n.x)>.707?world.y:world.x;
   float v=world.z;
   if(material==1.){
     float row=v*7.;
     float col=u*3.1+.5*mod(floor(row),2.);
     float mortar=max(seam(row,.035),seam(col,.018));
     c=mix(c*(.88+.22*hash(vec2(floor(col),floor(row)))*nearfade+.11*grain*fine),vec3(.72,.63,.55),mortar*.49);
   }else if(c.b>c.r*1.32 && c.r<.36){
     c=mix(c,vec3(.55,.75,.84),.18+.10*sin(v*1.4));
     c+=.05*noise(vec2(u*.4,v*.7));
   }else if(c.r>.46){
     c*=1.-.105*seam(v*4.6,.025)+.025*sin(v*28.9)*nearfade;
   }
 }else if(n.z>.42 && n.z<.94){
   float row=world.z*10.;
   float col=(abs(n.x)>abs(n.y)?p.y:p.x)*2.6+.5*mod(floor(row),2.);
   c*=.94+.13*(hash(vec2(floor(col),floor(row)))-.5)*nearfade-.21*seam(row,.04)-.13*seam(col,.012);
 }
 float occ=shade(L,n);
 float d=length((world-hero)*vec3(1.,1.,1.6));
 float contact=.22*(1.-smoothstep(.06,.66,d));
 c*=tint*(.91+.13*max(0.,dot(n,L))*sunlight.w);
 c*=1.-contact;
 c*=mix(vec3(1.),vec3(.58,.67,.78),occ*sunlight.w);
 float f=dist*fogtone.w;
 color=vec4(mix(fogtone.rgb,c,exp(-f*f)),1.);
}
"""
MASK=BitMask32.bit(24)
class Graphics:
    def __init__(self,a,g):
        self.a=a;self.g=g;self.level=0;self.buffer=None;self.shader=None
        self.status=''
        self.white=Texture('fallback')
        self.white.setup2dTexture(1,1,Texture.TUnsignedByte,Texture.FRed)
        self.white.setRamImage(bytes([255]))
        self.depth=self.white
        a.sky.hide(MASK)
        a.cam.node().setCameraMask(a.cam.node().getCameraMask() & ~MASK)
        self.apply(read_level(a.save_dir),False)
        a.taskMgr.add(self.update,'city-light',sort=39)
    def shadow(self,res):
        a=self.a
        if self.buffer:
            if hasattr(self,'camera'):
                if self.camera in a.camList:a.camList.remove(self.camera)
                self.camera.removeNode()
                del self.camera
            a.graphicsEngine.removeWindow(self.buffer)
            self.buffer=None;self.depth=self.white
        if not res:return
        b=a.win.makeTextureBuffer('Sun depth',res,res)
        if not b:raise RuntimeError('shadow buffer unavailable')
        self.buffer=b;b.setSort(-100)
        from panda3d.core import GraphicsOutput
        self.depth=Texture('sun depth')
        self.depth.setFormat(Texture.FDepthComponent)
        self.depth.setMinfilter(SamplerState.FTNearest)
        self.depth.setMagfilter(SamplerState.FTNearest)
        b.addRenderTexture(self.depth,GraphicsOutput.RTMBindOrCopy,GraphicsOutput.RTPDepth)
        lens=OrthographicLens();lens.setFilmSize(self.width,self.width);lens.setNearFar(1,180)
        self.camera=a.makeCamera(b,lens=lens,scene=a.render,mask=MASK)
        self.camera.reparentTo(a.render)
        self.camera.node().setInitialState(RenderState.make(ShaderAttrib.makeOff(),1000))
    def apply(self,level,save=True):
        a=self.a
        self.status=''
        self.level=level
        self.width=64 if level==2 else 92
        self.res=(0,0,1024,2048)[level]
        try:
            if level and not self.shader:
                if not a.win.getGsg().getSupportsBasicShaders():raise RuntimeError('Shaders unavailable')
                self.shader=Shader.make(Shader.SL_GLSL,VERT,FRAG)
                if not self.shader:raise RuntimeError('Shader unavailable')
            self.shadow(self.res)
        except Exception as exc:
            print('Graphics fallback:',exc)
            self.level=0;self.status='Fallback to Low'
            self.shadow(0)
        a.render.setAntialias(AntialiasAttrib.MMultisample if self.level else AntialiasAttrib.MNone)
        a.render.setShaderInput('sunmap',self.depth)
        a.render.setShaderInput('options',float(self.level),float(self.width),1./max(1,self.res),.16 if level==2 else .12)
        for root in list(self.g['loaded'].values())+[r for r in a.render.getChildren() if r.getName()=='Knoxville block' and r not in self.g['loaded'].values()]:
            for node in root.findAllMatches('**/=street'):self.bind(node)
            for leaves in root.findAllMatches('**/leaf-clusters'):
                if self.level:leaves.show()
                else:leaves.hide()
        self.sync()
        if save:
            try:
                a.save_dir.mkdir(parents=True,exist_ok=True)
                file=a.save_dir/'graphics.txt'
                tmp=file.with_suffix('.tmp')
                tmp.write_text(NAMES[self.level])
                tmp.replace(file)
            except OSError:self.status='Session only - settings unavailable'
    def bind(self,node):
        node.setTag('street','1')
        if self.level:node.setShader(self.shader)
        else:node.clearShader()
    def sync(self):
        a=self.a
        day,dusk,night=getattr(a,'sky_weights',None) or (1.,0.,0.)
        if self.level and not a.interiors.active:
            a.kitty.body.setColorScaleOff(1)
            a.kitty.body.setColorScale(1-.36*night,1-.12*dusk-.29*night,1-.20*dusk-.08*night,1,2)
        else:a.kitty.body.setColorScaleOff(1)
        if not self.level:return
        if self.shader.getErrorFlag():
            self.apply(0,False);self.status='Shader unavailable - Low';return
        x,y,z=a.camera.getPos(a.render)
        a.render.setShaderInput('eye',Vec3(x,y,z))
        a.render.setShaderInput('hero',a.kitty.body.getPos(a.render))
        f=a.haze
        a.render.setShaderInput('fogtone',*tuple(f.getColor())[:3],f.getExpDensity())
        daylight=sun(a.minutes)
        if self.buffer:
            enabled=daylight[3]>.001 and not a.interiors.active
            self.buffer.setActive(enabled)
        a.render.setShaderInput('sunlight',*daylight)
        center=Vec3(round(x/4)*4,round(y/4)*4,round(z/4)*4)
        a.render.setShaderInput('anchor',center)
        if self.buffer:
            direction=Vec3(*daylight[:3]);direction.normalize()
            self.camera.setPos(center+direction*90)
            self.camera.lookAt(center)
    def update(self,task):
        self.sync()
        return task.cont
