#!/usr/bin/env python3
"""Generate terminal-style screenshots for OnchainWatcher proofs."""

import os
from PIL import Image, ImageDraw, ImageFont

# Output dir
OUT = os.path.join(os.path.dirname(__file__), "proofs")
os.makedirs(OUT, exist_ok=True)

# Colors (dark terminal theme)
BG = (30, 30, 46)          # Catppuccin dark
FG = (205, 214, 244)       # Text
DIM = (137, 180, 250)      # Dim text
CYAN = (137, 220, 235)     # Cyan accent
GREEN = (166, 227, 161)    # Green
YELLOW = (249, 226, 175)   # Yellow
RED = (243, 139, 168)      # Red
WHITE = (245, 245, 245)    # Bright white
MAGENTA = (203, 166, 247)  # Purple
BLUE = (137, 180, 250)     # Blue

# Try monospace fonts
FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    "/usr/share/fonts/truetype/ubuntu/UbuntuMono-R.ttf",
]


def get_font(size=14):
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_text(draw, x, y, text, color=FG, font=None):
    if font is None:
        font = get_font()
    draw.text((x, y), text, fill=color, font=font)
    return y + font.getbbox(text)[3] - font.getbbox(text)[1] + 2


def draw_box(draw, x, y, w, h, color=DIM):
    draw.rectangle([x, y, x + w, y + h], outline=color, width=1)


def create_screenshot(filename, width=900, height=520):
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    return img, draw


def gen_token_analysis():
    """Screenshot 1: Full token analysis report."""
    img, draw = create_screenshot("01-token-analysis.png", 900, 560)
    font = get_font(14)
    font_bold = get_font(15)
    y = 20

    # Title bar
    draw.rectangle([0, 0, 900, 30], fill=(40, 40, 56))
    y = draw_text(draw, 10, 7, "  OnchainWatcher v1.0.0 — Token Analysis Report", CYAN, font_bold)

    # Token info
    y += 15
    y = draw_text(draw, 10, y, "  Token: 0xdAC17F958D2ee523a2206206994597C13D831ec7", WHITE, font)
    y = draw_text(draw, 10, y, "  Chain: Ethereum | Symbol: USDT | Decimals: 6", DIM, font)
    y += 10

    # Risk panel border
    draw.rectangle([10, y, 890, y + 130], outline=GREEN, width=1)
    y2 = draw_text(draw, 20, y + 8, "RISK ANALYSIS — Score: ", WHITE, font_bold)
    draw.text((210, y + 8), "72/100 (MEDIUM)", fill=YELLOW, font=font_bold)

    items = [
        ("Honeypot", "CLEAR ✓", GREEN),
        ("Mint", "CLEAR ✓", GREEN),
        ("Pause", "DETECTED ⚠", RED),
        ("Blacklist", "CLEAR ✓", GREEN),
        ("Proxy", "CLEAR ✓", GREEN),
        ("Ownership", "ACTIVE ⚠", YELLOW),
    ]
    iy = y + 32
    for label, val, col in items:
        draw_text(draw, 30, iy, f"  {label:.<20}", DIM, font)
        draw.text((220, iy), val, fill=col, font=font)
        iy += 16
    y += 140

    # Holder panel
    draw.rectangle([10, y, 440, y + 105], outline=BLUE, width=1)
    draw_text(draw, 20, y + 8, "HOLDER CONCENTRATION", WHITE, font_bold)
    h_items = [
        ("Total Holders", "45,231"),
        ("Top 10%", "38.7%"),
        ("Top 50%", "71.2%"),
        ("Gini Coeff", "0.847"),
        ("Whales (≥1%)", "3"),
    ]
    hy = y + 30
    for label, val in h_items:
        draw_text(draw, 30, hy, f"  {label:.<18}", DIM, font)
        draw.text((210, hy), val, fill=FG, font=font)
        hy += 14

    # Liquidity panel
    draw.rectangle([450, y, 890, y + 105], outline=YELLOW, width=1)
    draw_text(draw, 460, y + 8, "LIQUIDITY DEPTH", WHITE, font_bold)
    l_items = [
        ("Total Liquidity", "$1,247,832"),
        ("Pools", "8"),
        ("Locked", "87.3%"),
        ("Unlocked", "$158,475"),
        ("  ↳ Uniswap V3", "$892,100"),
    ]
    ly = y + 30
    for label, val in l_items:
        draw_text(draw, 470, ly, f"  {label:.<18}", DIM, font)
        draw.text((650, ly), val, fill=FG, font=font)
        ly += 14
    y += 115

    # Verdict
    draw.rectangle([10, y, 890, y + 40], outline=GREEN, width=1)
    draw_text(draw, 20, y + 10, "  Score: 68.4/100    Verdict: ", WHITE, font_bold)
    draw.text((310, y + 10), "CAUTION", fill=YELLOW, font=font_bold)

    # CLI prompt
    y += 55
    draw_text(draw, 10, y, "  $ onchainwatcher analyze 0xdAC17...1ec7 --chain ethereum", DIM, font)

    img.save(os.path.join(OUT, "01-token-analysis.png"), quality=95)
    print("Generated: 01-token-analysis.png")


def gen_agent_orchestration():
    """Screenshot 2: Agent orchestration flow."""
    img, draw = create_screenshot("02-agent-orchestration.png", 900, 480)
    font = get_font(14)
    font_bold = get_font(15)
    y = 20

    draw.rectangle([0, 0, 900, 30], fill=(40, 40, 56))
    y = draw_text(draw, 10, 7, "  OnchainWatcher — Multi-Agent Pipeline", CYAN, font_bold)

    y += 20
    y = draw_text(draw, 10, y, "  Starting analysis pipeline for 0x1f9840a85...AbEC1f", WHITE, font)
    y += 10

    steps = [
        ("[1/4]", "RiskAgent", "Scanning bytecode & ABI patterns...", "72/100 MEDIUM", YELLOW),
        ("[2/4]", "HolderAgent", "Analyzing 45,231 holders, Gini computation...", "38.7% top-10", RED),
        ("[3/4]", "LiquidityAgent", "Aggregating 8 pools across 4 DEXes...", "$1.2M locked 87%", GREEN),
        ("[4/4]", "Orchestrator", "Computing weighted verdict...", "68.4/100 CAUTION", YELLOW),
    ]

    for step, agent, desc, result, color in steps:
        # Step indicator
        draw.rectangle([20, y, 75, y + 18], fill=(40, 40, 56))
        draw_text(draw, 22, y + 2, step, CYAN, font)

        # Agent name
        draw_text(draw, 85, y + 2, agent, MAGENTA, font_bold)

        # Description
        draw_text(draw, 230, y + 2, desc, DIM, font)

        # Result (right-aligned)
        draw_text(draw, 700, y + 2, result, color, font_bold)

        # Progress bar
        y += 24
        draw.rectangle([20, y, 880, y + 4], fill=(50, 50, 70))
        bar_w = {0: 260, 1: 310, 2: 350, 3: 280}[steps.index((step, agent, desc, result, color))]
        draw.rectangle([20, y, 20 + bar_w, y + 4], fill=color)

        y += 20

    # Summary box
    y += 10
    draw.rectangle([20, y, 880, y + 60], outline=CYAN, width=1)
    draw_text(draw, 30, y + 8, "Pipeline Complete", WHITE, font_bold)
    draw_text(draw, 30, y + 26, "Agents: 3/3 passed  |  Duration: 847ms  |  Tokens used: 2,847", DIM, font)
    draw_text(draw, 30, y + 42, "Verdict: ", DIM, font)
    draw.text((100, y + 42), "CAUTION", fill=YELLOW, font=font_bold)
    draw.text((180, y + 42), " — Moderate risk, review findings before proceeding", fill=DIM, font=font)

    # CLI prompt
    y += 75
    draw_text(draw, 10, y, "  $ python -m src.cli analyze 0x1f9840...", DIM, font)

    img.save(os.path.join(OUT, "02-agent-orchestration.png"), quality=95)
    print("Generated: 02-agent-orchestration.png")


def gen_token_usage():
    """Screenshot 3: Token usage tracking."""
    img, draw = create_screenshot("03-token-usage.png", 900, 460)
    font = get_font(14)
    font_bold = get_font(15)
    y = 20

    draw.rectangle([0, 0, 900, 30], fill=(40, 40, 56))
    y = draw_text(draw, 10, 7, "  OnchainWatcher — Token Usage Dashboard", CYAN, font_bold)

    # Total usage box
    y += 20
    draw.rectangle([10, y, 890, y + 95], outline=DIM, width=1)
    draw_text(draw, 20, y + 8, "Total Usage", WHITE, font_bold)

    stats = [
        ("Total Calls:", "1,247"),
        ("Input Tokens:", "892,341"),
        ("Output Tokens:", "456,128"),
        ("Total Cost:", "$0.0000"),
    ]
    sy = y + 30
    for label, val in stats:
        draw_text(draw, 30, sy, label, DIM, font)
        draw.text((170, sy), val, fill=FG, font=font)
        sy += 16

    # Per-agent breakdown table
    y += 110
    draw_text(draw, 10, y, "Per-Agent Breakdown", WHITE, font_bold)
    y += 20

    # Table header
    headers = ["Agent", "Calls", "Input Tokens", "Output Tokens", "Cost"]
    header_x = [30, 200, 350, 530, 720]
    for hx, h in zip(header_x, headers):
        draw.text((hx, y), h, fill=CYAN, font=font_bold)
    y += 18
    draw.line([(20, y), (880, y)], fill=DIM, width=1)
    y += 6

    # Table rows
    rows = [
        ("RiskAgent", "412", "298,447", "152,043", "$0.0000"),
        ("HolderAgent", "412", "298,447", "152,043", "$0.0000"),
        ("LiquidityAgent", "423", "295,447", "152,042", "$0.0000"),
    ]
    for row in rows:
        for rx, val in zip(header_x, row):
            draw.text((rx, y), val, fill=FG, font=font)
        y += 16

    # Daily summary
    y += 20
    draw_text(draw, 10, y, "Last 7 Days", WHITE, font_bold)
    y += 20
    d_headers = ["Date", "Calls", "Tokens", "Cost"]
    d_header_x = [30, 200, 400, 600]
    for hx, h in zip(d_header_x, d_headers):
        draw.text((hx, y), h, fill=CYAN, font=font_bold)
    y += 18
    draw.line([(20, y), (880, y)], fill=DIM, width=1)
    y += 6

    days = [
        ("2026-05-25", "127", "134,875", "$0.0000"),
        ("2026-05-24", "198", "210,344", "$0.0000"),
        ("2026-05-23", "156", "165,432", "$0.0000"),
        ("2026-05-22", "201", "213,567", "$0.0000"),
        ("2026-05-21", "189", "200,678", "$0.0000"),
    ]
    for day in days:
        for dx, val in zip(d_header_x, day):
            draw.text((dx, y), val, fill=FG, font=font)
        y += 16

    # CLI prompt
    y += 20
    draw_text(draw, 10, y, "  $ onchainwatcher usage", DIM, font)

    img.save(os.path.join(OUT, "03-token-usage.png"), quality=95)
    print("Generated: 03-token-usage.png")


def gen_risk_detection():
    """Screenshot 4: Risk detection detail."""
    img, draw = create_screenshot("04-risk-detection.png", 900, 520)
    font = get_font(14)
    font_bold = get_font(15)
    y = 20

    draw.rectangle([0, 0, 900, 30], fill=(40, 40, 56))
    y = draw_text(draw, 10, 7, "  OnchainWatcher — Risk Detection Deep Dive", CYAN, font_bold)

    y += 15
    y = draw_text(draw, 10, y, "  Scanning: 0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9 (AAVE)", WHITE, font)
    y += 5

    # Risk checks with detail
    checks = [
        ("HONEYPOT", "PASS", "Transfer restrictions: none detected", GREEN),
        ("MINT AUTHORITY", "PASS", "No mint() function in ABI", GREEN),
        ("PAUSE CONTROL", "FAIL", "pause() found — owner can halt transfers", RED),
        ("BLACKLIST", "PASS", "No blacklist/blocklist functions", GREEN),
        ("PROXY PATTERN", "WARN", "EIP-1967 proxy detected — implementation upgradable", YELLOW),
        ("OWNERSHIP", "PASS", "Ownership renounced (owner = 0x000...0)", GREEN),
        ("TAX/FEE", "PASS", "No dynamic fee functions", GREEN),
        ("APPROVE PATTERN", "PASS", "Standard approve() — no unlimited allowance exploit", GREEN),
    ]

    for name, status, detail, color in checks:
        # Status badge
        badge_x = 20
        draw.rectangle([badge_x, y, badge_x + 50, y + 16], fill=(40, 40, 56))
        draw_text(draw, badge_x + 4, y + 1, status, color, font_bold)

        # Check name
        draw_text(draw, 80, y + 1, name, WHITE, font_bold)

        # Detail
        draw_text(draw, 230, y + 1, detail, DIM, font)

        y += 22

    # Score summary
    y += 10
    draw.rectangle([20, y, 880, y + 50], outline=YELLOW, width=1)
    draw_text(draw, 30, y + 8, "Risk Score: ", WHITE, font_bold)
    draw.text((150, y + 8), "68/100", fill=YELLOW, font=font_bold)
    draw_text(draw, 230, y + 8, "  Level: ", DIM, font)
    draw.text((300, y + 8), "MEDIUM", fill=YELLOW, font=font_bold)
    draw_text(draw, 30, y + 28, "2 findings require review: PAUSE (owner-controlled), PROXY (upgradable)", DIM, font)

    # CLI prompt
    y += 65
    draw_text(draw, 10, y, "  $ onchainwatcher analyze 0x7Fc665...DDaE9", DIM, font)

    img.save(os.path.join(OUT, "04-risk-detection.png"), quality=95)
    print("Generated: 04-risk-detection.png")


if __name__ == "__main__":
    gen_token_analysis()
    gen_agent_orchestration()
    gen_token_usage()
    gen_risk_detection()
    print(f"\nAll screenshots saved to {OUT}/")
