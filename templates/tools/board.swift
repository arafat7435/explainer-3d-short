import Foundation
import AppKit
// board <out> <cols> <cellW> <files...>
let a = CommandLine.arguments
let out = a[1], cols = Int(a[2])!, cw = Int(a[3])!, files = Array(a[4...])
let ch = cw * 16 / 9, rows = (files.count + cols - 1) / cols
let W = cols * (cw + 4), H = rows * (ch + 4)
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
NSGraphicsContext.current!.imageInterpolation = .high
NSColor.magenta.setFill(); NSRect(x: 0, y: 0, width: W, height: H).fill()
for (k, f) in files.enumerated() {
    let x = (k % cols) * (cw + 4), y = H - ((k / cols) + 1) * (ch + 4)
    NSImage(contentsOfFile: f)?.draw(in: NSRect(x: x, y: y, width: cw, height: ch))
    let s = (f as NSString).lastPathComponent.replacingOccurrences(of: ".jpg", with: "") as NSString
    let at: [NSAttributedString.Key: Any] = [.font: NSFont.boldSystemFont(ofSize: 17), .foregroundColor: NSColor.yellow, .backgroundColor: NSColor.black]
    s.draw(at: NSPoint(x: x + 4, y: y + ch - 24), withAttributes: at)
}
NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .jpeg, properties: [.compressionFactor: 0.9])!.write(to: URL(fileURLWithPath: out))
