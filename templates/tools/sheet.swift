import Foundation
import AppKit

// sheet <framesDir> <outDir> <total> <step> <cols> <rows> <cellW>
let a = CommandLine.arguments
let dir = a[1], out = a[2]
let total = Int(a[3])!, step = Int(a[4])!, cols = Int(a[5])!, rows = Int(a[6])!, cw = Int(a[7])!
let ch = cw * 16 / 9
let per = cols * rows
let picks = Array(stride(from: 0, to: total, by: step))
var sheet = 0, i = 0
let font = NSFont.monospacedDigitSystemFont(ofSize: 15, weight: .bold)
while i < picks.count {
    autoreleasepool {
        let chunk = Array(picks[i..<min(i + per, picks.count)])
        let usedRows = (chunk.count + cols - 1) / cols
        let W = cols * (cw + 2), H = usedRows * (ch + 2)
        let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8,
            samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
        NSColor.magenta.setFill()
        NSRect(x: 0, y: 0, width: W, height: H).fill()
        for (k, f) in chunk.enumerated() {
            let x = (k % cols) * (cw + 2), y = H - ((k / cols) + 1) * (ch + 2)
            let r = NSRect(x: x, y: y, width: cw, height: ch)
            if let img = NSImage(contentsOfFile: String(format: "%@/f%04d.jpg", dir, f)) { img.draw(in: r) }
            let s = "\(f)" as NSString
            let attrs: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: NSColor.yellow]
            let sz = s.size(withAttributes: attrs)
            NSColor.black.setFill()
            NSRect(x: CGFloat(x), y: CGFloat(y + ch) - sz.height, width: sz.width + 6, height: sz.height).fill()
            s.draw(at: NSPoint(x: CGFloat(x + 3), y: CGFloat(y + ch) - sz.height), withAttributes: attrs)
        }
        NSGraphicsContext.restoreGraphicsState()
        let data = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.85])!
        try! data.write(to: URL(fileURLWithPath: String(format: "%@/s%02d.jpg", out, sheet)))
    }
    sheet += 1; i += per
}
print("\(sheet) sheets, \(cols * (cw + 2))x\(rows * (ch + 2))")
