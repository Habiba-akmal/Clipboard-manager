import io, hashlib, struct, threading, time
from collections import deque

import pyperclip, keyboard, win32clipboard
from PIL import ImageGrab, Image

limit = int(input("Kitni copies save karni hain? "))
items = deque(maxlen=limit)   # har item: (type, data, key)
running = True

def set_image(img):
    out = io.BytesIO()
    img.convert("RGB").save(out, "BMP")
    data = out.getvalue()[14:]
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
    win32clipboard.CloseClipboard()

def set_files(paths):
    data = struct.pack("IiiII", 20, 0, 0, 0, 1)
    data += ("\0".join(paths) + "\0\0").encode("utf-16le")
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32clipboard.CF_HDROP, data)
    win32clipboard.CloseClipboard()

def read_clipboard():
    content = ImageGrab.grabclipboard()
    if isinstance(content, Image.Image):
        key = hashlib.md5(content.tobytes()).hexdigest()
        return ("image", content, key)
    if isinstance(content, list) and content:
        return ("files", list(content), "|".join(content))
    text = pyperclip.paste()
    if text:
        return ("text", text, text)
    return None

def watch():
    # Start par jo cheez pehle se clipboard mein hai, usay save nahi karna
    try:
        first = read_clipboard()
        last_key = first[2] if first else None
        if first:
            print("Purani clipboard cheez nazar andaz ki gayi.")
    except Exception as e:
        last_key = None
        print("Shuru mein clipboard parhne mein masla:", e)

    while running:
        try:
            got = read_clipboard()
            if got and got[2] != last_key:
                last_key = got[2]
                if all(i[2] != got[2] for i in items):
                    items.append(got)
                    print(f"Save hua: {got[0]} ({len(items)}/{limit})")
        except Exception as e:
            print("Clipboard error:", e)
        time.sleep(0.5)

def paste_item(n):
    if n > len(items):
        print(f"Slot {n} khali hai.")
        return
    kind, data, _ = items[n - 1]
    try:
        if kind == "text":
            pyperclip.copy(data)
        elif kind == "image":
            set_image(data)
        else:
            set_files(data)
        keyboard.release("ctrl+alt")
        keyboard.send("ctrl+v")
    except Exception as e:
        print("Paste nahi hua:", e)

threading.Thread(target=watch, daemon=True).start()

slots = min(limit, 9)   # Ctrl+Alt+ke saath sirf 1 se 9 tak number chal sakte hain

for n in range(1, slots + 1):
    keyboard.add_hotkey(f"ctrl+alt+{n}", paste_item, args=(n,))

print("Tool chal raha hai.")
print(f"Paste: Ctrl+Alt+1 se {slots} tak. Band karne ke liye: Ctrl+Alt+Q")
if limit > 9:
    print("Note: 9 se zyada slots ke liye hotkey nahi hai, wo Queue Mode mein use honge.")

keyboard.wait("ctrl+alt+q")
running = False
print("Tool band ho gaya.")


