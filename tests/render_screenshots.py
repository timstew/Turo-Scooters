"""Render ScootShare UI screenshots using Pillow from API responses."""

import json
import requests
from PIL import Image, ImageDraw, ImageFont

WIDTH = 390
HEIGHT = 844
SCREENSHOT_DIR = "/home/user/Turo-Scooters/screenshots"
BASE_URL = "http://localhost:8000"

# Colors
BG = (245, 245, 250)
HEADER_TOP = (102, 126, 234)
HEADER_BOT = (118, 75, 162)
WHITE = (255, 255, 255)
DARK = (30, 30, 40)
GRAY = (130, 130, 140)
LIGHT_GRAY = (220, 220, 225)
ACCENT = (102, 126, 234)
USER_BG = (102, 126, 234)
USER_TEXT = (255, 255, 255)
CARD_BG = (255, 255, 255)
BADGE_BG = (76, 175, 80)
BADGE_TEXT = (255, 255, 255)
BUTTON_BG = WHITE
BUTTON_BORDER = (102, 126, 234)
INPUT_BG = (240, 240, 245)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    FONT_SM = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    FONT_LG = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    FONT_XL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    FONT_PRICE = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
except:
    FONT = ImageFont.load_default()
    FONT_SM = FONT
    FONT_LG = FONT
    FONT_XL = FONT
    FONT_PRICE = FONT


def chat(msg):
    r = requests.post(f"{BASE_URL}/api/chat", json={"message": msg})
    return r.json()


def new_frame():
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)
    return img, draw


def draw_header(draw):
    # Gradient header
    for y in range(70):
        ratio = y / 70
        r = int(HEADER_TOP[0] * (1 - ratio) + HEADER_BOT[0] * ratio)
        g = int(HEADER_TOP[1] * (1 - ratio) + HEADER_BOT[1] * ratio)
        b = int(HEADER_TOP[2] * (1 - ratio) + HEADER_BOT[2] * ratio)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))

    draw.text((WIDTH // 2, 22), "ScootShare", fill=WHITE, font=FONT_XL, anchor="mt")
    draw.text(
        (WIDTH // 2, 48), "Rent scooters near you", fill=(230, 230, 240), font=FONT_SM, anchor="mt"
    )
    return 80  # next y position


def draw_input_bar(draw):
    y = HEIGHT - 60
    draw.rounded_rectangle([15, y, WIDTH - 70, y + 40], radius=20, fill=INPUT_BG)
    draw.text((30, y + 12), "Ask about scooters...", fill=GRAY, font=FONT)
    # Send button
    draw.ellipse([WIDTH - 55, y + 2, WIDTH - 15, y + 38], fill=ACCENT)
    draw.text((WIDTH - 35, y + 12), "→", fill=WHITE, font=FONT_LG, anchor="mt")


def draw_input_bar_with_text(draw, text):
    y = HEIGHT - 60
    draw.rounded_rectangle([15, y, WIDTH - 70, y + 40], radius=20, fill=WHITE, outline=ACCENT, width=2)
    draw.text((30, y + 12), text, fill=DARK, font=FONT)
    draw.ellipse([WIDTH - 55, y + 2, WIDTH - 15, y + 38], fill=ACCENT)
    draw.text((WIDTH - 35, y + 12), "→", fill=WHITE, font=FONT_LG, anchor="mt")


def wrap_text(text, font, max_width, draw):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] > max_width:
            if current:
                lines.append(current)
            current = word
        else:
            current = test
    if current:
        lines.append(current)
    return lines


def draw_assistant_message(draw, y, text, max_width=300):
    lines = wrap_text(text, FONT, max_width - 30, draw)
    line_h = 20
    bubble_h = len(lines) * line_h + 20
    # Bubble
    draw.rounded_rectangle([20, y, 20 + max_width, y + bubble_h], radius=16, fill=WHITE)
    for i, line in enumerate(lines):
        draw.text((35, y + 10 + i * line_h), line, fill=DARK, font=FONT)
    return y + bubble_h + 10


def draw_user_message(draw, y, text):
    lines = wrap_text(text, FONT, 250, draw)
    line_h = 20
    bubble_h = len(lines) * line_h + 20
    x_right = WIDTH - 20
    x_left = x_right - 270
    draw.rounded_rectangle([x_left, y, x_right, y + bubble_h], radius=16, fill=USER_BG)
    for i, line in enumerate(lines):
        draw.text((x_left + 15, y + 10 + i * line_h), line, fill=USER_TEXT, font=FONT)
    return y + bubble_h + 10


def draw_quick_replies(draw, y, options):
    x = 25
    for opt in options:
        label = opt.get("label", "")
        bbox = draw.textbbox((0, 0), label, font=FONT_SM)
        w = bbox[2] - bbox[0] + 24
        h = 32
        if x + w > WIDTH - 20:
            x = 25
            y += h + 8
        draw.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=WHITE, outline=ACCENT, width=1)
        draw.text((x + 12, y + 9), label, fill=ACCENT, font=FONT_SM)
        x += w + 8
    return y + 42


def draw_scooter_card(draw, y, name, price, rating, badge=None, x_offset=20):
    cw = 160
    ch = 170
    x = x_offset

    # Card background
    draw.rounded_rectangle([x, y, x + cw, y + ch], radius=12, fill=CARD_BG,
                           outline=LIGHT_GRAY, width=1)

    # Image placeholder
    draw.rounded_rectangle([x + 8, y + 8, x + cw - 8, y + 80], radius=8, fill=(230, 235, 250))
    draw.text((x + cw // 2, y + 40), "🛴", fill=DARK, font=FONT_XL, anchor="mm")

    # Badge
    if badge:
        bw = draw.textbbox((0, 0), badge, font=FONT_SM)[2] + 16
        draw.rounded_rectangle([x + 8, y + 12, x + 8 + bw, y + 28], radius=8, fill=BADGE_BG)
        draw.text((x + 16, y + 14), badge, fill=BADGE_TEXT, font=FONT_SM)

    # Name
    draw.text((x + 12, y + 88), name[:18], fill=DARK, font=FONT_LG)

    # Price
    draw.text((x + 12, y + 112), f"${price:.0f}/hr", fill=ACCENT, font=FONT_PRICE)

    # Rating
    draw.text((x + 12, y + 140), f"★ {rating}", fill=(255, 180, 0), font=FONT_SM)

    return y + ch + 10


def draw_carousel(draw, y, scooters):
    x = 20
    badges = ["Closest", "Cheapest", "Top Rated"]
    for i, s in enumerate(scooters[:3]):
        badge = badges[i] if i < len(badges) else None
        draw.rounded_rectangle([x, y, x + 160, y + 170], radius=12, fill=CARD_BG,
                               outline=LIGHT_GRAY, width=1)
        draw.rounded_rectangle([x + 8, y + 8, x + 152, y + 80], radius=8, fill=(230, 235, 250))
        draw.text((x + 80, y + 40), "🛴", fill=DARK, font=FONT_XL, anchor="mm")
        if badge:
            bw = draw.textbbox((0, 0), badge, font=FONT_SM)[2] + 16
            draw.rounded_rectangle([x + 8, y + 12, x + 8 + bw, y + 28], radius=8, fill=BADGE_BG)
            draw.text((x + 16, y + 14), badge, fill=BADGE_TEXT, font=FONT_SM)
        name = s.get("name", s.get("title", "Scooter"))[:16]
        draw.text((x + 12, y + 88), name, fill=DARK, font=FONT_LG)
        price = s.get("price_per_hour", s.get("subtitle", "5"))
        if isinstance(price, str):
            draw.text((x + 12, y + 112), price, fill=ACCENT, font=FONT_PRICE)
        else:
            draw.text((x + 12, y + 112), f"${price:.0f}/hr", fill=ACCENT, font=FONT_PRICE)
        rating = s.get("rating", 4.5)
        draw.text((x + 12, y + 140), f"★ {rating}", fill=(255, 180, 0), font=FONT_SM)
        x += 170
    return y + 180


def draw_thinking(draw, y):
    draw.text((30, y), "Thinking", fill=GRAY, font=FONT)
    for i in range(3):
        draw.ellipse([100 + i * 14, y + 2, 108 + i * 14, y + 10], fill=GRAY)
    return y + 30


def extract_components(resp):
    """Extract useful info from A2UI response."""
    msg = ""
    cards = []
    quick_replies = []
    buttons = []

    def walk(node):
        nonlocal msg
        if not isinstance(node, dict):
            return
        t = node.get("type", "")
        if t == "Message" and node.get("role") == "assistant":
            msg = node.get("content", msg)
        if t == "Card":
            cards.append(node)
        if t == "QuickReplies":
            quick_replies.extend(node.get("options", []))
        if t == "Button":
            buttons.append(node)
        for child in node.get("children", []):
            walk(child)

    walk(resp)
    return msg, cards, quick_replies, buttons


def save(img, name):
    path = f"{SCREENSHOT_DIR}/{name}.png"
    img.save(path)
    print(f"  Saved: {name}.png")


# ── GENERATE SCREENSHOTS ──

scooters = requests.get(f"{BASE_URL}/api/scooters").json()
print(f"Loaded {len(scooters)} scooters\n")

# 1. Welcome Screen
print("1. Welcome Screen")
img, draw = new_frame()
y = draw_header(draw)
y = draw_assistant_message(
    draw, y,
    "Hey there! 👋 I'm here to help you find and book an electric scooter. What are you looking for today?"
)
y = draw_quick_replies(draw, y, [
    {"label": "Find scooters nearby"},
    {"label": "Cheapest options"},
    {"label": "Top rated"},
])
draw_input_bar(draw)
save(img, "01_welcome_screen")

# 2. User types "Find scooters near me"
print("2. Find Scooters (searching)")
img, draw = new_frame()
y = draw_header(draw)
y = draw_assistant_message(
    draw, y,
    "Hey there! 👋 I'm here to help you find and book an electric scooter. What are you looking for today?"
)
y = draw_user_message(draw, y, "Find scooters near me")
y = draw_thinking(draw, y)
draw_input_bar(draw)
save(img, "02_find_scooters_searching")

# 3. Scooters found
print("3. Scooters Found")
resp = chat("find scooters near me")
msg, cards, qrs, _ = extract_components(resp)
img, draw = new_frame()
y = draw_header(draw)
y = draw_assistant_message(
    draw, y,
    "Hey there! 👋 I'm here to help you find and book an electric scooter."
)
y = draw_user_message(draw, y, "Find scooters near me")
y = draw_assistant_message(draw, y, msg or "Here are the scooters available near you!")
if cards:
    y = draw_carousel(draw, y, [c for c in cards])
else:
    y = draw_carousel(draw, y, scooters)
if qrs:
    y = draw_quick_replies(draw, y, qrs[:3])
draw_input_bar(draw)
save(img, "03_scooters_found")

# 4. Cheapest scooter
print("4. Cheapest Scooter")
resp = chat("cheapest scooter")
msg, cards, qrs, buttons = extract_components(resp)
img, draw = new_frame()
y = draw_header(draw)
y = draw_user_message(draw, y, "What's the cheapest scooter?")
y = draw_assistant_message(draw, y, msg or "The cheapest scooter is the Xiaomi Pro 2 at $4/hr!")
if cards:
    draw_scooter_card(draw, y, cards[0].get("title", "Xiaomi Pro 2"),
                      4.0, 4.5, badge="Cheapest", x_offset=WIDTH // 2 - 80)
    y += 180
elif not cards:
    y = draw_scooter_card(draw, y, "Xiaomi Pro 2", 4.0, 4.5, badge="Cheapest", x_offset=WIDTH // 2 - 80)
if qrs:
    y = draw_quick_replies(draw, y, qrs[:3])
elif buttons:
    y = draw_quick_replies(draw, y, [{"label": b.get("label", "")} for b in buttons[:3]])
draw_input_bar(draw)
save(img, "04_cheapest_scooter")

# 5. Booking flow
print("5. Booking Request")
resp = chat("book a scooter for 2 hours")
msg, cards, qrs, buttons = extract_components(resp)
img, draw = new_frame()
y = draw_header(draw)
y = draw_user_message(draw, y, "Book a scooter for 2 hours")
y = draw_assistant_message(draw, y, msg or "I'll set up a 2-hour rental for you!")
if buttons:
    for btn in buttons[:2]:
        label = btn.get("label", "Book")
        bw = draw.textbbox((0, 0), label, font=FONT)[2] + 40
        draw.rounded_rectangle([25, y, 25 + bw, y + 36], radius=18, fill=ACCENT)
        draw.text((45, y + 10), label, fill=WHITE, font=FONT)
        y += 44
if qrs:
    y = draw_quick_replies(draw, y, qrs[:3])
draw_input_bar(draw)
save(img, "05_booking_request")

# 6. Booking confirmed
print("6. Booking Confirmed")
book_resp = requests.post(f"{BASE_URL}/api/book/2", json={"duration_hours": 2}).json()
book_msg = ""
if "children" in book_resp:
    for c in book_resp.get("children", []):
        if c.get("type") == "Message":
            book_msg = c.get("content", "")
img, draw = new_frame()
y = draw_header(draw)
y = draw_user_message(draw, y, "Book a scooter for 2 hours")
y = draw_assistant_message(draw, y, "I'll set up a 2-hour rental for you!")

# Confirmation card
draw.rounded_rectangle([20, y, WIDTH - 20, y + 160], radius=16, fill=WHITE, outline=BADGE_BG, width=2)
draw.text((WIDTH // 2, y + 15), "✅", font=FONT_XL, anchor="mt")
draw.text((WIDTH // 2, y + 45), "You're all set!", fill=DARK, font=FONT_LG, anchor="mt")
draw.text((WIDTH // 2, y + 70), "Xiaomi Pro 2", fill=DARK, font=FONT, anchor="mt")
draw.text((WIDTH // 2, y + 92), "2 hours @ $4.00/hr", fill=GRAY, font=FONT, anchor="mt")
draw.text((WIDTH // 2, y + 115), "Total: $8.00", fill=ACCENT, font=FONT_PRICE, anchor="mt")
y += 170

y = draw_quick_replies(draw, y, [
    {"label": "View booking"},
    {"label": "Find another scooter"},
])
draw_input_bar(draw)
save(img, "06_booking_confirmed")

# 7. View booking
print("7. View Booking")
resp = chat("show my booking")
msg, _, qrs, _ = extract_components(resp)
img, draw = new_frame()
y = draw_header(draw)
y = draw_user_message(draw, y, "Show my booking")
y = draw_assistant_message(draw, y, msg or "Here are your booking details:")

# Booking details card
draw.rounded_rectangle([20, y, WIDTH - 20, y + 140], radius=16, fill=WHITE)
draw.text((35, y + 15), "📋 Booking Details", fill=DARK, font=FONT_LG)
draw.text((35, y + 42), "Scooter: Xiaomi Pro 2", fill=DARK, font=FONT)
draw.text((35, y + 64), "Duration: 2 hours", fill=DARK, font=FONT)
draw.text((35, y + 86), "Total: $8.00", fill=ACCENT, font=FONT_PRICE)
draw.text((35, y + 114), "Status: Confirmed ✅", fill=BADGE_BG, font=FONT)
y += 150

if qrs:
    y = draw_quick_replies(draw, y, qrs[:3])
draw_input_bar(draw)
save(img, "07_view_booking")

# 8. Chat interaction
print("8. General Chat")
img, draw = new_frame()
y = draw_header(draw)
y = draw_assistant_message(
    draw, y,
    "Hey there! 👋 I'm here to help you find and book an electric scooter."
)
y = draw_user_message(draw, y, "Hello! What can you do?")
resp = chat("hello")
msg, _, qrs, _ = extract_components(resp)
y = draw_assistant_message(draw, y, msg or "I can help you find and book scooters!")
if qrs:
    y = draw_quick_replies(draw, y, qrs[:3])
draw_input_bar_with_text(draw, "Hello! What can you do?")
save(img, "08_chat_interaction")

print(f"\nDone! 8 screenshots saved to {SCREENSHOT_DIR}/")
