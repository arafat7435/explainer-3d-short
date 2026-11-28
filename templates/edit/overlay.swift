// Renders the caption/readout overlay as transparent 1080x1920 PNG frames.
// usage: overlay <overlay.json> <outDir>
import AppKit
import Foundation

struct Cap: Decodable { let text: String; let start: Int; let end: Int }
struct Ro: Decodable { let f: Int; let text: String; let fade: Double; let arrow: Bool }
struct Sp: Decodable { let f: Int; let amt: Double }
struct Spec: Decodable { let captions: [Cap]; let readouts: [Ro]; let speed: [Sp]; let end: Int }

let a = CommandLine.arguments
let spec = try! JSONDecoder().decode(Spec.self, from: Data(contentsOf: URL(fileURLWithPath: a[1])))
let out = a[2]
try? FileManager.default.createDirectory(atPath: out, withIntermediateDirectories: true)
let W = 1080, H = 1920
let capFont = NSFont(name: "Verdana-Bold", size: 66)!
let roFont = NSFont(name: "Verdana-Bold", size: 112)!

func draw(_ text: String, font: NSFont, centerY: CGFloat, alpha: CGFloat, stroke: CGFloat) {
    let shadow = NSShadow()
    shadow.shadowColor = NSColor(white: 0, alpha: 0.55 * alpha)
    shadow.shadowBlurRadius = 10
    shadow.shadowOffset = NSSize(width: 0, height: -3)
    let para = NSMutableParagraphStyle(); para.alignment = .center
    let base: [NSAttributedString.Key: Any] = [.font: font, .paragraphStyle: para]
    var outline = base
    outline[.strokeColor] = NSColor(white: 0.05, alpha: 0.9 * alpha)
    outline[.strokeWidth] = stroke
    outline[.foregroundColor] = NSColor(white: 0.05, alpha: 0.9 * alpha)
    outline[.shadow] = shadow
    var fill = base
    fill[.foregroundColor] = NSColor(white: 1, alpha: alpha)
    let s = text as NSString
    let size = s.size(withAttributes: base)
    let rect = NSRect(x: 40, y: CGFloat(H) - centerY - size.height / 2, width: CGFloat(W - 80), height: size.height + 4)
    s.draw(in: rect, withAttributes: outline)
    s.draw(in: rect, withAttributes: fill)
}

func arrow(centerY: CGFloat, alpha: CGFloat) {
    let y = CGFloat(H) - centerY
    let p = NSBezierPath()
    p.move(to: NSPoint(x: 540, y: y - 70)); p.line(to: NSPoint(x: 540, y: y - 150))
    p.move(to: NSPoint(x: 510, y: y - 120)); p.line(to: NSPoint(x: 540, y: y - 152)); p.line(to: NSPoint(x: 570, y: y - 120))
    p.lineCapStyle = .round; p.lineJoinStyle = .round
    NSColor(white: 0.05, alpha: 0.85 * alpha).setStroke(); p.lineWidth = 16; p.stroke()
    NSColor(white: 1, alpha: alpha).setStroke(); p.lineWidth = 9; p.stroke()
}

func speedLines(_ amt: CGFloat, seed: Int) {
    var g = SystemRandomNumberGenerator()
    _ = g
    var x = UInt64(seed &* 2654435761 &+ 12345)
    func rnd() -> CGFloat { x = x &* 6364136223846793005 &+ 1442695040888963407; return CGFloat((x >> 33) % 100000) / 100000 }
    let cx = CGFloat(W) / 2, cy = CGFloat(H) / 2
    for _ in 0..<26 {
        let ang = rnd() * 2 * .pi
        let r0 = 560 + rnd() * 380
        let len = (120 + rnd() * 260) * amt
        let p = NSBezierPath()
        p.move(to: NSPoint(x: cx + cos(ang) * r0, y: cy + sin(ang) * r0 * 1.7))
        p.line(to: NSPoint(x: cx + cos(ang) * (r0 + len), y: cy + sin(ang) * (r0 + len) * 1.7))
        p.lineWidth = 2 + rnd() * 3
        p.lineCapStyle = .round
        NSColor(white: 1, alpha: 0.55 * amt * (0.4 + 0.6 * rnd())).setStroke()
        p.stroke()
    }
}

var sp: [Int: Double] = [:]
for e in spec.speed { sp[e.f] = e.amt }
var ro: [Int: Ro] = [:]
for r in spec.readouts { ro[r.f] = r }
for f in 0..<spec.end {
    autoreleasepool {
        let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8, samplesPerPixel: 4,
                                   hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
        NSColor.clear.setFill(); NSRect(x: 0, y: 0, width: W, height: H).fill()
        if let s = sp[f], s > 0.01 { speedLines(CGFloat(s), seed: f) }
        if let c = spec.captions.first(where: { f >= $0.start && f <= $0.end }) {
            draw(c.text, font: capFont, centerY: 1500, alpha: 1, stroke: 9)
        }
        if let r = ro[f], r.fade > 0 {
            let al = CGFloat(min(1, max(0, r.fade)))
            draw(r.text, font: roFont, centerY: 380, alpha: al, stroke: 10)
            if r.arrow { arrow(centerY: 380, alpha: al) }
        }
        NSGraphicsContext.restoreGraphicsState()
        try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: String(format: "%@/%04d.png", out, f)))
    }
}
print("overlay frames:", spec.end)
