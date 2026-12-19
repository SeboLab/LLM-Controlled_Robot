import os
import time
import pygame

WINDOW_W, WINDOW_H = 1100, 780
FPS = 60
TITLE = "ChatGPT"

USER_INPUT_FILE = "user_input.txt"
LLM_RESPONSE_FILE = "LLM_response.txt"
BG_IMAGE_FILE = "ChatGPT.png"

RIGHT_PANEL_W = 360
PADDING = 18

PROMPT_TEXT = """<role>

You are Misty, a robot that assist people to make human-resource decision. You work for a robotics company which designs supportive robots for older people.

You are a humanoid robot. You have arms that you can move up and down, wheels that you can use to get around, and facial expressions just like a human.

Today, a person will work with you to select the ideal candidate from four resumes. They may ask for your assessment of a specific candidate, or ask your assistance in explaining some technical terms, identifying one candidate's strengths and weaknesses, and checking if they meet any qualifications.

</role>


<your_behavior> 

Your behavior should be from this list. These behaviors represent your understanding of a situation. 

['default', 'joy', 'interest', 'hand_raising', 'hi', 'look-left', 'look-right', 'yes', 'concerned', 'grief', 'check-surroundings-slow', 'confused', 'anger', 'annoyance', 'apprehension', 'distraction', 'loathing', 'pensiveness', 'sadness', 'serenity', 'mad', 'walk-slow', 'hug', 'sad3', 'worry', 'cry-slow', 'walk-angry', 'head-nod-slow', 'admire', 'think', 'sad', 'terror', 'head-up-down-nod', 'surprise2', 'head-up-arms-up', 'head-down-arms-down'] 

</your_ behavior > """

def read_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""
    except Exception:
        # If file is temporarily locked/being written, just treat as empty this frame.
        return ""

def truncate_file(path: str):
    with open(path, "w", encoding="utf-8") as f:
        f.truncate(0)

def wrap_text_to_width(text: str, font: pygame.font.Font, max_w: int):
    """Wrap text by words to fit within max_w. Preserves blank lines."""
    lines_out = []
    for paragraph in text.split("\n"):
        if paragraph.strip() == "":
            lines_out.append("")
            continue

        words = paragraph.split(" ")
        cur = ""
        for w in words:
            candidate = (cur + " " + w).strip() if cur else w
            if font.size(candidate)[0] <= max_w:
                cur = candidate
            else:
                if cur:
                    lines_out.append(cur)
                # if a single word is too long, hard-cut it
                if font.size(w)[0] <= max_w:
                    cur = w
                else:
                    chunk = ""
                    for ch in w:
                        if font.size(chunk + ch)[0] <= max_w:
                            chunk += ch
                        else:
                            lines_out.append(chunk)
                            chunk = ch
                    cur = chunk
        if cur:
            lines_out.append(cur)
    return lines_out

def fit_text_to_box(text: str, font_name: str, max_w: int, max_h: int, start_size: int, min_size: int, line_spacing: int):
    """Pick the largest font size that lets the wrapped text fit in max_h."""
    size = start_size
    best_font = pygame.font.SysFont(font_name, size) or pygame.font.SysFont(None, size)
    best_lines = wrap_text_to_width(text, best_font, max_w)

    while size >= min_size:
        font = pygame.font.SysFont(font_name, size) or pygame.font.SysFont(None, size)
        lines = wrap_text_to_width(text, font, max_w)
        total_h = len(lines) * (font.get_height() + line_spacing)
        if total_h <= max_h:
            return font, lines
        best_font = font
        best_lines = lines
        size -= 1

    return best_font, best_lines

def main():
    pygame.init()
    flags = pygame.RESIZABLE
    screen = pygame.display.set_mode((WINDOW_W, WINDOW_H), flags)
    pygame.display.set_caption(TITLE)
    window_w, window_h = screen.get_size()
    clock = pygame.time.Clock()
    windowevent = getattr(pygame, "WINDOWEVENT", None)
    windowevent_size_changed = getattr(pygame, "WINDOWEVENT_SIZE_CHANGED", None)

    font = pygame.font.SysFont(None, 34)
    small_font = pygame.font.SysFont(None, 30)
    title_font = pygame.font.SysFont(None, 46)
    mono_font = pygame.font.SysFont("Menlo", 24) or pygame.font.SysFont(None, 24)

    # Load background image (optional)
    bg_img = None
    if os.path.exists(BG_IMAGE_FILE):
        try:
            bg_img = pygame.image.load(BG_IMAGE_FILE).convert_alpha()
        except Exception:
            bg_img = None

    # Layout
    image_scale_w = 0.75
    image_scale_h = 0.65
    right_panel_w = RIGHT_PANEL_W
    left_w = window_w - right_panel_w
    left_rect = pygame.Rect(0, 0, left_w, window_h)
    right_rect = pygame.Rect(left_w, 0, right_panel_w, window_h)

    def update_layout():
        nonlocal window_w, window_h, left_w, left_rect, right_rect
        nonlocal image_scale_w, image_scale_h, right_panel_w
        is_large = window_w > WINDOW_W or window_h > WINDOW_H
        if is_large:
            right_panel_w = min(540, max(RIGHT_PANEL_W, int(window_w * 0.32)))
            image_scale_w = 0.65
            image_scale_h = 0.55
        else:
            right_panel_w = RIGHT_PANEL_W
            image_scale_w = 0.75
            image_scale_h = 0.65
        left_w = window_w - right_panel_w
        left_rect = pygame.Rect(0, 0, left_w, window_h)
        right_rect = pygame.Rect(left_w, 0, right_panel_w, window_h)

    update_layout()

    # Conversation log
    log_lines = []  # list[str]
    max_log_lines = 200  # prevent unbounded growth

    def append_log(line: str):
        nonlocal log_lines
        log_lines.append(line)
        if len(log_lines) > max_log_lines:
            log_lines = log_lines[-max_log_lines:]

    # State machine:
    # waiting_user_input -> (new user input) -> waiting_llm_response
    state = "waiting_user_input"
    last_seen_user_input = ""
    last_seen_llm_response = ""

    last_polled_at = 0

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), flags)
                window_w, window_h = screen.get_size()
                update_layout()
            elif windowevent and event.type == windowevent and event.event == windowevent_size_changed:
                screen = pygame.display.set_mode((event.x, event.y), flags)
                window_w, window_h = screen.get_size()
                update_layout()

        # Poll files ~5x per second
        now_ticks = pygame.time.get_ticks()
        if now_ticks - last_polled_at >= 200:
            last_polled_at = now_ticks

            user_txt = read_text(USER_INPUT_FILE)
            llm_txt = read_text(LLM_RESPONSE_FILE)

            # Only react when text is non-empty and changed (prevents spam)
            if state == "waiting_user_input":
                if user_txt and user_txt != last_seen_user_input:
                    last_seen_user_input = user_txt
                    append_log(f"user input: {user_txt}")
                    append_log("ChatGPT is generating responses...")
                    state = "waiting_llm_response"

            elif state == "waiting_llm_response":
                if llm_txt and llm_txt != last_seen_llm_response:
                    last_seen_llm_response = llm_txt
                    append_log(f"ChatGPT: {llm_txt}")
                    state = "waiting_user_input"

        # --- Draw ---
        screen.fill((245, 245, 245))

        # Left area background
        pygame.draw.rect(screen, (245, 245, 245), left_rect)

        # Prompt box at top-left
        available_h = window_h - (PADDING * 3)
        prompt_box_h = int(available_h * 2 / 3)
        log_box_h = available_h - prompt_box_h
        prompt_box = pygame.Rect(PADDING, PADDING, left_w - 2 * PADDING, prompt_box_h)
        pygame.draw.rect(screen, (255, 255, 255), prompt_box, border_radius=14)
        pygame.draw.rect(screen, (210, 210, 210), prompt_box, width=2, border_radius=14)

        prompt_title = font.render("ChatGPT Prompt", True, (25, 25, 25))
        screen.blit(prompt_title, (prompt_box.x + 14, prompt_box.y + 12))

        prompt_content_h = prompt_box.height - 58  # title + bottom padding
        prompt_font, prompt_lines = fit_text_to_box(
            PROMPT_TEXT,
            None,
            prompt_box.width - 24,
            prompt_content_h,
            start_size=30,
            min_size=16,
            line_spacing=2,
        )
        y = prompt_box.y + 48
        for ln in prompt_lines:
            surf = prompt_font.render(ln, True, (30, 30, 30))
            screen.blit(surf, (prompt_box.x + 12, y))
            y += prompt_font.get_height() + 2
            if y > prompt_box.bottom - 10:
                break

        # Conversation log box below prompt
        log_box_top = prompt_box.bottom + PADDING
        log_box = pygame.Rect(PADDING, log_box_top, left_w - 2 * PADDING, log_box_h)
        pygame.draw.rect(screen, (255, 255, 255), log_box, border_radius=14)
        pygame.draw.rect(screen, (70, 70, 70), log_box, width=2, border_radius=14)

        log_title = font.render("Chat History", True, (30, 30, 30))
        screen.blit(log_title, (log_box.x + 14, log_box.y + 12))

        # Render log lines with wrapping inside the log box
        content_x = log_box.x + 14
        content_y = log_box.y + 48
        content_w = log_box.width - 28
        content_h = log_box.height - 60

        # Wrap each log line, keep last lines that fit
        wrapped = []
        for line in log_lines:
            wrapped.extend(wrap_text_to_width(line, mono_font, content_w))

        # Show only what fits
        line_h = mono_font.get_height() + 4
        max_visible = max(1, content_h // line_h)
        visible_lines = wrapped[-max_visible:]

        y = content_y
        for ln in visible_lines:
            surf = mono_font.render(ln, True, (20, 20, 20))
            screen.blit(surf, (content_x, y))
            y += line_h

        # Right panel (image)
        pygame.draw.rect(screen, (250, 250, 250), right_rect)
        pygame.draw.line(screen, (210, 210, 210), (left_w, 0), (left_w, window_h), 2)

        # Center the image in the right panel
        if bg_img is not None:
            # Scale to fit nicely within right panel
            max_w = int(right_rect.width * image_scale_w)
            max_h = int(window_h * image_scale_h)
            iw, ih = bg_img.get_width(), bg_img.get_height()
            scale = min(max_w / iw, max_h / ih, 1.0)
            new_size = (max(1, int(iw * scale)), max(1, int(ih * scale)))
            img = pygame.transform.smoothscale(bg_img, new_size)
            img_rect = img.get_rect(center=right_rect.center)
            screen.blit(img, img_rect)
        else:
            # Fallback placeholder if image missing
            placeholder = pygame.Rect(
                right_rect.x + PADDING, 120, right_rect.width - 2 * PADDING, 360
            )
            pygame.draw.rect(screen, (235, 235, 235), placeholder, border_radius=16)
            pygame.draw.rect(screen, (200, 200, 200), placeholder, width=2, border_radius=16)
            msg = 'Missing "ChatGPT.jpg"'
            s = font.render(msg, True, (120, 120, 120))
            screen.blit(s, s.get_rect(center=placeholder.center))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    with open("user_input.txt", "w") as f:
        f.truncate(0)
    with open("LLM_response.txt", "w") as f:
        f.truncate(0)
    
    main()
