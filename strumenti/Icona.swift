import Foundation
import CoreGraphics
import ImageIO

func render(_ size:Int, mac:Bool, file:String) {
    let rgb=CGColorSpace(name:CGColorSpace.sRGB)!
    let alpha:CGImageAlphaInfo = mac ? .premultipliedLast : .noneSkipLast
    let ctx=CGContext(data:nil,width:size,height:size,bitsPerComponent:8,bytesPerRow:0,space:rgb,bitmapInfo:alpha.rawValue)!
    func color(_ v:Int)->CGColor { CGColor(red:CGFloat(v>>16)/255,green:CGFloat((v>>8)&255)/255,blue:CGFloat(v&255)/255,alpha:1) }
    ctx.scaleBy(x:CGFloat(size)/1024,y:CGFloat(size)/1024)
    if mac {
        ctx.translateBy(x:86,y:86)
        ctx.scaleBy(x:0.832,y:0.832)
        ctx.addPath(CGPath(roundedRect:.init(x:0,y:0,width:1024,height:1024),cornerWidth:218,cornerHeight:218,transform:nil))
        ctx.clip()
    }
    let bg=CGGradient(colorsSpace:rgb,colors:[color(0x23594B),color(0x0B2E2B)] as CFArray,locations:[0,1])!
    ctx.drawLinearGradient(bg,start:.init(x:0,y:1024),end:.init(x:930,y:0),options:[.drawsAfterEndLocation,.drawsBeforeStartLocation])
    for side in [0,1] {
        ctx.saveGState()
        if side==1 {ctx.translateBy(x:1024,y:0);ctx.scaleBy(x:-1,y:1)}
        ctx.setLineWidth(20);ctx.setLineCap(.round);ctx.setStrokeColor(color(0xE2B472))
        ctx.move(to:.init(x:153,y:666));ctx.addLine(to:.init(x:153,y:279))
        ctx.addQuadCurve(to:.init(x:495,y:206),control:.init(x:357,y:285));ctx.strokePath()
        ctx.setFillColor(color(0xFFF4D9))
        ctx.move(to:.init(x:202,y:755))
        ctx.addQuadCurve(to:.init(x:496,y:673),control:.init(x:361,y:769))
        ctx.addLine(to:.init(x:496,y:271))
        ctx.addQuadCurve(to:.init(x:202,y:334),control:.init(x:365,y:350))
        ctx.closePath();ctx.fillPath()
        ctx.restoreGState()
    }
    ctx.setFillColor(color(0x164637))
    ctx.move(to:.init(x:277,y:623))
    for (x,y) in [(388,601),(388,583),(362,584),(362,444),(414,433),(429,473),(442,470),(439,405),(277,435),(277,452),(304,451),(304,600),(277,605)] {
        ctx.addLine(to:.init(x:x,y:y))
    }
    ctx.closePath();ctx.fillPath()
    ctx.setFillColor(color(0xBB5537))
    ctx.move(to:.init(x:644,y:738));ctx.addLine(to:.init(x:724,y:754));ctx.addLine(to:.init(x:724,y:462));ctx.addLine(to:.init(x:684,y:496));ctx.addLine(to:.init(x:644,y:446));ctx.closePath();ctx.fillPath()
    let destination=CGImageDestinationCreateWithURL(URL(fileURLWithPath:file) as CFURL,"public.png" as CFString,1,nil)!
    CGImageDestinationAddImage(destination,ctx.makeImage()!,nil)
    precondition(CGImageDestinationFinalize(destination))
}
render(1024, mac:false,file:"App/Assets.xcassets/AppIcon.appiconset/Lessico.png")

func chunk(_ code: String, _ data: Data) -> Data {
    var length = UInt32(data.count + 8).bigEndian
    return Data(code.utf8) + withUnsafeBytes(of: &length) { Data($0) } + data
}
let temp = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString + ".png")
defer { try? FileManager.default.removeItem(at:temp) }
var icons=Data()
for (code,n) in [("icp4",16),("icp5",32),("ic11",32),("ic12",64),("ic07",128),("ic08",256),("ic13",256),("ic09",512),("ic14",512),("ic10",1024)] {
    render(n,mac:true,file:temp.path)
    icons += chunk(code,try Data(contentsOf:temp))
}
try chunk("icns",icons).write(to:URL(fileURLWithPath:"App/Lessico.icns"))
