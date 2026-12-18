// Title and subtitle plates for the edit. Core Text shapes Chinese and
// Roman type into a transparent bitmap at the native resolution of the cut.
#import <Foundation/Foundation.h>
#import <CoreGraphics/CoreGraphics.h>
#import <CoreText/CoreText.h>
#import <ImageIO/ImageIO.h>

static CGColorRef pigment(NSString* hex) {
    if (!hex) hex=@"ffffff";
    unsigned int c=0;
    [[NSScanner scannerWithString:hex] scanHexInt:&c];
    if (hex.length==6) c=(c<<8)+255;
    return CGColorCreateGenericRGB((c>>24)/255., ((c>>16)&255)/255., ((c>>8)&255)/255., (c&255)/255.);
}

static void render(NSDictionary *doc, NSURL *output) {
    size_t w=[doc[@"width"] integerValue],h=[doc[@"height"] integerValue];
    CGColorSpaceRef srgb=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    CGContextRef c=CGBitmapContextCreate(NULL,w,h,8,w*4,srgb,
                        kCGImageAlphaPremultipliedLast|kCGBitmapByteOrder32Big);
    CGColorSpaceRelease(srgb);
    if (!c) abort();
    CGContextSetAllowsFontSmoothing(c, false);
    CGContextSetShouldSmoothFonts(c, false);
    CGContextSetShouldAntialias(c,true);
    CGContextSetTextMatrix(c,CGAffineTransformIdentity);
    CGContextSetAllowsFontSubpixelPositioning(c,true);
    CGContextSetShouldSubpixelPositionFonts(c,true);
    CGFontRef chinese=NULL;
    if (doc[@"font"]){
        CGDataProviderRef data=CGDataProviderCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:doc[@"font"]]);
        chinese=CGFontCreateWithDataProvider(data);
        CGDataProviderRelease(data);
        if (!chinese) abort();
    }
    for (NSDictionary* row in doc[@"layers"]) @autoreleasepool {
        CGContextSaveGState(c);
        CGColorRef color=pigment(row[@"color"]);
        CGContextSetFillColorWithColor(c,color);
        if (row[@"shadow"]) {
            NSArray *s=row[@"shadow"];
            CGColorRef sc=pigment(s[3]);
            CGContextSetShadowWithColor(c, CGSizeMake([s[0] doubleValue],-[s[1] doubleValue]), [s[2] doubleValue],sc);
            CGColorRelease(sc);
        }
        if (row[@"rect"]) {
            NSArray *r=row[@"rect"];
            CGFloat x=[r[0] doubleValue], y=[r[1] doubleValue], a=[r[2] doubleValue],b=[r[3] doubleValue];
            CGRect rect=CGRectMake(x,h-y-b,a,b);
            CGFloat radius=[row[@"radius"] doubleValue];
            CGPathRef path=CGPathCreateWithRoundedRect(rect,radius,radius,NULL);
            CGContextAddPath(c,path);
            CGContextFillPath(c);
            CGPathRelease(path);
        } else {
            NSString *face=row[@"face"];
            CGFloat sz=[row[@"size"] doubleValue];
            CTFontRef font=chinese&&!face?CTFontCreateWithGraphicsFont(chinese,sz,NULL,NULL):
                           CTFontCreateWithName((__bridge CFStringRef)(face?:@"PingFangSC-Medium"),sz,NULL);
            NSMutableDictionary *attrs=[@{(__bridge id)kCTFontAttributeName:(__bridge id)font,
                            (__bridge id)kCTForegroundColorAttributeName:(__bridge id)color,
                            (__bridge id)kCTKernAttributeName:row[@"tracking"]?:@0} mutableCopy];
            if (row[@"language"]) attrs[(__bridge id)kCTLanguageAttributeName]=row[@"language"];
            CGColorRef sc=NULL;
            if (row[@"outline"]){
                sc=pigment(row[@"outline"]);
                attrs[(__bridge id)kCTStrokeColorAttributeName]=(__bridge id)sc;
                attrs[(__bridge id)kCTStrokeWidthAttributeName]=row[@"stroke"]?:@(-1.55);
            }
            NSAttributedString* title=[[NSAttributedString alloc] initWithString:row[@"text"] attributes:attrs];
            CTLineRef line=CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)title);
            double width=CTLineGetTypographicBounds(line,NULL,NULL,NULL);
            CGFloat x=[row[@"x"] doubleValue], y=h-[row[@"y"] doubleValue];
            if (row[@"maxWidth"] && width>[row[@"maxWidth"] doubleValue]+1) {
                fprintf(stderr,"Warning: %.1f pt text exceeds width limit: %s\n",width,[row[@"text"] UTF8String]);
            }
            NSString *anchor=row[@"anchor"]?:@"middle";
            if ([anchor isEqual:@"middle"])x-=width*.5;
            if ([anchor isEqual:@"end"])x-=width;
            CGContextSetTextPosition(c,x,y);
            CTLineDraw(line,c);
            CFRelease(line);
            if(sc)CGColorRelease(sc);
            CFRelease(font);
        }
        CGColorRelease(color);
        CGContextRestoreGState(c);
    }
    if (chinese)CGFontRelease(chinese);
    CGImageRef im=CGBitmapContextCreateImage(c);
    CGImageDestinationRef dst=CGImageDestinationCreateWithURL((__bridge CFURLRef)output,CFSTR("public.png"),1,NULL);
    if(!dst)abort();
    CGImageDestinationAddImage(dst,im,NULL);
    if (!CGImageDestinationFinalize(dst))abort();
    CFRelease(dst);CGImageRelease(im);CGContextRelease(c);
}

int main(int argc, char** argv) {
    @autoreleasepool {
        NSData *input=[[NSFileHandle fileHandleWithStandardInput] readDataToEndOfFile];
        NSArray *jobs=[NSJSONSerialization JSONObjectWithData:input options:0 error:NULL];
        if (![jobs isKindOfClass:NSArray.class])return 2;
        for (NSDictionary *job in jobs) @autoreleasepool {
            render(job,[NSURL fileURLWithPath:job[@"path"]]);
        }
    }
    return 0;
}

