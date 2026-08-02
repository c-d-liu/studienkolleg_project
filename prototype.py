# this script demonstrates the logic of the music game, with a pixel-retro pygame GUI
import os
import random
import time
import pygame

# --- RETRO PALETTE (based on the classic DawnBringer 16 pixel-art palette) ---
BLACK       = (20, 12, 28)
PANEL_BG    = (48, 52, 109)
GREY        = (78, 74, 79)
DARK_GREEN  = (52, 101, 36)
RED         = (208, 70, 72)
BLUE        = (89, 125, 206)
ORANGE      = (210, 125, 44)
LIGHT_GREY  = (133, 149, 161)
GREEN       = (109, 170, 44)
CYAN        = (109, 194, 202)
WHITE       = (222, 238, 214)

BG = BLACK
TEXT = WHITE
TEXT_DIM = LIGHT_GREY

_FONT_CACHE = {}

def get_font(size):
    if size not in _FONT_CACHE:
        try:
            _FONT_CACHE[size] = pygame.font.SysFont("consolas", size, bold=True)
        except Exception:
            _FONT_CACHE[size] = pygame.font.Font(None, size)
    return _FONT_CACHE[size]

def pixel_text(surface, text, x, y, color=WHITE, size=11, scale=2, shadow_color=None):
    # AA stays on so letterforms stay legible; the nearest-neighbour scale still gives a chunky retro edge
    font = get_font(size)
    surf = font.render(text, True, color)
    if scale != 1:
        surf = pygame.transform.scale(surf, (surf.get_width() * scale, surf.get_height() * scale))
    if shadow_color:
        shadow = font.render(text, True, shadow_color)
        if scale != 1:
            shadow = pygame.transform.scale(shadow, (shadow.get_width() * scale, shadow.get_height() * scale))
        surface.blit(shadow, (x + scale, y + scale))
    surface.blit(surf, (x, y))
    return surf.get_rect(topleft=(x, y))

def text_size(text, size=11, scale=2):
    w, h = get_font(size).size(text)
    return w * scale, h * scale

def draw_panel(surface, rect, bg=PANEL_BG, border=LIGHT_GREY, border_w=3):
    pygame.draw.rect(surface, bg, rect)
    pygame.draw.rect(surface, border, rect, border_w)

def draw_button(surface, rect, label, base_color, mouse_pos, size=10, scale=2, enabled=True):
    hovered = enabled and rect.collidepoint(mouse_pos)
    if not enabled:
        bg = GREY
    else:
        bg = tuple(min(c + 40, 255) for c in base_color) if hovered else base_color
    pygame.draw.rect(surface, bg, rect)
    pygame.draw.rect(surface, BLACK, rect, 2)
    text_color = BLACK if enabled else TEXT_DIM
    tw, th = text_size(label, size, scale)
    pixel_text(surface, label, rect.x + (rect.w - tw) // 2, rect.y + (rect.h - th) // 2, text_color, size, scale)
    return hovered

def draw_prob_bar(surface, x, y, w, h, p, fill=CYAN, empty=GREY):
    pygame.draw.rect(surface, empty, (x, y, w, h))
    pygame.draw.rect(surface, fill, (x, y, int(w * p), h))
    pygame.draw.rect(surface, BLACK, (x, y, w, h), 2)

def layout_cards(rect, count, gap=6, header_h=34, pad_bottom=10, min_h=26, max_h=84):
    if count == 0:
        return [], 0
    avail_h = rect.h - header_h - pad_bottom
    card_h = max(min_h, min(max_h, (avail_h - (count - 1) * gap) / count))
    rects = []
    y = rect.y + header_h
    for _ in range(count):
        if y + card_h > rect.bottom - pad_bottom:
            break
        rects.append(pygame.Rect(rect.x + 10, int(y), rect.w - 20, int(card_h)))
        y += card_h + gap
    return rects, count - len(rects)


class CHAR:
    def __init__(self, name: str, instr1: str, instr2: str, p: float):
        self.name = name
        self.instr1 = instr1
        self.instr2 = instr2
        self.p = p

    def __str__(self):
        return f"{self.name} (Plays: {self.instr1} or {self.instr2} | Prob of {self.instr1}: {self.p:.2f})"

    def play_instrument(self, on_before_play=None, on_frame=None, quit_flag=None):
        instrument = self.instr1 if random.random() < self.p else self.instr2
        if on_before_play:
            on_before_play(self, instrument)
        return play(instrument, on_frame=on_frame, quit_flag=quit_flag)


def play(instrument: str, on_frame=None, quit_flag=None):
    try:
        filenames = os.listdir('samples')
        matching_file = next((f for f in filenames if f.startswith(instrument) and f.endswith('.wav')), None)

        if matching_file:
            sound = pygame.mixer.Sound(f"samples/{matching_file}")
            sound.play()  # .play() finds a free channel so sounds can overlap

            # Wait 500ms while still listening for the Spacebar / window events / redrawing the GUI
            start_time = time.time()
            while time.time() - start_time < 0.5:
                for event in pygame.event.get():
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                        pygame.mixer.stop()
                        return False
                    elif event.type == pygame.QUIT:
                        pygame.mixer.stop()
                        if quit_flag is not None:
                            quit_flag[0] = True
                        return False

                if on_frame:
                    on_frame()
                time.sleep(0.01)

    except (FileNotFoundError, pygame.error):
        pass

    return True  # 500ms have passed! Keep looping!


def load_instruments_from_folder(folder: str):
    filenames = os.listdir(folder)
    instruments = [f.split('_')[0] for f in filenames if f.endswith('.wav')]
    return list(set(instruments))


def load_names(filepath: str):
    names = []
    with open(filepath, 'r') as f:
        for line in f:
            name = line.strip()
            if name:
                names.append(name)
    return names


def generate_random_name(names: list):
    n1 = random.choice(names)
    n2 = random.choice(names).capitalize()
    return f"{n1 + n2}"


class STAGE:
    def __init__(self, characters: list):
        self.characters = characters
        self.ready = False

    def add_character(self, char: CHAR):
        self.characters.append(char)

    def remove_character(self, index: int):
        if 0 <= index < len(self.characters):
            self.characters.pop(index)

    def start(self, on_before_play=None, on_frame=None, quit_flag=None):
        pygame.event.clear()
        keep_playing = True
        while keep_playing:
            for i, char in enumerate(self.characters):
                def before(c, instr, i=i):
                    if on_before_play:
                        on_before_play(i, c, instr)
                keep_playing = char.play_instrument(on_before_play=before, on_frame=on_frame, quit_flag=quit_flag)
                if not keep_playing:
                    break


class Game:
    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass

        self.W, self.H = 1000, 640
        self.screen = pygame.display.set_mode((self.W, self.H))
        pygame.display.set_caption("JAM SESSION")
        self.clock = pygame.time.Clock()
        self.running = True
        self.quit_flag = [False]
        self.now_playing = None  # (index, char, instrument)

        instruments = load_instruments_from_folder('samples')
        words = load_names('words.txt')
        self.characters = []
        for _ in range(5):
            instr1 = random.choice(instruments)
            instr2 = random.choice(instruments)
            p = random.uniform(0.1, 0.9)
            self.characters.append(CHAR(generate_random_name(words), instr1, instr2, p))
        self.stage = STAGE([])

    def run(self):
        while self.running:
            action = self.run_backstage()
            if not self.running:
                break
            if action == 'rehearse':
                self.run_perform()
            elif action == 'ready':
                self.stage.ready = True
                self.run_perform()
                if self.running:
                    self.run_gameover()
                self.running = False
        pygame.quit()

    def run_backstage(self):
        roster_rect = pygame.Rect(30, 110, 430, 460)
        stage_rect = pygame.Rect(540, 110, 430, 460)

        while self.running:
            mouse_pos = pygame.mouse.get_pos()
            clicked = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return None
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False
                    return None
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    clicked = True

            self.screen.fill(BG)
            pixel_text(self.screen, "JAM SESSION", 30, 15, TEXT, size=16, scale=3, shadow_color=BLACK)
            pixel_text(self.screen, "BACKSTAGE", 30, 65, TEXT_DIM, size=10, scale=2)

            draw_panel(self.screen, roster_rect)
            draw_panel(self.screen, stage_rect)
            pixel_text(self.screen, "ROSTER", roster_rect.x + 8, roster_rect.y + 6, TEXT, size=10, scale=2)
            pixel_text(self.screen, "ON STAGE", stage_rect.x + 8, stage_rect.y + 6, TEXT, size=10, scale=2)

            # roster cards
            rects, _ = layout_cards(roster_rect, len(self.characters))
            for i, (char, card) in enumerate(zip(self.characters, rects)):
                pygame.draw.rect(self.screen, BLACK, card)
                pygame.draw.rect(self.screen, LIGHT_GREY, card, 2)
                pixel_text(self.screen, f"A{i+1} {char.name}"[:26], card.x + 8, card.y + 6, TEXT, size=10, scale=2)
                pixel_text(self.screen, f"{char.instr1[:11]}/{char.instr2[:11]}", card.x + 8, card.y + 30, TEXT_DIM, size=9, scale=2)
                bar_y = min(card.y + card.h - 20, card.bottom - 20)
                draw_prob_bar(self.screen, card.x + 8, bar_y, 150, 12, char.p)
                pixel_text(self.screen, f"{int(char.p*100)}%", card.x + 166, bar_y - 4, TEXT_DIM, size=9, scale=2)

                add_btn = pygame.Rect(card.right - 158, card.y + 8, 72, 26)
                prev_btn = pygame.Rect(card.right - 80, card.y + 8, 72, 26)
                draw_button(self.screen, add_btn, "ADD", CYAN, mouse_pos, size=9, scale=2)
                draw_button(self.screen, prev_btn, "PLAY", ORANGE, mouse_pos, size=9, scale=2)

                if clicked and add_btn.collidepoint(mouse_pos):
                    self.stage.add_character(char)
                elif clicked and prev_btn.collidepoint(mouse_pos):
                    char.play_instrument(quit_flag=self.quit_flag)
                    if self.quit_flag[0]:
                        self.running = False
                        return None

            # stage cards
            if not self.stage.characters:
                pixel_text(self.screen, "EMPTY - ADD SOMEONE!", stage_rect.x + 10, stage_rect.y + 40, TEXT_DIM, size=9, scale=2)
            else:
                rects, overflow = layout_cards(stage_rect, len(self.stage.characters), min_h=30)
                for i, card in enumerate(rects):
                    char = self.stage.characters[i]
                    pygame.draw.rect(self.screen, BLACK, card)
                    pygame.draw.rect(self.screen, LIGHT_GREY, card, 2)
                    fsize = 10 if card.h >= 45 else 9
                    pixel_text(self.screen, f"S{i+1} {char.name}"[:22], card.x + 8, card.y + card.h // 2 - 8, TEXT, size=fsize, scale=2)
                    rm_btn = pygame.Rect(card.right - 66, card.y + max(2, (card.h - 24) // 2), 58, min(24, card.h - 4))
                    draw_button(self.screen, rm_btn, "X", RED, mouse_pos, size=9, scale=2)
                    if clicked and rm_btn.collidepoint(mouse_pos):
                        self.stage.remove_character(i)
                if overflow:
                    pixel_text(self.screen, f"+{overflow} more...", stage_rect.x + 10, stage_rect.bottom - 22, TEXT_DIM, size=9, scale=2)

            # bottom action bar
            has_stage = bool(self.stage.characters)
            rehearse_btn = pygame.Rect(30, 585, 220, 45)
            ready_btn = pygame.Rect(270, 585, 320, 45)
            draw_button(self.screen, rehearse_btn, "REHEARSE", BLUE, mouse_pos, size=10, scale=2, enabled=has_stage)
            draw_button(self.screen, ready_btn, "READY - FINAL SHOW", GREEN, mouse_pos, size=10, scale=2, enabled=has_stage)
            pixel_text(self.screen, "ESC: QUIT", 830, 598, TEXT_DIM, size=9, scale=2)

            if clicked and has_stage:
                if rehearse_btn.collidepoint(mouse_pos):
                    return 'rehearse'
                if ready_btn.collidepoint(mouse_pos):
                    return 'ready'

            pygame.display.flip()
            self.clock.tick(60)
        return None

    def draw_perform_frame(self):
        self.screen.fill(BG)
        mode = "FINAL SHOW" if self.stage.ready else "REHEARSAL"
        color = GREEN if self.stage.ready else BLUE
        pixel_text(self.screen, mode, 30, 20, color, size=16, scale=3, shadow_color=BLACK)
        hint = "SPACE: END SHOW" if self.stage.ready else "SPACE: STOP"
        pixel_text(self.screen, hint, 30, 62, TEXT_DIM, size=9, scale=2)

        n = len(self.stage.characters)
        if n == 0:
            return
        slot_w = min(160, (self.W - 60) // n)
        start_x = (self.W - slot_w * n) // 2
        base_y = 340

        now_playing = self.now_playing
        for i, char in enumerate(self.stage.characters):
            cx = start_x + i * slot_w + slot_w // 2
            playing = now_playing is not None and now_playing[0] == i
            box = 96 if playing else 70
            box_color = ORANGE if playing else PANEL_BG
            rect = pygame.Rect(cx - box // 2, base_y - box // 2, box, box)
            pygame.draw.rect(self.screen, box_color, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 3)

            initial = char.name[0].upper()
            iw, ih = text_size(initial, 14, 3)
            pixel_text(self.screen, initial, cx - iw // 2, base_y - ih // 2, BLACK, size=14, scale=3)

            label = char.name[:9]
            lw, _ = text_size(label, 9, 2)
            pixel_text(self.screen, label, cx - lw // 2, base_y + box // 2 + 10, TEXT, size=9, scale=2)

            if playing and now_playing is not None:
                instr_label = f"> {now_playing[2]}"
                tw, _ = text_size(instr_label, 9, 2)
                pixel_text(self.screen, instr_label, cx - tw // 2, base_y - box // 2 - 26, ORANGE, size=9, scale=2)

    def run_perform(self):
        self.now_playing = None

        def on_before_play(i, char, instrument):
            self.now_playing = (i, char, instrument)

        def on_frame():
            self.draw_perform_frame()
            pygame.display.flip()
            self.clock.tick(60)

        self.draw_perform_frame()
        pygame.display.flip()
        self.stage.start(on_before_play=on_before_play, on_frame=on_frame, quit_flag=self.quit_flag)
        if self.quit_flag[0]:
            self.running = False

    def run_gameover(self):
        t0 = pygame.time.get_ticks()
        while self.running and pygame.time.get_ticks() - t0 < 4000:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    return
            self.screen.fill(BG)
            pixel_text(self.screen, "SHOW'S OVER!", 260, 260, GREEN, size=20, scale=3, shadow_color=BLACK)
            pixel_text(self.screen, "THE CROWD GOES WILD!", 210, 320, TEXT, size=12, scale=2)
            pygame.display.flip()
            self.clock.tick(60)


if __name__ == "__main__":
    if not os.path.exists('samples'):
        print("Creating 'samples' folder...")
        os.makedirs('samples')
        print("Please add some .wav files to the 'samples' folder and run this again!")
    else:
        wav_files = [f for f in os.listdir('samples') if f.endswith('.wav')]
        if len(wav_files) == 0:
            print("The 'samples' folder is empty. Please add some .wav files to play!")
        else:
            Game().run()
