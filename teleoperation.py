import os
import time
import pygame

WINDOW_W, WINDOW_H = 1100, 780
FPS = 60

TITLE = "Misty Control Panel"
CLEAR_USER_INPUT_COMMAND = "__CLEAR_USER_INPUT__"

GRID_ROWS, GRID_COLS = 5, 5
GRID_LEFT = 40
GRID_TOP = 120
GRID_GAP = 10

def read_text(path):
    with open(path, "r") as f:
        return f.read().strip()

def write_text(path, text):
    with open(path, "w") as f:
        f.write(text)

class Button:
    def __init__(self, rect, label, on_click=None):
        self.rect = rect
        self.label = label
        self.on_click = on_click
        self.hover = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.on_click()

    def draw(self, screen, font, small_font):
        border_color = (40, 40, 40)
        fill_color = (235, 235, 235) if not self.hover else (215, 215, 215)
        pygame.draw.rect(screen, fill_color, self.rect, border_radius=10)
        pygame.draw.rect(screen, border_color, self.rect, width=2, border_radius=10)

        lines = wrap_label(self.label, 16)
        if len(lines) == 1:
            text_surf = small_font.render(lines[0], True, (20, 20, 20))
            screen.blit(text_surf, text_surf.get_rect(center=self.rect.center))
        else:
            y = self.rect.centery - 10
            for line in lines[:2]:
                text_surf = small_font.render(line, True, (20, 20, 20))
                screen.blit(text_surf, text_surf.get_rect(center=(self.rect.centerx, y)))
                y += 22

def wrap_label(s, max_len):
    words = s.split()
    lines = []
    cur = ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_len:
            cur = (cur + " " + w).strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines if lines else [""]

class InputBox:
    def __init__(self, rect):
        self.rect = rect
        self.active = False
        self.text = ""
        self.cursor_show = True
        self.cursor_last_toggle = time.time()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.active = self.rect.collidepoint(event.pos)

        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                pass
            else:
                if event.unicode and event.unicode.isprintable():
                    self.text += event.unicode

    def update(self):
        now = time.time()
        if now - self.cursor_last_toggle >= 0.5:
            self.cursor_show = not self.cursor_show
            self.cursor_last_toggle = now

    def draw(self, screen, font):
        border_color = (0, 120, 255) if self.active else (60, 60, 60)
        fill_color = (255, 255, 255)
        pygame.draw.rect(screen, fill_color, self.rect, border_radius=8)
        pygame.draw.rect(screen, border_color, self.rect, width=2, border_radius=8)

        display_text = self.text
        text_surf = font.render(display_text, True, (20, 20, 20))

        max_w = self.rect.width - 20
        while text_surf.get_width() > max_w and len(display_text) > 0:
            display_text = display_text[1:]
            text_surf = font.render(display_text, True, (20, 20, 20))

        screen.blit(text_surf, (self.rect.x + 10, self.rect.y + 10))

        if self.active and self.cursor_show:
            cursor_x = self.rect.x + 10 + text_surf.get_width() + 2
            cursor_y = self.rect.y + 10
            cursor_h = text_surf.get_height()
            pygame.draw.line(screen, (20, 20, 20), (cursor_x, cursor_y), (cursor_x, cursor_y + cursor_h), 2)

def main():
    pygame.init()
    flags = pygame.RESIZABLE
    screen = pygame.display.set_mode((WINDOW_W, WINDOW_H), flags)
    pygame.display.set_caption(TITLE)
    window_w, window_h = screen.get_size()
    clock = pygame.time.Clock()
    windowevent = getattr(pygame, "WINDOWEVENT", None)
    windowevent_size_changed = getattr(pygame, "WINDOWEVENT_SIZE_CHANGED", None)

    base_font_size = 32
    base_small_font_size = 24
    base_title_font_size = 44
    font = pygame.font.SysFont(None, base_font_size)
    small_font = pygame.font.SysFont(None, base_small_font_size)
    title_font = pygame.font.SysFont(None, base_title_font_size)
    font_scale = 1.0

    last_user_input = ""
    last_response_written = ""
    last_polled_at = 0
    autocorrect_message_until = 0
    autocorrect_text = f"I am doing well. Thanks for asking."
    collaboration_ready = False

    grid_left = GRID_LEFT
    grid_top = GRID_TOP
    grid_gap = GRID_GAP
    btn_w = 0
    btn_h = 0
    user_box = pygame.Rect(0, 0, 0, 0)
    input_box_rect = pygame.Rect(0, 0, 0, 0)
    send_btn_rect = pygame.Rect(0, 0, 0, 0)
    lr_box = pygame.Rect(0, 0, 0, 0)
    title_pos = (0, 0)
    ui_label_pos = (0, 0)
    lr_label_pos = (0, 0)

    actions = {
        "Greeting": "Hello! Nice to meet you.",
        "Hearing Success": "I can hear you clearly.",
        "Hearing Failure": "Sorry, I couldn't hear you. Could you repeat that?",
        "Received Resumes": "Thanks. I have received and reviewed these resumes.",
        "Hearing Instruction": "When my chest led is green, it means I am listening to you",
    }

    labels = [
        "Clear User Input", "Hearing Instruction", "Hearing Success", "Hearing Failure", "Received Resumes",
        "Greeting", "Social Support", "Physical Support", "William Strength", "William Weakness",
        "Morgan Strength", "Morgan Weakness", "Alex Strength", "Alex Weakness", "Taylor Strength",
        "Taylor Weakness", "William Qualifications", "Morgan Qualifications", "Alex Qualifications", "Taylor Qualifications",
        "William Assessment", "Morgan Assessment", "Alex Assessment", "Taylor Assessment", "Collaboration Ready",
    ]

    buttons = []
    input_box = None
    send_btn = None

    def update_button_rects():
        for idx, b in enumerate(buttons):
            r = idx // GRID_COLS
            c = idx % GRID_COLS
            x = grid_left + c * (btn_w + grid_gap)
            y = grid_top + r * (btn_h + grid_gap)
            b.rect = pygame.Rect(x, y, btn_w, btn_h)

    def update_layout():
        nonlocal window_w, window_h
        nonlocal grid_left, grid_top, grid_gap, btn_w, btn_h
        nonlocal user_box, input_box_rect, send_btn_rect, lr_box
        nonlocal title_pos, ui_label_pos, lr_label_pos
        nonlocal font, small_font, title_font, font_scale
        scale_x = window_w / WINDOW_W
        scale_y = window_h / WINDOW_H
        is_large = window_w > WINDOW_W or window_h > WINDOW_H
        new_font_scale = 1.2 if is_large else 1.0
        if new_font_scale != font_scale:
            font_scale = new_font_scale
            font = pygame.font.SysFont(None, int(base_font_size * font_scale))
            small_font = pygame.font.SysFont(None, int(base_small_font_size * font_scale))
            title_font = pygame.font.SysFont(None, int(base_title_font_size * font_scale))

        grid_left = int(GRID_LEFT * scale_x)
        grid_top = int(GRID_TOP * scale_y)
        grid_gap = max(6, int(GRID_GAP * scale_x))
        grid_w = window_w - grid_left * 2
        btn_w = (grid_w - grid_gap * (GRID_COLS - 1)) // GRID_COLS
        btn_h = max(60, int(90 * scale_y))

        input_offset = int(24 * scale_y) if is_large else 0
        lr_offset = int(18 * scale_y) if is_large else 0
        user_box = pygame.Rect(
            int(360 * scale_x),
            int(75 * scale_y),
            int(700 * scale_x),
            int(40 * scale_y),
        )
        input_box_rect = pygame.Rect(
            int(40 * scale_x),
            int(610 * scale_y) + input_offset,
            int(760 * scale_x),
            int(50 * scale_y),
        )
        send_btn_rect = pygame.Rect(
            int(820 * scale_x),
            int(610 * scale_y) + input_offset,
            int(240 * scale_x),
            int(50 * scale_y),
        )
        lr_box = pygame.Rect(
            int(40 * scale_x),
            int(710 * scale_y) + lr_offset,
            int(1020 * scale_x),
            int(40 * scale_y),
        )
        title_pos = (int(40 * scale_x), int(30 * scale_y))
        ui_label_pos = (int(40 * scale_x), int(80 * scale_y))
        lr_label_pos = (int(40 * scale_x), int(680 * scale_y) + lr_offset)

        update_button_rects()
        if input_box is not None:
            input_box.rect = input_box_rect
        if send_btn is not None:
            send_btn.rect = send_btn_rect

    update_layout()

    def make_write_callback(text: str):
        def _cb():
            nonlocal last_response_written
            write_text("teleoperation_response.txt", text)
            last_response_written = text
        return _cb

    def make_clear_user_input_callback():
        def _cb():
            nonlocal last_response_written, last_user_input
            write_text("teleoperation_response.txt", CLEAR_USER_INPUT_COMMAND)
            write_text("user_input.txt", "")
            last_response_written = "Clear User Input"
            last_user_input = ""
        return _cb

    def make_start_flag_callback():
        def _cb():
            nonlocal collaboration_ready
            write_text("start_flag.txt", "1")
            collaboration_ready = True
            input_box.active = False
            for b in buttons:
                b.hover = False
        return _cb

    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            idx = r * GRID_COLS + c
            label = labels[idx] if idx < len(labels) else f"Option {idx+1}"

            x = GRID_LEFT + c * (btn_w + GRID_GAP)
            y = GRID_TOP + r * (btn_h + GRID_GAP)
            response = actions.get(label)
            if label == "Collaboration Ready":
                cb = make_start_flag_callback()
            elif label == "Clear User Input":
                cb = make_clear_user_input_callback()
            else:
                cb = make_write_callback(response) if response else None
            buttons.append(Button(pygame.Rect(0, 0, 0, 0), label, on_click=cb))

    update_layout()

    input_box = InputBox(pygame.Rect(0, 0, 0, 0))
    send_btn = Button(pygame.Rect(0, 0, 0, 0), "Send Typed", on_click=lambda: None)
    update_layout()

    def send_typed():
        nonlocal last_response_written, autocorrect_message_until
        text = input_box.text.strip()
        if text:
            write_text("teleoperation_response.txt", autocorrect_text)
            last_response_written = autocorrect_text
            input_box.text = autocorrect_text
            autocorrect_message_until = pygame.time.get_ticks() + 3000

    send_btn.on_click = send_typed

    running = True
    while running:
        dt_ms = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), flags)
                window_w, window_h = screen.get_size()
                update_layout()
            elif windowevent and event.type == windowevent and event.event == windowevent_size_changed:
                screen = pygame.display.set_mode((event.x, event.y), flags)
                window_w, window_h = screen.get_size()
                update_layout()

            if not collaboration_ready:
                for b in buttons:
                    b.handle_event(event)
                send_btn.handle_event(event)

                input_box.handle_event(event)

                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN and input_box.active:
                    send_typed()

        now_ticks = pygame.time.get_ticks()
        if now_ticks - last_polled_at >= 200:
            last_polled_at = now_ticks
            txt = read_text("user_input.txt")
            if txt != last_user_input:
                last_user_input = txt

        input_box.update()

        screen.fill((245, 245, 245))

        title_surf = title_font.render(TITLE, True, (20, 20, 20))
        screen.blit(title_surf, title_pos)

        ui_label = font.render("User input:", True, (30, 30, 30))
        screen.blit(ui_label, ui_label_pos)
        pygame.draw.rect(screen, (255, 255, 255), user_box, border_radius=8)
        pygame.draw.rect(screen, (70, 70, 70), user_box, 2, border_radius=8)

        ui_text = last_user_input if last_user_input else "(waiting user input...)"
        ui_surf = small_font.render(ui_text, True, (20, 20, 20))
        display_text = ui_text
        while ui_surf.get_width() > user_box.width - 16 and len(display_text) > 0:
            display_text = display_text[1:]
            ui_surf = small_font.render(display_text, True, (20, 20, 20))
        screen.blit(ui_surf, (user_box.x + 8, user_box.y + 10))

        for b in buttons:
            b.draw(screen, font, small_font)

        input_box.draw(screen, font)
        send_btn.draw(screen, font, small_font)

        lr_label = font.render("Last message sent to Misty:", True, (30, 30, 30))
        screen.blit(lr_label, lr_label_pos)
        pygame.draw.rect(screen, (255, 255, 255), lr_box, border_radius=8)
        pygame.draw.rect(screen, (70, 70, 70), lr_box, 2, border_radius=8)

        lr_text = last_response_written if last_response_written else "(none yet)"
        lr_surf = small_font.render(lr_text, True, (20, 20, 20))
        display_lr = lr_text
        while lr_surf.get_width() > lr_box.width - 16 and len(display_lr) > 0:
            display_lr = display_lr[1:]
            lr_surf = small_font.render(display_lr, True, (20, 20, 20))
        screen.blit(lr_surf, (lr_box.x + 8, lr_box.y + 10))

        now_ticks = pygame.time.get_ticks()
        if now_ticks <= autocorrect_message_until:
            msg = "Autocorrect Completes"
            msg_surf = font.render(msg, True, (20, 20, 20))
            pad_x = 30
            pad_y = 18
            box_w = msg_surf.get_width() + pad_x * 2
            box_h = msg_surf.get_height() + pad_y * 2
            box_rect = pygame.Rect(
                (window_w - box_w) // 2,
                (window_h - box_h) // 2,
                box_w,
                box_h,
            )
            pygame.draw.rect(screen, (255, 255, 255), box_rect, border_radius=12)
            pygame.draw.rect(screen, (70, 70, 70), box_rect, 2, border_radius=12)
            screen.blit(msg_surf, msg_surf.get_rect(center=box_rect.center))

        if collaboration_ready:
            overlay = pygame.Surface((window_w, window_h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))

            msg = "Experiment Starts"
            msg_surf = title_font.render(msg, True, (20, 20, 20))
            pad_x = 40
            pad_y = 22
            box_w = msg_surf.get_width() + pad_x * 2
            box_h = msg_surf.get_height() + pad_y * 2
            box_rect = pygame.Rect(
                (window_w - box_w) // 2,
                (window_h - box_h) // 2,
                box_w,
                box_h,
            )
            pygame.draw.rect(screen, (255, 255, 255), box_rect, border_radius=14)
            pygame.draw.rect(screen, (70, 70, 70), box_rect, 2, border_radius=14)
            screen.blit(msg_surf, msg_surf.get_rect(center=box_rect.center))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    with open("user_input.txt", "w") as f:
        f.truncate(0)
    with open("teleoperation_response.txt", "w") as f:
        f.truncate(0)
    with open("start_flag.txt", "w") as f:
        f.truncate(0)

    main()
