import Foundation
import AVFoundation
import CoreGraphics
import CoreText

// ============================================================================
// Learn AI Asia — Batch 13s Engineer-Terminal-to-Result HD Video Generator
// Reads /tmp/demo_specs.json and renders ALL 26+ AI Skill MP4 videos
// at crisp 1280x720 24fps ~900kbps H.264 (~550-750KB each, fast on mobile!).
// ============================================================================

let W: Int = 1280
let H: Int = 720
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

let fontTitleBold = makeFont("PingFangTC-Semibold", size: 36)
let fontH2 = makeFont("PingFangTC-Semibold", size: 25)
let fontH3 = makeFont("PingFangTC-Semibold", size: 20)
let fontBodyBold = makeFont("PingFangTC-Semibold", size: 18)
let fontSmall = makeFont("PingFangTC-Medium", size: 15)
let fontTiny = makeFont("PingFangTC-Medium", size: 13)
let fontCode = makeFont("Menlo-Regular", size: 18)
let fontCodeBold = makeFont("Menlo-Bold", size: 18)
let fontCodeSm = makeFont("Menlo-Regular", size: 15)
let fontCodeSmBold = makeFont("Menlo-Bold", size: 15)
let fontStarSm = makeFont("PingFangTC-Semibold", size: 22)
let fontStarLg = makeFont("PingFangTC-Semibold", size: 54)

func fillRoundRect(_ ctx: CGContext, x: CGFloat, y: CGFloat, w: CGFloat, h: CGFloat, r: CGFloat, fill: CGColor, stroke: CGColor? = nil, lineWidth: CGFloat = 1.5) {
    let rect = CGRect(x: x, y: y, width: w, height: h)
    let path = CGPath(roundedRect: rect, cornerWidth: r, cornerHeight: r, transform: nil)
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

func cgText(_ ctx: CGContext, _ text: String, x: CGFloat, y: CGFloat, w: CGFloat = 1100, h: CGFloat = 80, font: CTFont, color: CGColor, align: TextAlign = .left) {
    if text.isEmpty { return }
    let attrs: [CFString: Any] = [
        kCTFontAttributeName: font,
        kCTForegroundColorAttributeName: color
    ]
    let attrStr = CFAttributedStringCreate(nil, text as CFString, attrs as CFDictionary)!
    let line = CTLineCreateWithAttributedString(attrStr)
    var ascent: CGFloat = 0
    var descent: CGFloat = 0
    var leading: CGFloat = 0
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

func measureCodeWidth(_ text: String, font: CTFont) -> CGFloat {
    if text.isEmpty { return 0 }
    let attrs: [CFString: Any] = [kCTFontAttributeName: font]
    let attrStr = CFAttributedStringCreate(nil, text as CFString, attrs as CFDictionary)!
    let line = CTLineCreateWithAttributedString(attrStr)
    return CGFloat(CTLineGetTypographicBounds(line, nil, nil, nil))
}

// ============================================================================
// JSON Spec Models
// ============================================================================
struct LineSpec: Codable {
    let prefix: String
    let text: String
    let prefixHex: UInt32
    let textHex: UInt32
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

struct AnyCodable: Codable {
    let strVal: String
    let boolVal: Bool
    init(from decoder: Decoder) throws {
        let c = try decoder.singleValueContainer()
        if let b = try? c.decode(Bool.self) {
            self.boolVal = b
            self.strVal = b ? "true" : "false"
        } else if let s = try? c.decode(String.self) {
            self.strVal = s
            self.boolVal = false
        } else {
            self.strVal = ""
            self.boolVal = false
        }
    }
    func encode(to encoder: Encoder) throws {}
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
// Drawing Routines
// ============================================================================
func drawBrandWatermark(_ ctx: CGContext, accentHex: UInt32, toolName: String, stepText: String) {
    fillGradientRect(ctx, x: 48, y: 30, w: 38, h: 38, c1: hexColor(0x7C3AED), c2: hexColor(0x10B981), r: 10)
    cgText(ctx, "✦", x: 48, y: 34, w: 38, h: 34, font: fontStarSm, color: hexColor(0xFFFFFF), align: .center)
    cgText(ctx, "Learn AI Asia", x: 98, y: 35, w: 220, h: 30, font: fontH3, color: hexColor(0xFFFFFF))

    fillRoundRect(ctx, x: 950, y: 30, w: 282, h: 38, r: 19, fill: hexColor(accentHex, alpha: 0.18), stroke: hexColor(accentHex, alpha: 0.65), lineWidth: 1.5)
    cgText(ctx, "\(toolName) · \(stepText)", x: 950, y: 38, w: 282, h: 28, font: fontSmall, color: hexColor(0xFFFFFF), align: .center)
}

func drawEngineerTerminal(_ ctx: CGContext, spec: LessonVideoSpec, t: Double) {
    fillGradientRect(ctx, x: 0, y: 0, w: CGFloat(W), h: CGFloat(H), c1: hexColor(0x070B14), c2: hexColor(0x0F172A))
    drawCircle(ctx, cx: 1120, cy: 130, r: 220, fill: hexColor(spec.accent, alpha: 0.11))
    drawCircle(ctx, cx: 160, cy: 640, r: 200, fill: hexColor(0x6366F1, alpha: 0.09))

    ctx.saveGState()
    ctx.setStrokeColor(hexColor(0x334155, alpha: 0.16))
    ctx.setLineWidth(1)
    for gx in stride(from: 0, through: W, by: 64) {
        ctx.move(to: CGPoint(x: gx, y: 0)); ctx.addLine(to: CGPoint(x: gx, y: H))
    }
    for gy in stride(from: 0, through: H, by: 64) {
        ctx.move(to: CGPoint(x: 0, y: gy)); ctx.addLine(to: CGPoint(x: W, y: gy))
    }
    ctx.strokePath()
    ctx.restoreGState()

    drawBrandWatermark(ctx, accentHex: spec.accent, toolName: spec.tool_name, stepText: "STEP 1 · 輸入 Prompt")
    cgText(ctx, spec.skill_title, x: 48, y: 84, w: 1184, h: 42, font: fontH2, color: hexColor(0xE2E8F0))

    let tx: CGFloat = 56, ty: CGFloat = 142, tw: CGFloat = 1168, th: CGFloat = 516
    fillRoundRect(ctx, x: tx, y: ty, w: tw, h: th, r: 20, fill: hexColor(0x0B1120, alpha: 0.96), stroke: hexColor(spec.accent, alpha: 0.45), lineWidth: 2)

    fillRoundRect(ctx, x: tx, y: ty, w: tw, h: 46, r: 20, fill: hexColor(0x1E293B))
    ctx.setFillColor(hexColor(0x1E293B))
    ctx.fill(CGRect(x: tx, y: ty + 24, width: tw, height: 22))
    drawCircle(ctx, cx: tx + 26, cy: ty + 23, r: 7, fill: hexColor(0xEF4444))
    drawCircle(ctx, cx: tx + 48, cy: ty + 23, r: 7, fill: hexColor(0xF59E0B))
    drawCircle(ctx, cx: tx + 70, cy: ty + 23, r: 7, fill: hexColor(0x10B981))
    cgText(ctx, spec.file_title, x: tx + 100, y: ty + 13, w: 960, h: 24, font: fontCodeSm, color: hexColor(0x94A3B8), align: .center)

    let totalChars = max(1, spec.lines.reduce(0) { $0 + $1.text.count })
    let typingProgress = clamp((t - 0.15) / 3.90)
    var charsBudget = Int(Double(totalChars) * typingProgress)

    var cursorX: CGFloat = tx + 86
    var cursorY: CGFloat = ty + 72
    var rowY: CGFloat = ty + 70

    for (idx, line) in spec.lines.enumerated() {
        cgText(ctx, String(format: "%02d", idx + 1), x: tx + 22, y: rowY + 2, w: 36, h: 28, font: fontCodeSm, color: hexColor(0x475569), align: .right)
        if charsBudget <= 0 && idx > 0 {
            rowY += 54
            continue
        }
        let visibleCount = min(line.text.count, max(0, charsBudget))
        let visibleText = String(line.text.prefix(visibleCount))
        charsBudget -= line.text.count

        cgText(ctx, line.prefix, x: tx + 76, y: rowY, w: 170, h: 32, font: fontCodeBold, color: hexColor(line.prefixHex))
        let prefixOffset: CGFloat = CGFloat(line.prefix.count) * 11.6 + 10
        cgText(ctx, visibleText, x: tx + 76 + prefixOffset, y: rowY, w: tw - 110 - prefixOffset, h: 36, font: fontCode, color: hexColor(line.textHex))

        if visibleCount < line.text.count || idx == spec.lines.count - 1 {
            let measured = measureCodeWidth(visibleText, font: fontCode)
            cursorX = tx + 76 + prefixOffset + measured + 4
            cursorY = rowY + 2
        }
        rowY += 54
    }

    if (Int(t * 6.0) % 2 == 0 || typingProgress < 1.0) && t < 4.55 {
        fillRoundRect(ctx, x: min(cursorX, tx + tw - 30), y: cursorY, w: 11, h: 24, r: 2, fill: hexColor(spec.accent))
    }

    if t >= 4.0 {
        let p = easeOutCubic((t - 4.0) / 0.85)
        let barY = ty + th - 64
        fillRoundRect(ctx, x: tx + 24, y: barY, w: tw - 48, h: 42, r: 12, fill: hexColor(0x0F172A), stroke: hexColor(spec.accent, alpha: 0.6), lineWidth: 1.5)
        fillGradientRect(ctx, x: tx + 26, y: barY + 2, w: (tw - 52) * CGFloat(p), h: 38, c1: hexColor(spec.accent, alpha: 0.35), c2: hexColor(spec.accent, alpha: 0.85), r: 10)
        cgText(ctx, "⚡ AI Executing Prompt... \(Int(p * 100))%", x: tx + 42, y: barY + 9, w: 600, h: 26, font: fontCodeSmBold, color: hexColor(0xFFFFFF))
        cgText(ctx, "0.8s · Ready", x: tx + tw - 220, y: barY + 9, w: 170, h: 26, font: fontCodeSmBold, color: hexColor(0xFEF08A), align: .right)
    }
}

func drawTableResult(_ ctx: CGContext, spec: LessonVideoSpec, tbl: TableSpec, st: Double) {
    fillGradientRect(ctx, x: 0, y: 0, w: CGFloat(W), h: CGFloat(H), c1: hexColor(spec.bg1), c2: hexColor(0x0F172A))
    drawBrandWatermark(ctx, accentHex: spec.accent, toolName: spec.tool_name, stepText: "STEP 2 · 即時成果")

    let fixedPhase = st >= 1.5
    cgText(ctx, fixedPhase ? tbl.header_ok : tbl.header_bad, x: 48, y: 84, w: 1184, h: 42, font: fontH2, color: fixedPhase ? hexColor(0x6EE7B7) : hexColor(0xFCA5A5))

    let ex: CGFloat = 56, ey: CGFloat = 142, ew: CGFloat = 1168, eh: CGFloat = 468
    fillRoundRect(ctx, x: ex, y: ey, w: ew, h: eh, r: 18, fill: hexColor(0xFFFFFF), stroke: hexColor(spec.accent, alpha: 0.6), lineWidth: 2)

    fillRoundRect(ctx, x: ex, y: ey, w: ew, h: 50, r: 18, fill: hexColor(0x065F46))
    ctx.setFillColor(hexColor(0x065F46))
    ctx.fill(CGRect(x: ex, y: ey + 26, width: ew, height: 24))
    cgText(ctx, tbl.window_title, x: ex + 24, y: ey + 13, w: 960, h: 28, font: fontBodyBold, color: hexColor(0xFFFFFF))

    fillRoundRect(ctx, x: ex + 18, y: ey + 64, w: ew - 36, h: 46, r: 10, fill: hexColor(0xF1F5F9), stroke: hexColor(fixedPhase ? spec.accent : 0xCBD5E1), lineWidth: 2)
    cgText(ctx, "fx", x: ex + 34, y: ey + 75, w: 34, h: 28, font: fontCodeBold, color: hexColor(0x047857))
    let formProg = clamp((st - 0.65) / 1.0)
    let shownFormula = st < 0.65 ? tbl.formula_bad : String(tbl.formula_ok.prefix(Int(Double(tbl.formula_ok.count) * formProg)))
    cgText(ctx, shownFormula, x: ex + 78, y: ey + 75, w: ew - 110, h: 28, font: fontCodeSmBold, color: st < 0.65 ? hexColor(0xDC2626) : hexColor(0x0F172A))

    let ty = ey + 126
    fillRoundRect(ctx, x: ex + 18, y: ty, w: ew - 36, h: 44, r: 8, fill: hexColor(0x0F172A))
    let colXs: [CGFloat] = [36, 180, 500, 680, 860]
    for (i, title) in tbl.cols.prefix(5).enumerated() {
        cgText(ctx, title, x: ex + colXs[i], y: ty + 10, w: 260, h: 26, font: fontSmall, color: hexColor(0xFFFFFF))
    }

    for (i, r) in tbl.rows.prefix(4).enumerated() {
        if r.count < 8 { continue }
        let ry = ty + 54 + CGFloat(i) * 68
        let isClean = st >= (1.5 + Double(i) * 0.42)
        let isWarn = r[7].boolVal
        let bg = isClean ? (isWarn ? hexColor(0xFFFBEB) : hexColor(0xECFDF5)) : hexColor(0xFEF2F2)
        let border = isClean ? (isWarn ? hexColor(0xF59E0B) : hexColor(0x10B981)) : hexColor(0xFCA5A5)
        fillRoundRect(ctx, x: ex + 18, y: ry, w: ew - 36, h: 58, r: 10, fill: bg, stroke: border, lineWidth: 1.5)

        cgText(ctx, isClean ? r[1].strVal : r[0].strVal, x: ex + 36, y: ry + 16, w: 140, h: 28, font: fontCodeSm, color: hexColor(0x334155))
        cgText(ctx, isClean ? r[3].strVal : r[2].strVal, x: ex + 180, y: ry + 16, w: 300, h: 28, font: fontBodyBold, color: hexColor(0x0F172A))
        cgText(ctx, r[4].strVal, x: ex + 500, y: ry + 16, w: 160, h: 28, font: fontCodeSmBold, color: hexColor(0x0F172A))
        cgText(ctx, isClean ? r[5].strVal : "#N/A", x: ex + 680, y: ry + 16, w: 160, h: 28, font: fontCodeSmBold, color: isClean ? hexColor(0x0F172A) : hexColor(0xDC2626))

        let stBg = isClean ? (isWarn ? hexColor(0xFEF3C7) : hexColor(0xD1FAE5)) : hexColor(0xFEE2E2)
        let stCol = isClean ? (isWarn ? hexColor(0xB45309) : hexColor(0x047857)) : hexColor(0xDC2626)
        fillRoundRect(ctx, x: ex + 856, y: ry + 12, w: 266, h: 34, r: 17, fill: stBg)
        cgText(ctx, isClean ? r[6].strVal : "✕ 待人工修復", x: ex + 856, y: ry + 18, w: 266, h: 26, font: fontSmall, color: stCol, align: .center)
    }

    if st >= 1.2 && st <= 3.2 {
        let beamP = clamp((st - 1.2) / 1.9)
        let beamY = ty + 48 + CGFloat(beamP) * 280
        fillGradientRect(ctx, x: ex + 18, y: beamY - 6, w: ew - 36, h: 12, c1: hexColor(spec.accent, alpha: 0.0), c2: hexColor(spec.accent, alpha: 0.9), r: 6)
    }

    if st >= 3.2 {
        let bp = easeOutCubic((st - 3.2) / 0.5)
        let by = 632 + CGFloat(1.0 - bp) * 28
        fillRoundRect(ctx, x: 220, y: by, w: 840, h: 56, r: 28, fill: hexColor(spec.accent))
        cgText(ctx, tbl.impact, x: 220, y: by + 13, w: 840, h: 32, font: fontH3, color: hexColor(0x022C22), align: .center)
    }
}

func drawCards3Result(_ ctx: CGContext, spec: LessonVideoSpec, c3: Cards3Spec, st: Double) {
    fillGradientRect(ctx, x: 0, y: 0, w: CGFloat(W), h: CGFloat(H), c1: hexColor(spec.bg1), c2: hexColor(0x0F172A))
    drawBrandWatermark(ctx, accentHex: spec.accent, toolName: spec.tool_name, stepText: "STEP 2 · 即時成果")
    cgText(ctx, c3.header_ok, x: 48, y: 84, w: 1184, h: 42, font: fontH2, color: hexColor(0xE2E8F0))

    let cardW: CGFloat = 368, cardH: CGFloat = 250, gap: CGFloat = 28, startX: CGFloat = 60, cardY: CGFloat = 148
    for (i, ag) in c3.cards.prefix(3).enumerated() {
        let appear = easeOutCubic((st - Double(i) * 0.42) / 0.52)
        if appear <= 0.01 { continue }
        let cx = startX + CGFloat(i) * (cardW + gap)
        let cy = cardY + CGFloat(1.0 - appear) * 30

        fillRoundRect(ctx, x: cx, y: cy, w: cardW, h: cardH, r: 18, fill: hexColor(0x111C33), stroke: hexColor(ag.accent, alpha: 0.75), lineWidth: 2)
        fillRoundRect(ctx, x: cx + 16, y: cy + 16, w: cardW - 32, h: 42, r: 10, fill: hexColor(ag.accent, alpha: 0.16))
        cgText(ctx, "\(ag.icon) \(ag.role)", x: cx + 26, y: cy + 25, w: cardW - 52, h: 28, font: fontBodyBold, color: hexColor(0xFFFFFF))

        cgText(ctx, ag.pt1, x: cx + 22, y: cy + 78, w: cardW - 44, h: 32, font: fontSmall, color: hexColor(0xE2E8F0))
        cgText(ctx, ag.pt2, x: cx + 22, y: cy + 118, w: cardW - 44, h: 32, font: fontSmall, color: hexColor(0xCBD5E1))

        fillRoundRect(ctx, x: cx + 18, y: cy + 186, w: cardW - 36, h: 44, r: 12, fill: hexColor(ag.accent, alpha: 0.22))
        cgText(ctx, ag.badge, x: cx + 18, y: cy + 196, w: cardW - 36, h: 28, font: fontSmall, color: hexColor(0xFEF08A), align: .center)
    }

    if st >= 1.75 {
        let lp = easeOutCubic((st - 1.75) / 0.45)
        ctx.saveGState()
        ctx.setStrokeColor(hexColor(spec.accent, alpha: CGFloat(lp * 0.85)))
        ctx.setLineWidth(3)
        let midY: CGFloat = 428
        for i in 0..<3 {
            let xTop = startX + CGFloat(i) * (cardW + gap) + cardW / 2
            ctx.move(to: CGPoint(x: xTop, y: cardY + cardH + 4)); ctx.addLine(to: CGPoint(x: xTop, y: midY))
        }
        ctx.move(to: CGPoint(x: startX + cardW / 2, y: midY))
        ctx.addLine(to: CGPoint(x: startX + 2 * (cardW + gap) + cardW / 2, y: midY))
        ctx.move(to: CGPoint(x: CGFloat(W) / 2, y: midY))
        ctx.addLine(to: CGPoint(x: CGFloat(W) / 2, y: 454))
        ctx.strokePath()
        ctx.restoreGState()
    }

    if st >= 2.1 {
        let fp = easeOutCubic((st - 2.1) / 0.55)
        let fy = 458 + CGFloat(1.0 - fp) * 28
        fillGradientRect(ctx, x: 60, y: fy, w: 1160, h: 214, c1: hexColor(0x0F294A), c2: hexColor(0x064E3B), r: 22)
        fillRoundRect(ctx, x: 60, y: fy, w: 1160, h: 214, r: 22, fill: hexColor(0x000000, alpha: 0.0), stroke: hexColor(spec.accent, alpha: 0.85), lineWidth: 2)

        fillRoundRect(ctx, x: 86, y: fy + 20, w: 320, h: 34, r: 17, fill: hexColor(spec.accent))
        cgText(ctx, c3.synth_badge, x: 86, y: fy + 25, w: 320, h: 26, font: fontSmall, color: hexColor(0x082F49), align: .center)
        cgText(ctx, c3.synth_meta, x: 800, y: fy + 25, w: 390, h: 26, font: fontSmall, color: hexColor(0x6EE7B7), align: .right)

        cgText(ctx, c3.synth_title, x: 86, y: fy + 70, w: 1100, h: 36, font: fontH3, color: hexColor(0xFFFFFF))
        cgText(ctx, c3.synth_sub, x: 86, y: fy + 118, w: 1100, h: 34, font: fontSmall, color: hexColor(0xE2E8F0))

        fillRoundRect(ctx, x: 86, y: fy + 162, w: 1108, h: 36, r: 10, fill: hexColor(0x020617, alpha: 0.55))
        cgText(ctx, c3.synth_tip, x: 104, y: fy + 170, w: 1070, h: 24, font: fontTiny, color: hexColor(0xFDE68A))
    }
}

func drawOutroCard(_ ctx: CGContext, spec: LessonVideoSpec, localT: Double) {
    let p = easeOutCubic(localT / 0.45)
    fillGradientRect(ctx, x: 0, y: 0, w: CGFloat(W), h: CGFloat(H), c1: hexColor(0x06101F), c2: hexColor(0x0F172A))
    drawCircle(ctx, cx: 640, cy: 340, r: 280 * CGFloat(p), fill: hexColor(spec.accent, alpha: 0.14))

    let lift = CGFloat(1.0 - p) * 26.0
    fillGradientRect(ctx, x: 590, y: 170 + lift, w: 100, h: 100, c1: hexColor(0x7C3AED), c2: hexColor(0x10B981), r: 26)
    cgText(ctx, "✦", x: 590, y: 186 + lift, w: 100, h: 74, font: fontStarLg, color: hexColor(0xFFFFFF), align: .center)

    cgText(ctx, spec.outro_headline, x: 80, y: 300 + lift, w: 1120, h: 56, font: fontTitleBold, color: hexColor(0xFFFFFF), align: .center)
    cgText(ctx, spec.outro_subline, x: 140, y: 368 + lift, w: 1000, h: 40, font: fontH2, color: hexColor(0xA7F3D0), align: .center)

    fillRoundRect(ctx, x: 430, y: 452 + lift, w: 420, h: 64, r: 32, fill: hexColor(0xFFFFFF))
    cgText(ctx, "複製完整指令 → learnaiasia.com", x: 430, y: 468 + lift, w: 420, h: 36, font: fontH3, color: hexColor(0x0F172A), align: .center)
}

func renderLessonSpec(_ ctx: CGContext, spec: LessonVideoSpec, t: Double) {
    if t < 4.9 {
        drawEngineerTerminal(ctx, spec: spec, t: t)
    } else if t >= 11.2 {
        drawOutroCard(ctx, spec: spec, localT: t - 11.2)
    } else if spec.mode == "table", let tbl = spec.table {
        drawTableResult(ctx, spec: spec, tbl: tbl, st: t - 4.9)
    } else if let c3 = spec.cards3 {
        drawCards3Result(ctx, spec: spec, c3: c3, st: t - 4.9)
    }
}

func writeVideo(outputPath: String, spec: LessonVideoSpec) throws {
    let url = URL(fileURLWithPath: outputPath)
    if FileManager.default.fileExists(atPath: outputPath) {
        try FileManager.default.removeItem(at: url)
    }

    let writer = try AVAssetWriter(outputURL: url, fileType: .mp4)
    let settings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: W,
        AVVideoHeightKey: H,
        AVVideoCompressionPropertiesKey: [
            AVVideoAverageBitRateKey: 900_000,
            AVVideoMaxKeyFrameIntervalKey: 48,
            AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel
        ]
    ]
    let input = AVAssetWriterInput(mediaType: .video, outputSettings: settings)
    input.expectsMediaDataInRealTime = false

    let attrs: [String: Any] = [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB,
        kCVPixelBufferWidthKey as String: W,
        kCVPixelBufferHeightKey as String: H
    ]
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: attrs)
    writer.add(input)
    guard writer.startWriting() else {
        throw writer.error ?? NSError(domain: "VideoGen", code: 2, userInfo: [NSLocalizedDescriptionKey: "startWriting failed"])
    }
    writer.startSession(atSourceTime: .zero)

    let totalFrames = Int(DURATION_SEC * Double(FPS))
    let colorSpace = CGColorSpaceCreateDeviceRGB()
    let pbAttrs: [String: Any] = [
        kCVPixelBufferCGImageCompatibilityKey as String: true,
        kCVPixelBufferCGBitmapContextCompatibilityKey as String: true
    ]

    for f in 0..<totalFrames {
        while !input.isReadyForMoreMediaData {
            Thread.sleep(forTimeInterval: 0.004)
        }
        var pbOpt: CVPixelBuffer?
        if let pool = adaptor.pixelBufferPool {
            CVPixelBufferPoolCreatePixelBuffer(nil, pool, &pbOpt)
        } else {
            CVPixelBufferCreate(kCFAllocatorDefault, W, H, kCVPixelFormatType_32ARGB, pbAttrs as CFDictionary, &pbOpt)
        }
        guard let pb = pbOpt else { continue }
        CVPixelBufferLockBaseAddress(pb, [])
        if let base = CVPixelBufferGetBaseAddress(pb) {
            let bytesPerRow = CVPixelBufferGetBytesPerRow(pb)
            if let ctx = CGContext(
                data: base, width: W, height: H, bitsPerComponent: 8,
                bytesPerRow: bytesPerRow, space: colorSpace,
                bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue
            ) {
                ctx.setAllowsAntialiasing(true)
                ctx.setShouldAntialias(true)
                ctx.setAllowsFontSmoothing(true)
                ctx.setShouldSmoothFonts(true)
                ctx.translateBy(x: 0, y: CGFloat(H))
                ctx.scaleBy(x: 1.0, y: -1.0)
                renderLessonSpec(ctx, spec: spec, t: Double(f) / Double(FPS))
            }
        }
        CVPixelBufferUnlockBaseAddress(pb, [])
        let pts = CMTime(value: CMTimeValue(f), timescale: FPS)
        if !adaptor.append(pb, withPresentationTime: pts) { break }
    }

    input.markAsFinished()
    let sem = DispatchSemaphore(value: 0)
    writer.finishWriting { sem.signal() }
    sem.wait()
    if writer.status != .completed {
        throw writer.error ?? NSError(domain: "VideoGen", code: 1, userInfo: [NSLocalizedDescriptionKey: "Writer failed"])
    }
}

let specPath = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "/tmp/demo_specs.json"
let outDir = CommandLine.arguments.count > 2 ? CommandLine.arguments[2] : "./static/demos"
try FileManager.default.createDirectory(atPath: outDir, withIntermediateDirectories: true)

let data = try Data(contentsOf: URL(fileURLWithPath: specPath))
let specs = try JSONDecoder().decode([LessonVideoSpec].self, from: data)
print("Loaded \(specs.count) lesson specs. Batch rendering to \(outDir)...")

for (idx, sp) in specs.enumerated() {
    let outFile = (outDir as NSString).appendingPathComponent("lesson-\(sp.id)-demo.mp4")
    try writeVideo(outputPath: outFile, spec: sp)
    print("[\(idx + 1)/\(specs.count)] Rendered lesson-\(sp.id)-demo.mp4 (\(sp.tool_name))")
}
print("ALL \(specs.count) DEMO VIDEOS RENDERED SUCCESSFULLY!")
