// Offscreen renderer for the baked puppet sets. The bridge has over six million
// triangles. Keep their topology in unified memory between shutter instants.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <stdio.h>
#include <array>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;
using Tex = id<MTLTexture>;
using Buf = id<MTLBuffer>;
using Pipeline = id<MTLRenderPipelineState>;
using Compute = id<MTLComputePipelineState>;
using Command = id<MTLCommandBuffer>;

static string error;
static void check(bool ok, NSError *e, const char *what) {
    if(!ok) throw runtime_error(string(what) + " " + (e ? e.localizedDescription.UTF8String : ""));
}
struct Frame {
    id<MTLDevice> gpu;
    id<MTLLibrary> lib;
    id<MTLCommandQueue> queue;
    id<MTLDepthStencilState> depth;
    array<Buf, 6> buf;
    Pipeline shadow, mirror, main;
    Compute ambient, resolve;
    Tex sun, close, reflection, reflectionDepth, surface, normal, z, film;
    vector<Tex> hemi;
    int w, h, ss, faces, solid;

    Tex texture(int width,int height,MTLPixelFormat format,MTLTextureUsage usage,bool mip=false) {
        MTLTextureDescriptor *t = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format
                                    width:width height:height mipmapped:mip];
        t.storageMode = MTLStorageModePrivate;
        t.usage = usage;
        Tex r = [gpu newTextureWithDescriptor:t];
        check(r,nil,"texture allocation failed");
        return r;
    }
    Tex dtex(int width,int height){
        return texture(width,height,MTLPixelFormatDepth32Float,MTLTextureUsageRenderTarget | MTLTextureUsageShaderRead);
    }
    id<MTLFunction> shader(NSString *s){
        auto f = [lib newFunctionWithName:s]; check(f,nil,s.UTF8String); return f;
    }
    Pipeline pipeline(NSString *vs,NSString *ps,bool normals=false){
        MTLRenderPipelineDescriptor *d = [[MTLRenderPipelineDescriptor alloc] init];
        d.vertexFunction = shader(vs);
        d.depthAttachmentPixelFormat = MTLPixelFormatDepth32Float;
        if(ps){
            d.fragmentFunction = shader(ps);
            d.colorAttachments[0].pixelFormat = MTLPixelFormatRGBA16Float;
            if(normals)d.colorAttachments[1].pixelFormat = MTLPixelFormatRGBA16Float;
        }
        NSError *e = nil;
        auto p = [gpu newRenderPipelineStateWithDescriptor:d error:&e];
        check(p,e,"render pipeline"); return p;
    }
    Compute kernel(NSString *name){
        NSError *e = nil;
        auto p=[gpu newComputePipelineStateWithFunction:shader(name) error:&e];
        check(p,e,"compute pipeline");return p;
    }
    void init(const char *source,int width,int height,int scale,int key,int local,int diffuse,int samples) {
        w = width; h = height; ss = scale;
        gpu = MTLCreateSystemDefaultDevice(); check(gpu,nil,"Metal");
        queue = [gpu newCommandQueue];
        NSError *e=nil;
        MTLCompileOptions *opt = [[MTLCompileOptions alloc] init];
        opt.languageVersion=MTLLanguageVersion3_1;
        lib = [gpu newLibraryWithSource:[NSString stringWithUTF8String:source] options:opt error:&e];
        check(lib,e,"compile shader");
        if(e)fprintf(stderr,"%s\n",e.localizedDescription.UTF8String);
        MTLDepthStencilDescriptor *d = [[MTLDepthStencilDescriptor alloc] init];
        d.depthCompareFunction=MTLCompareFunctionLess;
        d.depthWriteEnabled=YES;
        depth=[gpu newDepthStencilStateWithDescriptor:d];
        shadow = pipeline(@"fromSun",nil);
        main = pipeline(@"fromEye",@"clay",true);
        mirror = pipeline(@"fromEye",@"glint");
        ambient = kernel(@"finishLight");
        resolve = kernel(@"expose");
        sun=dtex(key,key);close=dtex(local,local);
        for(int i=0;i<samples;i++)hemi.push_back(dtex(diffuse,diffuse));
        int rw = min(width,2560), rh = rw/2;
        auto target = MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
        reflection=texture(rw,rh,MTLPixelFormatRGBA16Float,target,true);
        reflectionDepth=dtex(rw,rh);
        surface=texture(ss*w,ss*h,MTLPixelFormatRGBA16Float,target);
        normal=texture(ss*w,ss*h,MTLPixelFormatRGBA16Float,target);
        z=dtex(ss*w,ss*h);
        film=texture(ss*w,ss*h,MTLPixelFormatRGBA16Float,MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite);
        alloc(4,1024);
        alloc(5,size_t(w)*h*16);
        fprintf(stderr,"Renderer: %s, %dx%d x%d\n",gpu.name.UTF8String,w,h,ss);
    }
    void *alloc(int i, size_t n){
        if(i<0 || i>=6 || n<1)throw runtime_error("bad buffer size");
        buf[i]=[gpu newBufferWithLength:n options:MTLResourceStorageModeShared];
        check(buf[i],nil,"buffer allocation failed");return buf[i].contents;
    }

    void draw(Command cmd,int pass,Tex depthtex,Tex out=nil,Tex g=nil) {
        MTLRenderPassDescriptor *rp=[MTLRenderPassDescriptor renderPassDescriptor];
        rp.depthAttachment.texture=depthtex;
        rp.depthAttachment.loadAction=MTLLoadActionClear;
        rp.depthAttachment.clearDepth=1;
        rp.depthAttachment.storeAction=MTLStoreActionStore;
        for(int channel=0;channel<(g ? 2 : out ? 1 : 0);channel++){
            auto a=rp.colorAttachments[channel];
            a.texture=channel==0 ? out : g;
            a.loadAction=MTLLoadActionClear;
            a.clearColor=MTLClearColorMake(0,0,0,0);
            a.storeAction=MTLStoreActionStore;
        }
        auto enc=[cmd renderCommandEncoderWithDescriptor:rp];
        [enc setRenderPipelineState:pass>=0 ? shadow : (pass==-2 ? mirror : main)];
        [enc setDepthStencilState:depth];
        [enc setCullMode:MTLCullModeNone];
        for(int i=0;i<3;i++) [enc setVertexBuffer:buf[i] offset:0 atIndex:i];
        [enc setVertexBuffer:buf[4] offset:0 atIndex:4];
        [enc setVertexBytes:&pass length:sizeof(int) atIndex:5];
        if(pass<0){
            [enc setFragmentBuffer:buf[3] offset:0 atIndex:3];
            [enc setFragmentBuffer:buf[4] offset:0 atIndex:4];
            [enc setFragmentTexture:sun atIndex:0];
            [enc setFragmentTexture:close atIndex:1];
            if(pass==-1) [enc setFragmentTexture:reflection atIndex:2];
            // Keep unused shader argument slots valid in low quality proofs.
            for(int i=0;i<6;i++)
                [enc setFragmentTexture:i<int(hemi.size()) ? hemi[i] : sun atIndex:3+i];
        }
        int count=pass==-1 ? faces : solid;
        if(count) [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:count*3];
        [enc endEncoding];
    }
    void evaluate(Command cmd,Compute p,int width,int height,vector<Tex> textures){
        auto enc=[cmd computeCommandEncoder];
        [enc setComputePipelineState:p];
        [enc setBuffer:buf[4] offset:0 atIndex:4];
        [enc setBuffer:buf[5] offset:0 atIndex:5];
        for(int i=0;i<(int)textures.size();i++)[enc setTexture:textures[i] atIndex:i];
        [enc dispatchThreads:MTLSizeMake(width,height,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];
        [enc endEncoding];
    }
    void paint(int body,int all,int useMirror) {
        solid=body; faces=all;
        if(faces<solid || solid<0 || size_t(faces)*16>buf[1].length)throw runtime_error("bad topology");
        Command cmd=[queue commandBuffer];
        draw(cmd,0,sun);
        draw(cmd,1,close);
        for(int i=0;i<(int)hemi.size();i++)draw(cmd,i+2,hemi[i]);
        if(useMirror && solid<faces){
            draw(cmd,-2,reflectionDepth,reflection);
            auto enc=[cmd blitCommandEncoder];
            [enc generateMipmapsForTexture:reflection]; [enc endEncoding];
        }
        draw(cmd,-1,z,surface,normal);
        evaluate(cmd,ambient,w*ss,h*ss,{surface,normal,z,film});
        evaluate(cmd,resolve,w,h,{film});
        [cmd commit]; [cmd waitUntilCompleted];
        check(cmd.status==MTLCommandBufferStatusCompleted,cmd.error,"frame render");
    }
};

extern "C" const char *lastIssue(){return error.c_str();}
extern "C" Frame *openStage(const char *source,int w,int h,int ss,int key,int local,int diffuse,int samples) {
    @autoreleasepool {
        Frame *f=new Frame{};
        try {f->init(source,w,h,ss,key,local,diffuse,samples);return f;}
        catch(exception &e){error=e.what();delete f;return nullptr;}
    }
}
extern "C" void *storage(Frame *f,int i,size_t size){
    @autoreleasepool {
        try{return (size==0) ? f->buf.at(i).contents : f->alloc(i,size);}
        catch(exception &e){error=e.what();return nullptr;}
    }
}
extern "C" int instant(Frame *f,int body,int all,int reflection){
    @autoreleasepool {
        try{f->paint(body,all,reflection);return 1;}
        catch(exception &e){error=e.what();return 0;}
    }
}
extern "C" void closeStage(Frame *f){@autoreleasepool {delete f;}}
