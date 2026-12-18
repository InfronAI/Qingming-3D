// A single time sample per exposure. Projected rays, lens integration and
// penumbra sampling are spatial. No history or velocity buffers are bound.
#include <metal_stdlib>
using namespace metal;
struct Vertex {float4 p;float4 n;};
struct Transform {float4 x,y,z;};
struct Pigment {float4 base,grain,relief,emission;};
struct Hit {
    float4 clip [[position]];
    float3 world;
    float3 local;
    float4 normal;
    uint tag [[flat]];
};
struct Paint {half4 rgb [[color(0)]];half4 frame [[color(1)]];};
typedef constant float4 *Scene;
typedef array<depth2d<float>,6> Dome;
constant float pi=3.14159265359f;
constant float zl=240.0f;
constexpr sampler imageSampler(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
constexpr sampler nearestSampler(coord::normalized,address::clamp_to_edge,filter::nearest);
constexpr sampler shadowSampler(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
float3 world(Transform m,float4 v){return float3(dot(m.x,v),dot(m.y,v),dot(m.z,v));}
float3 projectSun(Scene u,float3 p,uint i){
    uint j=16+i*3;
    float4 w=float4(p,1);
    return float3(dot(u[j],w),dot(u[j+1],w),dot(u[j+2],w));
}
float3 mirror(float3 v){return v*float3(1,1,-1);}
float4 projectEye(Scene s,float3 ray) {
    float depth=dot(ray,s[3].xyz);
    return float4(dot(ray,s[1].xyz)*s[1].w,dot(ray,s[2].xyz)*s[1].w*2,depth-s[0].w,depth);
}
vertex float4 fromSun(uint id [[vertex_id]], device const Vertex *a [[buffer(0)]],
    device const uint4 *faces [[buffer(1)]], device const Transform *m [[buffer(2)]],
    Scene s [[buffer(4)]],constant int& pass [[buffer(5)]]){
    uint4 f=faces[id/3];
    float3 v=world(m[f.w>>16],a[f[id%3]].p);
    float3 u=projectSun(s,v,pass);
    return float4(u.x*2-1,1-u.y*2,u.z,1);
}
vertex Hit fromEye(uint id [[vertex_id]],device const Vertex *a [[buffer(0)]],
    device const uint4 *faces [[buffer(1)]],device const Transform *m [[buffer(2)]],
    Scene s [[buffer(4)]],constant int& pass [[buffer(5)]]) {
    uint4 f=faces[id/3];
    Vertex q=a[f[id%3]];
    Transform t=m[f.w>>16]; Hit h;
    h.world=world(t,q.p);
    h.clip=projectEye(s,(pass==-2 ? mirror(h.world) : h.world)-s[0].xyz);
    h.clip.xy+=s[13].xy*h.clip.w;
    h.normal=float4(world(t,float4(q.n.xyz,0)),q.n.w);
    h.local=q.p.xyz;
    h.tag=f.w&65535u;
    return h;
}

inline float sq(float a){return a*a;}
inline float pow5(float a){return sq(a*a)*a;}
inline float3 unit(float3 v){return v*rsqrt(max(1.e-19f,dot(v,v)));}
inline float hash(float3 p) {
    p=fract(p*float3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33f);
    return fract((p.x+p.y)*p.z);
}
inline float noise(float3 p) {
    float3 a=floor(p),q=fract(p); q=q*q*(3-2*q);
    float4 r=mix(float4(hash(a),hash(a+float3(1,0,0)),hash(a+float3(0,1,0)),hash(a+float3(1,1,0))),
                 float4(hash(a+float3(0,0,1)),hash(a+float3(1,0,1)),hash(a+float3(0,1,1)),hash(a+1)),q.z);
    float2 s=mix(r.xy,r.zw,q.y);return mix(s.x,s.y,q.x);
}
inline float fBm(float3 p){
    return noise(p)*.605f+noise(p*2.11f+1.2f)*.271f+noise(4.19f*p.zxy)*.124f;
}
float3 sky(Scene s,float3 ray){
    float ht=saturate(ray.z*2.04f);
    float3 low=float3(1.88f,1.56f,1.13f),mid=float3(1.08f,1.235f,1.22f);
    float3 color=mix(mix(low,mid,saturate(ht/.42f)),float3(.42f,.66f,.76f),saturate((ht-.42f)/.58f));
    float cloud=fBm(ray*float3(3.3f,3.3f,11.18f)+float3(17.73f,s[2].w*.0014f,4.86f));
    color=mix(color,float3(2.13f,1.9f,1.63f),.69f*smoothstep(.475f,.77f,cloud));
    float sun=max(0.f,dot(ray,s[4].xyz));
    float3 glow=(pow(sun,15.f)*.25f+pow(sun,90.f)*.82f+pow(sun,1400.f)*3.3f)*s[5].xyz;
    return color*.8f*s[6].xyz+glow*s[10].z;
}
inline float2 spiral(float2 a) {
    return float2(-.73736888f*a.x-.67549029f*a.y,.67549029f*a.x-.73736888f*a.y);
}
inline float2 axis(float2 p) {
    float r=6.2831853f*fract(52.982f*fract(dot(p,float2(.06711056f,.00583715f))));
    return float2(cos(r),sin(r));
}
float pcss(depth2d<float> map,Scene s,int k,float3 p,float3 n,float2 screen){
    float span=s[40+k].w;
    float dx=1.f/map.get_width();
    float dy=span*dx;
    float nl=dot(n,s[4].xyz);
    float3 q=projectSun(s,p+dy*(n*.91f+s[4].xyz*.37f),k);
    if(any(abs(q.xy-.5f)>.5f))return 1.f;
    float2 v=axis(screen+13.164f*s[12].x);
    float sum=0,count=0;
    float radius=clamp(.14f/span,2.f*dx,.044f);
    for(int i=0;i<10;i++){
        float2 off=v*radius*sqrt((float(i)+.25f)*.1f);
        float z=map.sample(nearestSampler,q.xy+off);
        float gap=(q.z-z)*zl;
        float m=step(dy*.58f,gap-abs(1.f-nl)*span*length(off));
        sum+=m*gap;count+=m;
        v=spiral(v);
    }
    float pen=clamp(s[10].x*sum/max(count,1.f)/span,dx*.56f,.024f);
    float shade=0;
    for(int i=0;i<20;i++){
        float2 off=pen*sqrt((float(i)+.5f)*.05f)*v;
        float bias=length(off)*span*clamp((1.f-nl)*1.25f,.01f,.86f)/zl;
        shade+=map.sample_compare(shadowSampler,q.xy+off,q.z-bias);
        v=spiral(v);
    }
    return shade*.05f;
}
float shade(depth2d<float> wide,depth2d<float> close,Scene s,float3 p,float3 n,float2 screen) {
    float2 r=abs(projectSun(s,p,1).xy-.5f);
    float fade=smoothstep(.41f,.49f,max(r.x,r.y));
    float near=fade<1.f ? pcss(close,s,1,p,n,screen) : 1.f;
    if(fade==0.f)return near;
    return mix(near,pcss(wide,s,0,p,n,screen),fade);
}
float2 daylight(Dome dome,Scene s,float3 p,float3 n){
    float2 weight=float2(.036f),light=float2(.022f);
    for(int k=0;k<int(s[8].w);k++){
        float3 v=s[42+k].xyz;float span=s[42+k].w;
        float cosN=max(0.f,dot(n,v));
        float dx=1.f/dome[k].get_width();
        float3 q=projectSun(s,p+dx*span*(n*1.12f+v*.56f),k+2);
        float2 w=(.022f+cosN)*(v.z>0 ? float2(1,0) : float2(0,1));
        float2 edge=abs(q.xy-.5f);
        float left=smoothstep(.416f,.5f,max(edge.x,edge.y));
        float sum=0.f;
        float pen=min(.28f/span,.022f);
        float2 disk=float2(.81f,.58643f);
        for(int j=0;j<6;j++){
            float radius=pen*sq((j+.17f)/6.f);
            sum+=dome[k].sample_compare(shadowSampler,q.xy+disk*radius,q.z-radius*span*(.91f-.76f*cosN)/zl);
            disk=spiral(disk);
        }
        light+=mix(sum/6.f,.84f,left)*w;weight+=w;
    }
    return s[8].w>0.f ? light/weight : .9f;
}
float3 humid(Scene s,float3 c,float d){
    float f=saturate((d-s[11].x)/s[11].y);
    return mix(c,s[7].xyz,s[7].w*f*f);
}
inline float3 relief(float3 v,float h,float3 n,float k){
    float3 dx=dfdx(v),dy=dfdy(v);
    float3 a=cross(dy,n),b=cross(n,dx);
    float det=dot(dx,a);
    float3 gradient=(a*dfdx(h)+b*dfdy(h))*(sign(det)/max(abs(det),1.e-15f));
    return unit(n-clamp(gradient*k,-.34f,.34f));
}
inline float3 specular(float3 n,float3 v,float3 l,float3 base,float rough,float metal){
    float3 h=unit(v+l);
    float nv=max(.006f,dot(n,v)),nl=saturate(dot(n,l)),nh=saturate(dot(n,h));
    float a2=max(.00034f,sq(sq(rough)));
    float d=a2/max(.0000001f,sq(1+nh*nh*(a2-1)));
    float g=.5f/(nl*sqrt(nv*nv*(1-a2)+a2)+nv*sqrt(nl*nl*(1-a2)+a2)+.0005f);
    float3 fresnel=mix(mix(float3(.0264f),base,metal),float3(1),pow5(1-saturate(dot(h,v))));
    return min(d*g*fresnel,4.f);
}
inline float3 surfNormal(Hit h,float3 view) {
    float3 n=unit((h.tag&32768u) ? h.normal.xyz : cross(dfdx(h.world),dfdy(h.world)));
    return dot(n,view)<0.f ? -n : n;
}
float3 light(Scene s,Hit h,Pigment m,float3 v,thread float3 &n,
             depth2d<float> wide,depth2d<float> close,Dome dome){
    float3 base=m.base.xyz;
    float rough=m.base.w,metal=m.relief.x;
    if(m.grain.w>0){
        float3 q=h.local*m.grain.xyz;
        float freq=length(fwidth(q));
        float grain=(fBm(q)-.5f)*(1-smoothstep(.26f,1.72f,freq));
        base*=1.f+(m.grain.w*2.09f)*grain;
        if(m.relief.y>0.f)n=relief(h.world,grain,n,m.relief.y*.41f);
    }
    float noL=max(0.f,dot(n,s[4].xyz));
    float lambert=noL>0.f ? shade(wide,close,s,h.world,n,h.clip.xy) : 0.f;
    float2 ambient=daylight(dome,s,h.world,n);
    float up=.5f+.5f*n.z;
    float3 env=float3(.633f,.748f,.813f)*ambient.x*up;
    float3 shore=float3(.525f,.428f,.31f);
    float3 pool=float3(.49f,.515f,.415f);
    float beneath=(1.f-smoothstep(3.f,9.f,abs(h.world.y)))*(1.f-smoothstep(8.f,13.f,abs(h.world.x)))*s[10].w;
    float3 bounce=mix(shore,pool,beneath)*(.175f+.825f*ambient.y)*(1.f-up);
    // Under the arch, the bright river replaces the open sky as the
    // dominant diffuse source. Preserve the contact shadow between logs.
    float underside=beneath*(1.f-smoothstep(-.9f,-.02f,n.z))*smoothstep(2.5f,4.3f,h.world.z);
    float3 caustic=float3(1.11f,1.14f,.938f)*pow(ambient.y,1.81f);
    float3 spill=float3(.111f,.092f,.071f)*(1.f-.74f*ambient.x);
    float3 indirect=(env+mix(bounce+spill,caustic+.022f,underside))*s[6].xyz;
    float3 skyLight=indirect*(base*(1-metal*.85f)+.016f);
    float3 reflected=reflect(-v,n);
    skyLight+=indirect*(metal*base+.013f)*max(0.f,reflected.z);
    skyLight+=max(0.f,1.f-dot(v,n))*sq(1.f-dot(v,n))*indirect*.067f*(1-rough);
    float3 sun=s[5].xyz*s[4].w*noL*lambert/pi;
    float3 highlight=specular(n,v,s[4].xyz,base,rough,metal);
    return skyLight+sun*(base*(1.f-metal)+highlight)+m.emission.xyz;
}
fragment half4 glint(Hit h [[stage_in]],device const Pigment *pig [[buffer(3)]], Scene s [[buffer(4)]],
             depth2d<float> wide [[texture(0)]],depth2d<float> close [[texture(1)]],Dome dome [[texture(3)]]){
    if(h.world.z<-.035f)discard_fragment();
    Pigment m=pig[h.tag&32767u];
    float3 v=mirror(s[0].xyz)-h.world;
    float3 n=surfNormal(h,v);
    float3 c=light(s,h,m,unit(v),n,wide,close,dome);
    return half4(half3(humid(s,c,length(v))),1);
}
// Water geometry carries a changing wash field and true displaced normals.
// Reflect a second, clipped camera frustum in the river, never an old picture.
float3 river(Scene s,Hit h,float3 v,thread float3 &n,depth2d<float> wide,depth2d<float> close,
              Dome dome,texture2d<half> reflection) {
    float time=s[2].w;
    float3 x=h.world;
    float3 a=x*float3(1.36f,3.15f,1)+time*float3(.039f,-.534f,.14f);
    float3 b=x*float3(5.2f,9.5f,1)+time*float3(-.225f,-.81f,.14f);
    float rough=fBm(a)*.023f+fBm(b)*.0037f;
    float3 q=(x+time*float3(.041f,-.21f,.17f))*float3(11,16,18);
    float foam=h.normal.w*(.05f+.9f*fBm(q));
    float white=smoothstep(.12f,.72f,foam)*mix(.55f,1.f,smoothstep(.35f,.6f,foam));
    n=relief(x,rough+.010f*foam,n,.78f);
    float3 r=reflect(-v,n);
    float nl=max(0.f,dot(n,s[4].xyz)),nv=clamp(dot(v,n),0.f,1.f);
    float direct=shade(wide,close,s,x,n,h.clip.xy);
    float daylightFactor=daylight(dome,s,x,n).x;
    float albedo=fBm(x*.27f);
    float3 base=mix(float3(.019f,.053f,.049f),float3(.094f,.171f,.15f),albedo);
    base=mix(base,float3(.55f,.72f,.68f),white);
    float3 c=base*(mix(float3(.18f,.185f,.16f),float3(.63f,.75f,.765f),daylightFactor)*s[6].xyz
                 +s[4].w*s[5].xyz*nl*direct/pi);
    float3 image=sky(s,r);
    if(s[9].x>0.f){
        float3 rr=mix(-v,mirror(r),.27f);
        float4 projected=projectEye(s,rr);
        float2 uv=projected.xy/float2(projected.w*2,-projected.w*2)+.5f;
        float2 u=abs(uv-.5f);
        float4 content=float4(reflection.sample(imageSampler,uv,level(5.48f+.9f*nv)));
        float visible=1.f-smoothstep(.468f,.5f,max(u.x,u.y));
        image=image*(1.f-visible*content.a)+visible*content.xyz;
    }
    float fres=.023f+.61f*pow5(1-nv);
    c=mix(c,image,fres*(1-.68f*white));
    float spec=min(12.f,.00072f/sq(max(.00025f,1.00112f-dot(r,s[4].xyz))));
    c+=s[5].xyz*spec*direct*(.38f+.12f*white);
    return c;
}
fragment Paint clay(Hit h [[stage_in]],device const Pigment *pig [[buffer(3)]],Scene s [[buffer(4)]],
             depth2d<float> wide [[texture(0)]],depth2d<float> close [[texture(1)]],
             texture2d<half> reflection [[texture(2)]],Dome dome [[texture(3)]]){
    Pigment m=pig[h.tag&32767u];
    float3 ray=s[0].xyz-h.world;
    float3 view=unit(ray);
    float3 n=surfNormal(h,view);
    float3 c=m.relief.z>0.f ? river(s,h,view,n,wide,close,dome,reflection)
                      : light(s,h,m,view,n,wide,close,dome);
    Paint r;
    r.rgb=half4(half3(c),1);
    r.frame=half4(half3(dot(n,s[1].xyz),-dot(n,s[2].xyz),dot(n,s[3].xyz)),half(m.relief.z));
    return r;
}

inline float3 direction(float2 xy,Scene s){
    return unit(s[3].xyz+s[1].xyz*xy.x-s[2].xyz*xy.y);
}
kernel void finishLight(texture2d<half,access::read> rgb [[texture(0)]],
                  texture2d<half,access::read> normal [[texture(1)]],
                  depth2d<float,access::read> z [[texture(2)]],
                  texture2d<half,access::write> film [[texture(3)]],
                  Scene s [[buffer(4)]],uint2 pos [[thread_position_in_grid]]){
    float2 dims=s[8].xy*s[8].z;
    float pix=2.f/(dims.x*s[1].w);
    float2 xy=(float2(pos)+.5f-dims*.5f)*pix;
    float raw=z.read(pos);
    float d=min(600.f,s[0].w/max(1.e-7f,1.f-raw));
    float coc=min(s[9].w,s[6].w*abs(1.f/d-1.f/s[3].w));
    if(raw>=1.f){
        float3 bg=sky(s,direction(xy,s));
        film.write(half4(half3(bg),half(coc)),pos);
        return;
    }
    float4 nd=float4(normal.read(pos));
    float3 n=nd.xyz;
    float dx=d*pix;
    float maxr=clamp(.042f+.059f*d,.098f,.96f);
    float radius=min(.098f*dims.x,maxr/dx);
    float sum=0.f,weight=0.f;
    float2 v=axis(float2(pos)+15.254f*s[12].x);
    for(int j=0;j<36;j++){
        float frac=(j+.5f)/36.f;
        float2 off=round(v*(2.1f+(radius-1.5f)*frac*frac));
        v=spiral(v);
        float2 pt=clamp(float2(pos)+off,0.f,dims-1.f);
        float depth=s[0].w/max(1.e-7f,1.f-z.read(uint2(pt)));
        float dz=depth-d;
        float3 diff=float3(xy*dz+off*(depth*pix),dz);
        float dist=length(diff);
        float occ=saturate((dot(n,diff)-.22f*dx)/max(dist,.00001f)-.058f);
        float influence=(1.f-smoothstep(maxr*.41f,maxr,dist));
        sum+=occ*influence;
        weight+=1;
    }
    float ao=clamp(sum*2.02f/max(weight,1.f),0.f,.92f)*s[9].z;
    float3 c=float3(rgb.read(pos).xyz);
    float strength=1.f-smoothstep(.06f,.56f,dot(c,float3(.25f,.63f,.12f)))*.48f;
    c*=1.f-strength*ao*float3(.93f,1.f,1.045f);
    c=humid(s,c,d*sqrt(1.f+dot(xy,xy)));
    film.write(half4(half3(c),half(coc)),pos);
}

// Gather neighbours of a finite circular pupil. The radius is stored at each
// visible surface, so that foreground colours cannot bleed into a focused plane.
kernel void expose(texture2d<half> film [[texture(0)]],Scene s [[buffer(4)]],
                   device float4 *out [[buffer(5)]],uint2 p [[thread_position_in_grid]]) {
    int scale=int(s[8].z);
    float2 dims=s[8].xy;
    float2 pos=float2(p)+.5f;
    float2 inv=1.f/dims;
    float4 center=0;
    for(int i=0;i<scale;i++) for(int j=0;j<scale;j++)
        center+=float4(film.read(p*scale+uint2(i,j)));
    center/=float(scale*scale);
    float3 c=center.xyz;
    if(center.w>.29f){
        float2 v=axis(pos-1.501f*s[12].x);
        float wt=1.f;
        float3 total=c;
        int taps=int(clamp(12.f+center.w*7.8f,16.f,92.f));
        for(int k=0;k<taps;k++){
            float dist=center.w*sqrt((k+.35f)/float(taps));
            float4 t=float4(film.sample(imageSampler,(pos+v*dist)*inv,level(0.f)));
            float w=smoothstep(dist-.75f,dist+.55f,t.w);
            total+=t.xyz*w; wt+=w;
            v=spiral(v);
        }
        c=mix(c,total/wt,smoothstep(.29f,.94f,center.w));
    }
    float2 r=(pos*inv-.5f)*float2(1.66f,1.f);
    c*=s[5].w*max(.55f,1.f-s[10].y*sq(dot(r,r)));
    // Convert Metal top-down texels to Blender's linear RGBA order.
    uint index=uint(dims.x)*(uint(dims.y)-1-p.y)+p.x;
    float4 value=float4(clamp(c,0.f,35.f),1.f)*s[12].z;
    if(s[12].x==0.f)out[index]=value;
    else out[index]+=value;
}
