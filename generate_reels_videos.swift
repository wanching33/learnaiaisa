import Foundation
import AVFoundation
import CoreGraphics
import CoreText
import AudioToolbox

// ============================================================================
// Learn AI Asia — Vertical 9:16 (1080x1920) IG Reels & Threads Video Generator
// - Respects IG/Threads Safe Zones (top 220px, bottom 340px, right 120px)
// - Native 1080x1920 H.264 + AAC 44.1kHz Stereo synthesized sound design
//   (subtle mechanical keyclicks during terminal typing + synth whoosh + chime)
//   so Meta IG Reels & Threads API accept 100% of uploads with zero codec errors!
// ============================================================================

let W: Int = 1080
let H: Int = 1920
let FPS: Int32 = 24
let DURATION_SEC: Double = 13.0

func clamp(_ x: Double, _ lo: Double = 0.0, _ hi: Double = 1.0) -> Double {
    return max(lo, min(hi, x))
}

func easeOutCubic(_ t: Double) -> Double {
    let x = clamp(t)
    return 1.0 - pow(1.0 - x, 3.0)
}

func color(_ r: CGFloat, _ g: CGFloat, _ b: CGFloat, _ a: CGFloat = 1.0) -> CGColor {
    return CGColor(colorSpace: CGColorSpaceCreateDeviceRGB(), components: [r/255.0, g/255.0, b/255.0, a])!
}

func hexColor(_ hex: UInt32, alpha: CGFloat = 1.0) -> CGColor {
    let r = CGFloat((hex >> 16) & 0xFF)
    let g = CGFloat((hex >> 8) & 0xFF)
    let b = CGFloat(hex & 0xFF)
    return color(r, g, b, alpha)
}

func makeFont(_ name: String, size: CGFloat) -> CTFont {
    return CTFontCreateWithName(name as CFString, size, nil)
}

let fontHook = makeFont("PingFangTC-Semibold", size: 54)
let fontHookSm = makeFont("PingFangTC-Semibold", size: 42)
let fontH2 = makeFont("PingFangTC-Semibold", size: 34)
let fontH3 = makeFont("PingFangTC-Semibold", size: 28)
let fontBodyBold = makeFont("PingFangTC-Semibold", size: 25)
let fontBody = makeFont("PingFangTC-Medium", size: 23)
let fontSmall = makeFont("PingFangTC-Medium", size: 21)
let fontCode = makeFont("Menlo-Regular", size: 23)
let fontCodeBold = makeFont("Menlo-Bold", size: 23)
let fontCodeSm = makeFont("Menlo-Regular", size: 19)
let fontCodeSmBold = makeFont("Menlo-Bold", size: 19)
let fontStarSm = makeFont("PingFangTC-Semibold", size: 28)
let fontStarLg = makeFont("PingFangTC-Semibold", size: 68)

func fillRoundRect(_ ctx: CGContext, x: CGFloat, y: CGFloat, w: CGFloat, h: CGFloat, r: CGFloat, fill: CGColor, stroke: CGColor? = nil, lineWidth: CGFloat = 2.0) {
    let rect = CGRect(x: x, y: y, width: w, height: h)
    let rr = min(r, min(w, h) / 2.0)
    let path = CGPath(roundedRect: rect, cornerWidth: rr, cornerHeight: rr, transform: nil)
    ctx.saveGState()
    ctx.addPath(path)
    ctx.setFillColor(fill)
    ctx.fillPath()
    if let st = stroke {
        ctx.addPath(path)
        ctx.setStrokeColor(st)
        ctx.setLineWidth(lineWidth)
        ctx.strokePath()
    }
    ctx.restoreGState()
}

func fillGradientRect(_ ctx: CGContext, x: CGFloat, y: CGFloat, w: CGFloat, h: CGFloat, c1: CGColor, c2: CGColor, r: CGFloat = 0) {
    if w <= 0.5 || h <= 0.5 { return }
    ctx.saveGState()
    if r > 0 {
        let rr = min(r, min(w, h) / 2.0)
        let path = CGPath(roundedRect: CGRect(x: x, y: y, width: w, height: h), cornerWidth: rr, cornerHeight: rr, transform: nil)
        ctx.addPath(path)
        ctx.clip()
    } else {
        ctx.clip(to: CGRect(x: x, y: y, width: w, height: h))
    }
    let grad = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: [c1, c2] as CFArray, locations: [0.0, 1.0])!
    ctx.drawLinearGradient(grad, start: CGPoint(x: x, y: y), end: CGPoint(x: x + w, y: y + h), options: [])
    ctx.restoreGState()
}

func drawCircle(_ ctx: CGContext, cx: CGFloat, cy: CGFloat, r: CGFloat, fill: CGColor) {
    if r <= 0.5 { return }
    ctx.saveGState()
    ctx.setFillColor(fill)
    ctx.fillEllipse(in: CGRect(x: cx - r, y: cy - r, width: r * 2, height: r * 2))
    ctx.restoreGState()
}

enum TextAlign { case left, center, right }

func cgText(_ ctx: CGContext, _ text: String, x: CGFloat, y: CGFloat, w: CGFloat = 940, font: CTFont, color: CGColor, align: TextAlign = .left) {
    if text.isEmpty { return }
    let attrs: [CFString: Any] = [
        kCTFontAttributeName: font,
        kCTForegroundColorAttributeName: color
    ]
    let attrStr = CFAttributedStringCreate(nil, text as CFString, attrs as CFDictionary)!
    let line = CTLineCreateWithAttributedString(attrStr)
    var ascent: CGFloat = 0, descent: CGFloat = 0, leading: CGFloat = 0
    let lineW = CGFloat(CTLineGetTypographicBounds(line, &ascent, &descent, &leading))

    var drawX = x
    if align == .center {
        drawX = x + (w - lineW) / 2.0
    } else if align == .right {
        drawX = x + w - lineW
    }
    let baselineTopDown = y + ascent + 2.0
    let baselineBottomUp = CGFloat(H) - baselineTopDown

    ctx.saveGState()
    ctx.translateBy(x: 0, y: CGFloat(H))
    ctx.scaleBy(x: 1.0, y: -1.0)
    ctx.textMatrix = .identity
    ctx.textPosition = CGPoint(x: drawX, y: baselineBottomUp)
    CTLineDraw(line, ctx)
    ctx.restoreGState()
}

func wrapLines(_ text: String, maxUnits: Double, maxLines: Int) -> [String] {
    var lines: [String] = []
    var cur = ""
    var units = 0.0
    for ch in text {
        let u = ch.isASCII ? 0.56 : 1.0
        if units + u > maxUnits && !cur.isEmpty {
            lines.append(cur)
            if lines.count >= maxLines { break }
            cur = String(ch)
            units = u
        } else {
            cur.append(ch)
            units += u
        }
    }
    if !cur.isEmpty && lines.count < maxLines {
        lines.append(cur)
    }
    return lines
}

func measureWidth(_ text: String, font: CTFont) -> CGFloat {
    if text.isEmpty { return 0 }
    let attrs: [CFString: Any] = [kCTFontAttributeName: font]
    let attrStr = CFAttributedStringCreate(nil, text as CFString, attrs as CFDictionary)!
    return CGFloat(CTLineGetTypographicBounds(CTLineCreateWithAttributedString(attrStr), nil, nil, nil))
}

// ============================================================================
// JSON Spec Models (reuses /tmp/demo_specs.json!)
// ============================================================================
struct LineSpec: Codable {
    let prefix: String
    let text: String
    let prefixHex: UInt32
    let textHex: UInt32
}

struct AnyCodable: Codable {
    let strVal: String
    let boolVal: Bool
    init(from decoder: Decoder) throws {
        let c = try decoder.singleValueContainer()
        if let b = try? c.decode(Bool.self) {
            self.boolVal = b; self.strVal = b ? "true" : "false"
        } else if let s = try? c.decode(String.self) {
            self.strVal = s; self.boolVal = false
        } else {
            self.strVal = ""; self.boolVal = false
        }
    }
    func encode(to encoder: Encoder) throws {}
}

struct TableSpec: Codable {
    let header_bad: String
    let header_ok: String
    let window_title: String
    let formula_bad: String
    let formula_ok: String
    let cols: [String]
    let rows: [[AnyCodable]]
    let impact: String
}

struct CardItemSpec: Codable {
    let icon: String
    let role: String
    let accent: UInt32
    let pt1: String
    let pt2: String
    let badge: String
}

struct Cards3Spec: Codable {
    let header_ok: String
    let cards: [CardItemSpec]
    let synth_badge: String
    let synth_meta: String
    let synth_title: String
    let synth_sub: String
    let synth_tip: String
}

struct LessonVideoSpec: Codable {
    let id: Int
    let ai_tool: String
    let tool_name: String
    let accent: UInt32
    let bg1: UInt32
    let skill_title: String
    let file_title: String
    let lines: [LineSpec]
    let mode: String
    let outro_headline: String
    let outro_subline: String
    let table: TableSpec?
    let cards3: Cards3Spec?
}

// ============================================================================
// Vertical 9:16 Safe-Zone Header & Progress Bar
// Safe Zone: y = 210 .. 1580, x = 56 .. 950 (keeps clear of IG Reels right icons & bottom caption!)
// ============================================================================
func drawReelChrome(_ ctx: CGContext, spec: LessonVideoSpec, t: Double, stepBadge: String) {
    // Top Brand Bar (inside Safe Zone y=215)
    fillGradientRect(ctx, x: 64, y: 215, w: 56, h: 56, c1: hexColor(0x7C3AED), c2: hexColor(0x10B981), r: 15)
    cgText(ctx, "✦", x: 64, y: 222, w: 56, font: fontStarSm, color: hexColor(0xFFFFFF), align: .center)
    cgText(ctx, "Learn AI Asia", x: 136, y: 218, w: 300, font: fontH3, color: hexColor(0xFFFFFF))
    cgText(ctx, "learnaiasia.com · 每日 08:00", x: 136, y: 252, w: 360, font: fontSmall, color: hexColor(0x94A3B8))

    // Tool + Step Pill
    fillRoundRect(ctx, x: 580, y: 218, w: 380, h: 52, r: 26, fill: hexColor(spec.accent, alpha: 0.20), stroke: hexColor(spec.accent, alpha: 0.75), lineWidth: 2)
    cgText(ctx, "\(spec.tool_name) · \(stepBadge)", x: 580, y: 230, w: 380, font: fontSmall, color: hexColor(0xFFFFFF), align: .center)

    // Top thin Reel progress indicator
    let prog = clamp(t / DURATION_SEC)
    fillRoundRect(ctx, x: 64, y: 185, w: 896, h: 7, r: 3.5, fill: hexColor(0xFFFFFF, alpha: 0.16))
    fillGradientRect(ctx, x: 64, y: 185, w: 896 * CGFloat(prog), h: 7, c1: hexColor(spec.accent), c2: hexColor(0xFEF08A), r: 3.5)

    // Bottom Safe-Zone Save Nudge (y=1510, safely above IG caption area)
    if t < 11.2 {
        fillRoundRect(ctx, x: 64, y: 1500, w: 880, h: 66, r: 33, fill: hexColor(0x020617, alpha: 0.72), stroke: hexColor(0xFFFFFF, alpha: 0.18), lineWidth: 1.5)
        cgText(ctx, "📌 先按收藏慢慢睇 · 完整 Prompt 在 Bio 連結", x: 64, y: 1518, w: 880, font: fontBody, color: hexColor(0xFEF08A), align: .center)
    }
}

func drawVerticalTerminal(_ ctx: CGContext, spec: LessonVideoSpec, t: Double) {
    fillGradientRect(ctx, x: 0, y: 0, w: CGFloat(W), h: CGFloat(H), c1: hexColor(0x050912), c2: hexColor(0x0F172A))
    drawCircle(ctx, cx: 920, cy: 360, r: 340, fill: hexColor(spec.accent, alpha: 0.14))
    drawCircle(ctx, cx: 140, cy: 1420, r: 300, fill: hexColor(0x6366F1, alpha: 0.12))

    // Subtle tech grid
    ctx.saveGState()
    ctx.setStrokeColor(hexColor(0x334155, alpha: 0.18))
    ctx.setLineWidth(1)
    for gx in stride(from: 0, through: W, by: 72) {
        ctx.move(to: CGPoint(x: gx, y: 0)); ctx.addLine(to: CGPoint(x: gx, y: H))
    }
    for gy in stride(from: 0, through: H, by: 72) {
        ctx.move(to: CGPoint(x: 0, y: gy)); ctx.addLine(to: CGPoint(x: W, y: gy))
    }
    ctx.strokePath()
    ctx.restoreGState()

    drawReelChrome(ctx, spec: spec, t: t, stepBadge: "13秒實戰")

    // Scroll-Stopper Hook Banner (y=305..495)
    fillRoundRect(ctx, x: 64, y: 302, w: 280, h: 46, r: 23, fill: hexColor(0xFEF08A))
    cgText(ctx, "🔥 1 條指令直接搞掂", x: 64, y: 312, w: 280, font: fontSmall, color: hexColor(0x0F172A), align: .center)

    let hookLines = wrapLines(spec.skill_title, maxUnits: 15.0, maxLines: 2)
    var hy: CGFloat = 366
    for ln in hookLines {
        cgText(ctx, ln, x: 64, y: hy, w: 896, font: fontHook, color: hexColor(0xFFFFFF))
        hy += 72
    }

    // Tall Mobile IDE Terminal Window (y=535..1455)
    let tx: CGFloat = 64, ty: CGFloat = 530, tw: CGFloat = 896, th: CGFloat = 925
    fillRoundRect(ctx, x: tx, y: ty, w: tw, h: th, r: 28, fill: hexColor(0x0B1120, alpha: 0.96), stroke: hexColor(spec.accent, alpha: 0.55), lineWidth: 2.5)

    // macOS Titlebar
    fillRoundRect(ctx, x: tx, y: ty, w: tw, h: 58, r: 28, fill: hexColor(0x1E293B))
    ctx.setFillColor(hexColor(0x1E293B))
    ctx.fill(CGRect(x: tx, y: ty + 30, width: tw, height: 28))
    drawCircle(ctx, cx: tx + 34, cy: ty + 29, r: 9, fill: hexColor(0xEF4444))
    drawCircle(ctx, cx: tx + 64, cy: ty + 29, r: 9, fill: hexColor(0xF59E0B))
    drawCircle(ctx, cx: tx + 94, cy: ty + 29, r: 9, fill: hexColor(0x10B981))
    cgText(ctx, spec.file_title, x: tx + 115, y: ty + 16, w: 750, font: fontCodeSm, color: hexColor(0x94A3B8), align: .center)

    // Typing lines vertically wrapped so nothing clips horizontally on 1080px mobile width
    let totalChars = max(1, spec.lines.reduce(0) { $0 + $1.text.count })
    let typingProgress = clamp((t - 0.15) / 3.90)
    var charsBudget = Int(Double(totalChars) * typingProgress)

    var rowY: CGFloat = ty + 86
    var cursorX: CGFloat = tx + 96
    var cursorY: CGFloat = rowY

    for (idx, line) in spec.lines.enumerated() {
        cgText(ctx, String(format: "%02d", idx + 1), x: tx + 18, y: rowY + 3, w: 40, font: fontCodeSm, color: hexColor(0x475569), align: .right)
        if charsBudget <= 0 && idx > 0 {
            rowY += 116
            continue
        }
        let visCount = min(line.text.count, max(0, charsBudget))
        let visText = String(line.text.prefix(visCount))
        charsBudget -= line.text.count

        cgText(ctx, line.prefix, x: tx + 74, y: rowY, w: 160, font: fontCodeBold, color: hexColor(line.prefixHex))
        let wrapped = wrapLines(visText, maxUnits: 19.5, maxLines: 2)
        var wy = rowY + 38
        if wrapped.isEmpty {
            cursorX = tx + 74
            cursorY = wy
        }
        for (wi, wln) in wrapped.enumerated() {
            cgText(ctx, wln, x: tx + 86, y: wy, w: tw - 116, font: fontCode, color: hexColor(line.textHex))
            if wi == wrapped.count - 1 && (visCount < line.text.count || idx == spec.lines.count - 1) {
                cursorX = tx + 86 + measureWidth(wln, font: fontCode) + 6
                cursorY = wy + 2
            }
            wy += 36
        }
        rowY += 118
    }

    if (Int(t * 6.0) % 2 == 0 || typingProgress < 1.0) && t < 4.55 {
        fillRoundRect(ctx, x: min(cursorX, tx + tw - 36), y: cursorY, w: 14, h: 28, r: 3, fill: hexColor(spec.accent))
    }

    // Glowing AI Execution Bar at bottom of terminal (4.0s -> 4.9s)
    if t >= 3.95 {
        let p = easeOutCubic((t - 3.95) / 0.90)
        let barY = ty + th - 92
        fillRoundRect(ctx, x: tx + 28, y: barY, w: tw - 56, h: 64, r: 16, fill: hexColor(0x0F172A), stroke: hexColor(spec.accent, alpha: 0.75), lineWidth: 2)
        fillGradientRect(ctx, x: tx + 30, y: barY + 2, w: (tw - 60) * CGFloat(p), h: 60, c1: hexColor(spec.accent, alpha: 0.4), c2: hexColor(spec.accent, alpha: 0.92), r: 14)
        cgText(ctx, "⚡ AI Executing Prompt... \(Int(p * 100))%", x: tx + 50, y: barY + 18, w: 620, font: fontCodeBold, color: hexColor(0xFFFFFF))
        cgText(ctx, "0.8s", x: tx + tw - 160, y: barY + 18, w: 110, font: fontCodeBold, color: hexColor(0xFEF08A), align: .right)
    }
}

func drawVerticalTableResult(_ ctx: CGContext, spec: LessonVideoSpec, tbl: TableSpec, t: Double, st: Double) {
    fillGradientRect(ctx, x: 0, y: 0, w: CGFloat(W), h: CGFloat(H), c1: hexColor(spec.bg1), c2: hexColor(0x0F172A))
    drawReelChrome(ctx, spec: spec, t: t, stepBadge: "即時成果")

    let fixedPhase = st >= 1.4
    let hLines = wrapLines(fixedPhase ? tbl.header_ok : tbl.header_bad, maxUnits: 17.5, maxLines: 2)
    var hy: CGFloat = 305
    for ln in hLines {
        cgText(ctx, ln, x: 64, y: hy, w: 896, font: fontHookSm, color: fixedPhase ? hexColor(0x6EE7B7) : hexColor(0xFCA5A5))
        hy += 56
    }

    // Mobile-friendly Result Sheet Window
    let ex: CGFloat = 64, ey: CGFloat = 445, ew: CGFloat = 896, eh: CGFloat = 860
    fillRoundRect(ctx, x: ex, y: ey, w: ew, h: eh, r: 24, fill: hexColor(0xFFFFFF), stroke: hexColor(spec.accent, alpha: 0.7), lineWidth: 2.5)

    fillRoundRect(ctx, x: ex, y: ey, w: ew, h: 68, r: 24, fill: hexColor(0x065F46))
    ctx.setFillColor(hexColor(0x065F46))
    ctx.fill(CGRect(x: ex, y: ey + 34, width: ew, height: 34))
    cgText(ctx, tbl.window_title, x: ex + 24, y: ey + 19, w: ew - 48, font: fontBodyBold, color: hexColor(0xFFFFFF))

    // Formula Bar
    fillRoundRect(ctx, x: ex + 20, y: ey + 86, w: ew - 40, h: 76, r: 14, fill: hexColor(0xF1F5F9), stroke: hexColor(fixedPhase ? spec.accent : 0xCBD5E1), lineWidth: 2)
    cgText(ctx, "fx", x: ex + 36, y: ey + 109, w: 40, font: fontCodeBold, color: hexColor(0x047857))
    let fProg = clamp((st - 0.55) / 1.0)
    let fText = st < 0.55 ? tbl.formula_bad : String(tbl.formula_ok.prefix(Int(Double(tbl.formula_ok.count) * fProg)))
    let fLines = wrapLines(fText, maxUnits: 23.0, maxLines: 2)
    var fy = ey + 96
    for ln in fLines {
        cgText(ctx, ln, x: ex + 82, y: fy, w: ew - 115, font: fontCodeSmBold, color: st < 0.55 ? hexColor(0xDC2626) : hexColor(0x0F172A))
        fy += 28
    }

    // 4 Stacked Mobile Row Cards (super legible on phone screens!)
    for (i, r) in tbl.rows.prefix(4).enumerated() {
        if r.count < 8 { continue }
        let ry = ey + 186 + CGFloat(i) * 162
        let isClean = st >= (1.4 + Double(i) * 0.40)
        let isWarn = r[7].boolVal
        let bg = isClean ? (isWarn ? hexColor(0xFFFBEB) : hexColor(0xECFDF5)) : hexColor(0xFEF2F2)
        let border = isClean ? (isWarn ? hexColor(0xF59E0B) : hexColor(0x10B981)) : hexColor(0xFCA5A5)
        fillRoundRect(ctx, x: ex + 20, y: ry, w: ew - 40, h: 144, r: 16, fill: bg, stroke: border, lineWidth: 2)

        cgText(ctx, isClean ? r[3].strVal : r[2].strVal, x: ex + 42, y: ry + 20, w: 500, font: fontH3, color: hexColor(0x0F172A))
        cgText(ctx, "\(isClean ? r[1].strVal : r[0].strVal)  ·  \(r[4].strVal) → \(isClean ? r[5].strVal : "#N/A")", x: ex + 42, y: ry + 78, w: 540, font: fontBody, color: isClean ? hexColor(0x334155) : hexColor(0xDC2626))

        let stBg = isClean ? (isWarn ? hexColor(0xFEF3C7) : hexColor(0xD1FAE5)) : hexColor(0xFEE2E2)
        let stCol = isClean ? (isWarn ? hexColor(0xB45309) : hexColor(0x047857)) : hexColor(0xDC2626)
        fillRoundRect(ctx, x: ex + 566, y: ry + 44, w: 286, h: 56, r: 28, fill: stBg)
        cgText(ctx, isClean ? r[6].strVal : "✕ 報錯待修", x: ex + 566, y: ry + 58, w: 286, font: fontSmall, color: stCol, align: .center)
    }

    // Glowing scan sweep
    if st >= 1.15 && st <= 3.1 {
        let beamP = clamp((st - 1.15) / 1.85)
        let beamY = ey + 180 + CGFloat(beamP) * 650
        fillGradientRect(ctx, x: ex + 20, y: beamY - 8, w: ew - 40, h: 16, c1: hexColor(spec.accent, alpha: 0.0), c2: hexColor(spec.accent, alpha: 0.92), r: 8)
    }

    // Giant Impact Pill (y=1335)
    if st >= 3.1 {
        let bp = easeOutCubic((st - 3.1) / 0.5)
        let by = 1340 + CGFloat(1.0 - bp) * 32
        fillRoundRect(ctx, x: 64, y: by, w: 896, h: 112, r: 28, fill: hexColor(spec.accent))
        let iLines = wrapLines(tbl.impact, maxUnits: 19.0, maxLines: 2)
        var iy = by + (iLines.count == 1 ? 38 : 20)
        for ln in iLines {
            cgText(ctx, ln, x: 84, y: iy, w: 856, font: fontH3, color: hexColor(0x022C22), align: .center)
            iy += 38
        }
    }
}

func drawVerticalCards3Result(_ ctx: CGContext, spec: LessonVideoSpec, c3: Cards3Spec, t: Double, st: Double) {
    fillGradientRect(ctx, x: 0, y: 0, w: CGFloat(W), h: CGFloat(H), c1: hexColor(spec.bg1), c2: hexColor(0x0F172A))
    drawReelChrome(ctx, spec: spec, t: t, stepBadge: "即時成果")

    let hLines = wrapLines(c3.header_ok, maxUnits: 17.5, maxLines: 2)
    var hy: CGFloat = 305
    for ln in hLines {
        cgText(ctx, ln, x: 64, y: hy, w: 896, font: fontHookSm, color: hexColor(0xE2E8F0))
        hy += 56
    }

    // 3 Big Stacked Mobile Cards (y=440..1085)
    let startX: CGFloat = 64, cardW: CGFloat = 896, cardH: CGFloat = 196, gap: CGFloat = 22
    for (i, ag) in c3.cards.prefix(3).enumerated() {
        let appear = easeOutCubic((st - Double(i) * 0.40) / 0.50)
        if appear <= 0.01 { continue }
        let cy = 440 + CGFloat(i) * (cardH + gap) + CGFloat(1.0 - appear) * 36

        fillRoundRect(ctx, x: startX, y: cy, w: cardW, h: cardH, r: 22, fill: hexColor(0x111C33), stroke: hexColor(ag.accent, alpha: 0.78), lineWidth: 2.5)
        fillRoundRect(ctx, x: startX + 20, y: cy + 18, w: 500, h: 48, r: 14, fill: hexColor(ag.accent, alpha: 0.18))
        cgText(ctx, "\(ag.icon) \(ag.role)", x: startX + 34, y: cy + 28, w: 480, font: fontBodyBold, color: hexColor(0xFFFFFF))

        fillRoundRect(ctx, x: startX + 540, y: cy + 20, w: 334, h: 44, r: 22, fill: hexColor(ag.accent, alpha: 0.25))
        cgText(ctx, ag.badge, x: startX + 540, y: cy + 29, w: 334, font: fontSmall, color: hexColor(0xFEF08A), align: .center)

        cgText(ctx, ag.pt1, x: startX + 28, y: cy + 86, w: cardW - 56, font: fontBody, color: hexColor(0xE2E8F0))
        cgText(ctx, ag.pt2, x: startX + 28, y: cy + 132, w: cardW - 56, font: fontBody, color: hexColor(0xCBD5E1))
    }

    // Synthesized Executive Takeaway Box (y=1115..1465)
    if st >= 1.9 {
        let fp = easeOutCubic((st - 1.9) / 0.55)
        let fy = 1112 + CGFloat(1.0 - fp) * 34
        fillGradientRect(ctx, x: 64, y: fy, w: 896, h: 350, c1: hexColor(0x0F294A), c2: hexColor(0x064E3B), r: 26)
        fillRoundRect(ctx, x: 64, y: fy, w: 896, h: 350, r: 26, fill: hexColor(0x000000, alpha: 0.0), stroke: hexColor(spec.accent, alpha: 0.9), lineWidth: 2.5)

        fillRoundRect(ctx, x: 92, y: fy + 24, w: 380, h: 46, r: 23, fill: hexColor(spec.accent))
        cgText(ctx, c3.synth_badge, x: 92, y: fy + 34, w: 380, font: fontSmall, color: hexColor(0x082F49), align: .center)
        cgText(ctx, c3.synth_meta, x: 490, y: fy + 34, w: 440, font: fontSmall, color: hexColor(0x6EE7B7), align: .right)

        let tLines = wrapLines(c3.synth_title, maxUnits: 19.5, maxLines: 2)
        var ty = fy + 92
        for ln in tLines {
            cgText(ctx, ln, x: 92, y: ty, w: 840, font: fontH3, color: hexColor(0xFFFFFF))
            ty += 42
        }

        let sLines = wrapLines(c3.synth_sub, maxUnits: 23.0, maxLines: 2)
        var sy = fy + 188
        for ln in sLines {
            cgText(ctx, ln, x: 92, y: sy, w: 840, font: fontSmall, color: hexColor(0xE2E8F0))
            sy += 34
        }

        fillRoundRect(ctx, x: 92, y: fy + 272, w: 840, h: 56, r: 14, fill: hexColor(0x020617, alpha: 0.58))
        let tipLine = wrapLines(c3.synth_tip, maxUnits: 23.5, maxLines: 1).first ?? c3.synth_tip
        cgText(ctx, tipLine, x: 112, y: fy + 287, w: 800, font: fontSmall, color: hexColor(0xFDE68A))
    }
}

func drawVerticalOutro(_ ctx: CGContext, spec: LessonVideoSpec, localT: Double) {
    let p = easeOutCubic(localT / 0.45)
    fillGradientRect(ctx, x: 0, y: 0, w: CGFloat(W), h: CGFloat(H), c1: hexColor(0x06101F), c2: hexColor(0x0F172A))
    drawCircle(ctx, cx: 540, cy: 860, r: 380 * CGFloat(p), fill: hexColor(spec.accent, alpha: 0.16))

    let lift = CGFloat(1.0 - p) * 36.0
    fillGradientRect(ctx, x: 470, y: 540 + lift, w: 140, h: 140, c1: hexColor(0x7C3AED), c2: hexColor(0x10B981), r: 36)
    cgText(ctx, "✦", x: 470, y: 562 + lift, w: 140, font: fontStarLg, color: hexColor(0xFFFFFF), align: .center)

    let hLines = wrapLines(spec.outro_headline, maxUnits: 13.0, maxLines: 2)
    var hy: CGFloat = 730 + lift
    for ln in hLines {
        cgText(ctx, ln, x: 70, y: hy, w: 940, font: fontHook, color: hexColor(0xFFFFFF), align: .center)
        hy += 76
    }
    cgText(ctx, spec.outro_subline, x: 80, y: hy + 18, w: 920, font: fontH2, color: hexColor(0xA7F3D0), align: .center)

    fillRoundRect(ctx, x: 170, y: hy + 110, w: 740, h: 92, r: 46, fill: hexColor(0xFFFFFF))
    cgText(ctx, "🔗 點擊 Bio 複製完整 Prompt · learnaiasia.com", x: 170, y: hy + 138, w: 740, font: fontBodyBold, color: hexColor(0x0F172A), align: .center)

    cgText(ctx, "💾 收藏＋追蹤 · 每日 08:00 學 1 個職場 AI 神技", x: 80, y: hy + 236, w: 920, font: fontBody, color: hexColor(0xFEF08A), align: .center)
}

func renderVerticalFrame(_ ctx: CGContext, spec: LessonVideoSpec, t: Double) {
    if t < 4.9 {
        drawVerticalTerminal(ctx, spec: spec, t: t)
    } else if t >= 11.2 {
        drawVerticalOutro(ctx, spec: spec, localT: t - 11.2)
    } else if spec.mode == "table", let tbl = spec.table {
        drawVerticalTableResult(ctx, spec: spec, tbl: tbl, t: t, st: t - 4.9)
    } else if let c3 = spec.cards3 {
        drawVerticalCards3Result(ctx, spec: spec, c3: c3, t: t, st: t - 4.9)
    }
}

// ============================================================================
// Synthesized Subtle Sound Design (AAC 44.1kHz Stereo)
// - Crisp subtle mechanical key clicks (0.2s -> 4.0s)
// - Rising soft futuristic synth sweep (4.0s -> 4.9s)
// - Bright gentle major chord chime at result reveal (4.9s & 11.2s)
// ============================================================================
func buildSynthAudioBuffer(durationSec: Double) -> [Int16] {
    let sr = 44100.0
    let totalSamples = Int(durationSec * sr)
    var buf = [Float](repeating: 0.0, count: totalSamples)

    // 1) Mechanical keyboard clicks during terminal typing (0.20s .. 3.95s)
    var kt = 0.22
    var seed: UInt64 = 1234567
    while kt < 3.95 {
        seed = seed &* 6364136223846793005 &+ 1442695040888963407
        let startIdx = Int(kt * sr)
        let clickLen = Int(0.018 * sr)
        let baseFreq = 900.0 + Double(seed % 600)
        for j in 0..<clickLen {
            let idx = startIdx + j
            if idx >= totalSamples { break }
            let tj = Double(j) / sr
            let env = exp(-tj * 280.0)
            let sig = sin(2.0 * Double.pi * baseFreq * tj) * 0.10 * env
            buf[idx] += Float(sig)
        }
        let jitter = 0.065 + Double((seed >> 16) % 55) / 1000.0
        kt += jitter
    }

    // 2) Soft AI Execution whoosh/rise (4.0s .. 4.9s)
    let wStart = Int(4.0 * sr)
    let wLen = Int(0.9 * sr)
    for j in 0..<wLen {
        let idx = wStart + j
        if idx >= totalSamples { break }
        let p = Double(j) / Double(wLen)
        let freq = 220.0 + p * 520.0
        let env = sin(Double.pi * p) * 0.14
        buf[idx] += Float(sin(2.0 * Double.pi * freq * (Double(j) / sr)) * env)
    }

    // 3) Pleasant bright C-major9 chime at reveal (4.9s) and outro (11.2s)
    for chimeTime in [4.92, 11.22] {
        let cStart = Int(chimeTime * sr)
        let cLen = Int(1.2 * sr)
        let freqs = [523.25, 659.25, 783.99, 1046.50]
        for j in 0..<cLen {
            let idx = cStart + j
            if idx >= totalSamples { break }
            let tj = Double(j) / sr
            let env = exp(-tj * 3.2) * min(1.0, tj / 0.015) * 0.075
            var sum = 0.0
            for f in freqs {
                sum += sin(2.0 * Double.pi * f * tj)
            }
            buf[idx] += Float(sum * env)
        }
    }

    // Interleave stereo Int16
    var out = [Int16](repeating: 0, count: totalSamples * 2)
    for i in 0..<totalSamples {
        let clamped = max(-0.95, min(0.95, buf[i]))
        let v = Int16(clamped * 32000.0)
        out[i * 2] = v
        out[i * 2 + 1] = v
    }
    return out
}

func makeAudioSampleBuffer(pcmStereo: [Int16], offsetFrames: Int, frameCount: Int, sampleRate: Int32) -> CMSampleBuffer? {
    var asbd = AudioStreamBasicDescription(
        mSampleRate: Float64(sampleRate),
        mFormatID: kAudioFormatLinearPCM,
        mFormatFlags: kAudioFormatFlagIsSignedInteger | kAudioFormatFlagIsPacked,
        mBytesPerPacket: 4,
        mFramesPerPacket: 1,
        mBytesPerFrame: 4,
        mChannelsPerFrame: 2,
        mBitsPerChannel: 16,
        mReserved: 0
    )
    var formatDesc: CMAudioFormatDescription?
    CMAudioFormatDescriptionCreate(allocator: kCFAllocatorDefault, asbd: &asbd, layoutSize: 0, layout: nil, magicCookieSize: 0, magicCookie: nil, extensions: nil, formatDescriptionOut: &formatDesc)
    guard let fmt = formatDesc else { return nil }

    let byteCount = frameCount * 4
    var blockBuf: CMBlockBuffer?
    CMBlockBufferCreateWithMemoryBlock(allocator: kCFAllocatorDefault, memoryBlock: nil, blockLength: byteCount, blockAllocator: kCFAllocatorDefault, customBlockSource: nil, offsetToData: 0, dataLength: byteCount, flags: 0, blockBufferOut: &blockBuf)
    guard let bb = blockBuf else { return nil }

    pcmStereo.withUnsafeBytes { rawPtr in
        let src = rawPtr.baseAddress!.advanced(by: offsetFrames * 4)
        CMBlockBufferReplaceDataBytes(with: src, blockBuffer: bb, offsetIntoDestination: 0, dataLength: byteCount)
    }

    var timing = CMSampleTimingInfo(
        duration: CMTime(value: 1, timescale: sampleRate),
        presentationTimeStamp: CMTime(value: CMTimeValue(offsetFrames), timescale: sampleRate),
        decodeTimeStamp: .invalid
    )
    var sampleBuf: CMSampleBuffer?
    CMSampleBufferCreate(allocator: kCFAllocatorDefault, dataBuffer: bb, dataReady: true, makeDataReadyCallback: nil, refcon: nil, formatDescription: fmt, sampleCount: frameCount, sampleTimingEntryCount: 1, sampleTimingArray: &timing, sampleSizeEntryCount: 0, sampleSizeArray: nil, sampleBufferOut: &sampleBuf)
    return sampleBuf
}

func writeVerticalReel(outputPath: String, spec: LessonVideoSpec, sharedAudio: [Int16]) throws {
    let url = URL(fileURLWithPath: outputPath)
    if FileManager.default.fileExists(atPath: outputPath) {
        try FileManager.default.removeItem(at: url)
    }

    let writer = try AVAssetWriter(outputURL: url, fileType: .mp4)
    let vSettings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: W,
        AVVideoHeightKey: H,
        AVVideoCompressionPropertiesKey: [
            AVVideoAverageBitRateKey: 1_200_000,
            AVVideoMaxKeyFrameIntervalKey: 48,
            AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel
        ]
    ]
    let vInput = AVAssetWriterInput(mediaType: .video, outputSettings: vSettings)
    vInput.expectsMediaDataInRealTime = false

    let aSettings: [String: Any] = [
        AVFormatIDKey: kAudioFormatMPEG4AAC,
        AVSampleRateKey: 44100,
        AVNumberOfChannelsKey: 2,
        AVEncoderBitRateKey: 96_000
    ]
    let aInput = AVAssetWriterInput(mediaType: .audio, outputSettings: aSettings)
    aInput.expectsMediaDataInRealTime = false

    let attrs: [String: Any] = [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB,
        kCVPixelBufferWidthKey as String: W,
        kCVPixelBufferHeightKey as String: H
    ]
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: vInput, sourcePixelBufferAttributes: attrs)
    writer.add(vInput)
    writer.add(aInput)
    guard writer.startWriting() else {
        throw writer.error ?? NSError(domain: "ReelGen", code: 2, userInfo: [NSLocalizedDescriptionKey: "startWriting failed"])
    }
    writer.startSession(atSourceTime: .zero)

    let totalFrames = Int(DURATION_SEC * Double(FPS))
    let totalAudioFrames = sharedAudio.count / 2
    let audioChunk = 4096
    let colorSpace = CGColorSpaceCreateDeviceRGB()
    let pbAttrs: [String: Any] = [
        kCVPixelBufferCGImageCompatibilityKey as String: true,
        kCVPixelBufferCGBitmapContextCompatibilityKey as String: true
    ]

    let group = DispatchGroup()

    group.enter()
    let vQueue = DispatchQueue(label: "reel.video.q")
    var f = 0
    vInput.requestMediaDataWhenReady(on: vQueue) {
        while vInput.isReadyForMoreMediaData && f < totalFrames {
            var pbOpt: CVPixelBuffer?
            if let pool = adaptor.pixelBufferPool {
                CVPixelBufferPoolCreatePixelBuffer(nil, pool, &pbOpt)
            } else {
                CVPixelBufferCreate(kCFAllocatorDefault, W, H, kCVPixelFormatType_32ARGB, pbAttrs as CFDictionary, &pbOpt)
            }
            if let pb = pbOpt {
                CVPixelBufferLockBaseAddress(pb, [])
                if let base = CVPixelBufferGetBaseAddress(pb),
                   let ctx = CGContext(data: base, width: W, height: H, bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(pb), space: colorSpace, bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue) {
                    ctx.setAllowsAntialiasing(true)
                    ctx.setShouldAntialias(true)
                    ctx.setAllowsFontSmoothing(true)
                    ctx.setShouldSmoothFonts(true)
                    ctx.translateBy(x: 0, y: CGFloat(H))
                    ctx.scaleBy(x: 1.0, y: -1.0)
                    renderVerticalFrame(ctx, spec: spec, t: Double(f) / Double(FPS))
                }
                CVPixelBufferUnlockBaseAddress(pb, [])
                adaptor.append(pb, withPresentationTime: CMTime(value: CMTimeValue(f), timescale: FPS))
            }
            f += 1
        }
        if f >= totalFrames {
            vInput.markAsFinished()
            group.leave()
        }
    }

    group.enter()
    let aQueue = DispatchQueue(label: "reel.audio.q")
    var aOffset = 0
    aInput.requestMediaDataWhenReady(on: aQueue) {
        while aInput.isReadyForMoreMediaData && aOffset < totalAudioFrames {
            let count = min(audioChunk, totalAudioFrames - aOffset)
            if let sb = makeAudioSampleBuffer(pcmStereo: sharedAudio, offsetFrames: aOffset, frameCount: count, sampleRate: 44100) {
                aInput.append(sb)
            }
            aOffset += count
        }
        if aOffset >= totalAudioFrames {
            aInput.markAsFinished()
            group.leave()
        }
    }

    group.wait()
    let sem = DispatchSemaphore(value: 0)
    writer.finishWriting { sem.signal() }
    sem.wait()
    if writer.status != .completed {
        throw writer.error ?? NSError(domain: "ReelGen", code: 1, userInfo: [NSLocalizedDescriptionKey: "Reel writer failed"])
    }
}

let specPath = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "/tmp/demo_specs.json"
let outDir = CommandLine.arguments.count > 2 ? CommandLine.arguments[2] : "./static/social/reels"
try FileManager.default.createDirectory(atPath: outDir, withIntermediateDirectories: true)

let data = try Data(contentsOf: URL(fileURLWithPath: specPath))
let specs = try JSONDecoder().decode([LessonVideoSpec].self, from: data)
let sharedAudio = buildSynthAudioBuffer(durationSec: DURATION_SEC)
print("Loaded \(specs.count) specs + synthesized AAC sound design. Rendering 9:16 Reels to \(outDir)...")

for (idx, sp) in specs.enumerated() {
    let outFile = (outDir as NSString).appendingPathComponent("lesson-\(sp.id)-reel.mp4")
    try writeVerticalReel(outputPath: outFile, spec: sp, sharedAudio: sharedAudio)
    print("[\(idx + 1)/\(specs.count)] Rendered 9:16 Reel lesson-\(sp.id)-reel.mp4 (\(sp.tool_name))")
}
print("ALL \(specs.count) 9:16 REELS RENDERED SUCCESSFULLY!")
