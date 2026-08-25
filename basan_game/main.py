"""
لعبة باسم - Hide & Seek
========================
لعبة مختبئ وباحث للموبايل مع دعم LAN multiplayer
"""

import pygame
import random
import math
import socket
import threading
import json
import time
from collections import defaultdict

# تهيئة pygame
pygame.init()
try:
    pygame.mixer.init()
except:
    pass  # لا يوجد جهاز صوت

# الشاشة
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("باسم - لعبة المختبئ والباحث")

# الألوان
COLORS = {
    'primary': (30, 60, 150),
    'secondary': (50, 100, 200),
    'accent': (255, 200, 50),
    'success': (50, 200, 100),
    'danger': (200, 50, 50),
    'warning': (255, 180, 50),
    'dark': (20, 30, 60),
    'light': (240, 245, 255),
    'text': (255, 255, 255),
    'text_dark': (30, 30, 40),
}

class GameState:
    MAIN_MENU = 1
    SETTINGS = 2
    CREATE_ROOM = 3
    JOIN_ROOM = 4
    WAITING_ROOM = 5
    PLAYING = 6
    GAME_OVER = 7
    PAUSED = 8

class Settings:
    def __init__(self):
        self.player_count = 4
        self.role_type = "مختلط"
        self.hider_time = 60
        self.seeker_time = 180
        self.map_type = "غابة"
        self.difficulty = "متوسط"
        self.player_name = "باسم"

class Player:
    def __init__(self, id, name, x, y):
        self.id = id
        self.name = name
        self.x = x
        self.y = y
        self.role = "مختبئ"
        self.color = (100, 150, 255)
        self.scale = 1.0
        self.is_running = False
        self.is_caught = False
        self.can_run = True
        self.bullet_count = 30

class Button:
    def __init__(self, x, y, width, height, text, color=None):
        if color is None:
            color = COLORS['primary']
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hovered = False
        self.clicked = False
        
    def draw(self, surface):
        color = tuple(min(c + 30, 255) for c in self.color) if self.hovered else self.color
        # رسم مستطيل بزوايا مستديرة
        self._draw_rounded_rect(surface, color, self.rect, 15)
        self._draw_rounded_rect(surface, tuple(min(c+50, 255) for c in color), self.rect, 15)
        
        try:
            font = pygame.font.SysFont('dejavusans', 32)
        except:
            font = pygame.font.Font(None, 40)
        text_surf = font.render(self.text, True, COLORS['text'])
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def _draw_rounded_rect(self, surface, color, rect, radius):
        # رسم مستطيل بزوايا مستديرة يدوياً
        x, y, w, h = rect.x, rect.y, rect.w, rect.h
        if radius > min(w, h) // 2:
            radius = min(w, h) // 2
        pygame.draw.rect(surface, color, (x + radius, y, w - 2*radius, h))
        pygame.draw.rect(surface, color, (x, y + radius, w, h - 2*radius))
        pygame.draw.circle(surface, color, (x + radius, y + radius), radius)
        pygame.draw.circle(surface, color, (x + w - radius, y + radius), radius)
        pygame.draw.circle(surface, color, (x + radius, y + h - radius), radius)
        pygame.draw.circle(surface, color, (x + w - radius, y + h - radius), radius)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.clicked = True
                return True
        return False
    
    def is_clicked(self):
        if self.clicked:
            self.clicked = False
            return True
        return False

class Slider:
    def __init__(self, x, y, width, min_val, max_val, value, label=""):
        self.x = x
        self.y = y
        self.width = width
        self.height = 30
        self.min_val = min_val
        self.max_val = max_val
        self.value = value
        self.label = label
        self.dragging = False
        
    def draw(self, surface):
        try:
            font_small = pygame.font.SysFont('dejavusans', 22)
        except:
            font_small = pygame.font.Font(None, 28)
            
        # الخط
        pygame.draw.rect(surface, COLORS['dark'], (self.x, self.y + 10, self.width, 10), border_radius=5)
        pygame.draw.rect(surface, COLORS['accent'], (self.x, self.y + 10, self.width, 10), border_radius=5)
        
        # المقبض
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        handle_x = self.x + int(ratio * self.width)
        pygame.draw.circle(surface, COLORS['accent'], (handle_x, self.y + 15), 15)
        pygame.draw.circle(surface, COLORS['light'], (handle_x, self.y + 15), 10)
        
        # التسمية
        if self.label:
            text_surf = font_small.render(self.label, True, COLORS['text'])
            surface.blit(text_surf, (self.x, self.y - 30))
            
        # القيمة
        val_text = font_small.render(str(int(self.value)), True, COLORS['accent'])
        surface.blit(val_text, (handle_x - val_text.get_width()//2, self.y + 35))
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.x <= event.pos[0] <= self.x + self.width and self.y <= event.pos[1] <= self.y + self.height:
                self.dragging = True
                self._update_value(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_value(event.pos[0])
        return False
    
    def _update_value(self, mx):
        ratio = (mx - self.x) / self.width
        ratio = max(0, min(1, ratio))
        self.value = self.min_val + ratio * (self.max_val - self.min_val)

class Dropdown:
    def __init__(self, x, y, width, height, options, label=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.options = options
        self.selected = 0
        self.label = label
        self.open = False
        self.option_height = 40
        
    def draw(self, surface):
        try:
            font_small = pygame.font.SysFont('dejavusans', 22)
        except:
            font_small = pygame.font.Font(None, 28)
            
        if self.label:
            text_surf = font_small.render(self.label, True, COLORS['text'])
            surface.blit(text_surf, (self.rect.x, self.rect.y - 30))
        
        color = COLORS['secondary'] if self.open else COLORS['primary']
        self._draw_rounded_rect(surface, color, self.rect, 10)
        text_surf = font_small.render(self.options[self.selected], True, COLORS['text'])
        surface.blit(text_surf, (self.rect.x + 15, self.rect.centery - text_surf.get_height()//2))
        
        arrow = "V" if not self.open else "^"
        arrow_surf = font_small.render(arrow, True, COLORS['text'])
        surface.blit(arrow_surf, (self.rect.right - 30, self.rect.centery - arrow_surf.get_height()//2))
        
        if self.open:
            menu_rect = pygame.Rect(self.rect.x, self.rect.bottom + 5, self.rect.w, len(self.options) * self.option_height)
            self._draw_rounded_rect(surface, COLORS['dark'], menu_rect, 10)
            
            for i, opt in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x + 5, self.rect.bottom + 5 + i * self.option_height, self.rect.w - 10, self.option_height - 5)
                if opt_rect.collidepoint(pygame.mouse.get_pos()):
                    pygame.draw.rect(surface, COLORS['secondary'], opt_rect, border_radius=5)
                text_surf = font_small.render(opt, True, COLORS['text'])
                surface.blit(text_surf, (opt_rect.x + 15, opt_rect.centery - text_surf.get_height()//2))
                
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.open:
                for i in range(len(self.options)):
                    opt_rect = pygame.Rect(self.rect.x, self.rect.bottom + 5 + i * self.option_height, self.rect.w, self.option_height)
                    if opt_rect.collidepoint(event.pos):
                        self.selected = i
                        self.open = False
                        return True
                self.open = False
            else:
                if self.rect.collidepoint(event.pos):
                    self.open = True
        return False

class TextInput:
    def __init__(self, x, y, width, height, placeholder="", label=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = ""
        self.placeholder = placeholder
        self.label = label
        self.active = False
        self.max_length = 8
        
    def draw(self, surface):
        try:
            font_small = pygame.font.SysFont('dejavusans', 22)
        except:
            font_small = pygame.font.Font(None, 28)
            
        if self.label:
            text_surf = font_small.render(self.label, True, COLORS['text'])
            surface.blit(text_surf, (self.rect.x, self.rect.y - 30))
        
        color = COLORS['accent'] if self.active else COLORS['primary']
        self._draw_rounded_rect(surface, COLORS['dark'], self.rect, 10)
        self._draw_rounded_rect(surface, color, self.rect, 10)
        
        display_text = self.text if self.text else self.placeholder
        text_surf = font_small.render(display_text, True, COLORS['text'] if self.text else (150, 150, 150))
        surface.blit(text_surf, (self.rect.x + 15, self.rect.centery - text_surf.get_height()//2))
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif len(self.text) < self.max_length:
                char = event.unicode
                if char.isalnum() or char == ' ' or ord(char) > 127:
                    self.text += char
            return True
        return False

class Joystick:
    def __init__(self):
        self.base_pos = (150, SCREEN_HEIGHT - 150)
        self.knob_pos = self.base_pos
        self.direction = (0, 0)
        self.active = False
        
    def draw(self, surface):
        # القاعدة
        alpha_base = 150 if not self.active else 200
        pygame.draw.circle(surface, (*COLORS['dark'][:2], 0), self.base_pos, 70)
        pygame.draw.circle(surface, (*COLORS['primary'][:2], alpha_base), self.base_pos, 70, 4)
        
        # المقبض
        if self.active:
            pygame.draw.circle(surface, COLORS['accent'], self.knob_pos, 40)
            pygame.draw.circle(surface, COLORS['light'], self.knob_pos, 30)
            
    def handle_event(self, event):
        if event.type in (pygame.FINGERDOWN, pygame.MOUSEBUTTONDOWN):
            pos = (event.x * SCREEN_WIDTH, event.y * SCREEN_HEIGHT) if hasattr(event, 'x') else event.pos
            if pos[1] > SCREEN_HEIGHT - 300 and pos[0] < 300:
                self.active = True
                self.knob_pos = pos
                self._update_direction()
                return True
                
        elif event.type in (pygame.FINGERMOTION, pygame.MOUSEMOTION):
            if self.active:
                pos = (event.x * SCREEN_WIDTH, event.y * SCREEN_HEIGHT) if hasattr(event, 'x') else event.pos
                dx = pos[0] - self.base_pos[0]
                dy = pos[1] - self.base_pos[1]
                dist = math.sqrt(dx*dx + dy*dy)
                if dist > 70:
                    dx = dx / dist * 70
                    dy = dy / dist * 70
                self.knob_pos = (int(self.base_pos[0] + dx), int(self.base_pos[1] + dy))
                self._update_direction()
                return True
                
        elif event.type in (pygame.FINGERUP, pygame.MOUSEBUTTONUP):
            self.active = False
            self.knob_pos = self.base_pos
            self.direction = (0, 0)
            return True
            
        return False
    
    def _update_direction(self):
        dx = self.knob_pos[0] - self.base_pos[0]
        dy = self.knob_pos[1] - self.base_pos[1]
        dist = math.sqrt(dx*dx + dy*dy)
        if dist < 15:
            self.direction = (0, 0)
        else:
            self.direction = (dx / 70, dy / 70)

class Game:
    def __init__(self):
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MAIN_MENU
        self.settings = Settings()
        self.players = {}
        self.local_player = None
        self.time_remaining = 60
        self.is_hiding_phase = True
        self.room_code = ""
        self.connected_players = []
        
        self.joystick = Joystick()
        self.camera_x = 0
        self.camera_y = 0
        
        self._create_ui()
        
    def _create_ui(self):
        # القائمة الرئيسية
        self.main_menu_buttons = [
            Button(SCREEN_WIDTH//2 - 150, 280, 300, 70, "بدء اللعب", COLORS['success']),
            Button(SCREEN_WIDTH//2 - 150, 370, 300, 70, "إنشاء غرفة", COLORS['primary']),
            Button(SCREEN_WIDTH//2 - 150, 460, 300, 70, "الانضمام للغرفة", COLORS['warning']),
            Button(SCREEN_WIDTH//2 - 150, 550, 300, 70, "الإعدادات", COLORS['secondary']),
        ]
        
        # الإعدادات
        self.settings_back = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT - 100, 200, 60, "رجوع", COLORS['dark'])
        self.player_name_input = TextInput(500, 70, 250, 50, "باسم", "اسم اللاعب")
        self.sliders = {
            'player_count': Slider(500, 160, 400, 1, 8, 4, "عدد اللاعبين"),
            'hider_time': Slider(500, 260, 400, 25, 180, 60, "وقت المختبئ (ثانية)"),
            'seeker_time': Slider(500, 360, 400, 60, 600, 180, "وقت الباحث (ثانية)"),
        }
        self.dropdowns = {
            'role_type': Dropdown(500, 130, 250, 50, ["مختبئ", "باحث", "مختلط"], "نوع الدور"),
            'map_type': Dropdown(500, 460, 250, 50, ["غابة", "مدينة", "مستودع", "حديقة حيوان", "قرية", "ملاهي", "مزرعة"], "نوع الخريطة"),
            'difficulty': Dropdown(500, 560, 200, 50, ["سهل", "متوسط", "صعب", "خبير"], "مستوى الخصم"),
        }
        
        # إنشاء غرفة
        self.create_room_back = Button(50, 30, 150, 50, "رجوع", COLORS['dark'])
        self.start_game_btn = Button(SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT - 120, 300, 70, "بدء اللعبة", COLORS['success'])
        
        # الانضمام للغرفة
        self.join_room_back = Button(50, 30, 150, 50, "رجوع", COLORS['dark'])
        self.connect_btn = Button(SCREEN_WIDTH//2 - 100, 340, 200, 60, "اتصال", COLORS['primary'])
        self.ip_input = TextInput(SCREEN_WIDTH//2 - 150, 240, 300, 60, "عنوان IP الخادم", "عنوان IP")
        
        # أزرار اللعب
        self.play_buttons = {
            'jump': Button(SCREEN_WIDTH - 200, SCREEN_HEIGHT - 200, 80, 80, "^", COLORS['primary']),
            'run': Button(SCREEN_WIDTH - 300, SCREEN_HEIGHT - 120, 80, 80, "R", COLORS['success']),
            'walk': Button(SCREEN_WIDTH - 400, SCREEN_HEIGHT - 120, 80, 80, "W", COLORS['warning']),
            'scale_up': Button(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 200, 60, 60, "+", COLORS['secondary']),
            'scale_down': Button(SCREEN_WIDTH - 210, SCREEN_HEIGHT - 200, 60, 60, "-", COLORS['secondary']),
            'color': Button(SCREEN_WIDTH - 500, SCREEN_HEIGHT - 200, 70, 70, "C", COLORS['secondary']),
            'poses': Button(SCREEN_WIDTH - 580, SCREEN_HEIGHT - 200, 70, 70, "P", COLORS['secondary']),
            'blend': Button(SCREEN_WIDTH - 660, SCREEN_HEIGHT - 200, 70, 70, "B", COLORS['secondary']),
            'shoot': Button(SCREEN_WIDTH - 750, SCREEN_HEIGHT - 150, 100, 100, "S", COLORS['danger']),
            'pause': Button(20, 20, 60, 60, "||", COLORS['dark']),
        }
        
    def run(self):
        while self.running:
            self._handle_events()
            self._update()
            self._render()
            self.clock.tick(60)
        
        pygame.quit()
        
    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                    elif self.state != GameState.MAIN_MENU:
                        self.state = GameState.MAIN_MENU
            
            if self.state == GameState.MAIN_MENU:
                for i, btn in enumerate(self.main_menu_buttons):
                    if btn.handle_event(event):
                        if i == 0:
                            self._start_game()
                        elif i == 1:
                            self._create_room()
                        elif i == 2:
                            self.state = GameState.JOIN_ROOM
                        elif i == 3:
                            self.state = GameState.SETTINGS
                            
            elif self.state == GameState.SETTINGS:
                self.player_name_input.handle_event(event)
                self.settings_back.handle_event(event)
                for slider in self.sliders.values():
                    slider.handle_event(event)
                for dropdown in self.dropdowns.values():
                    dropdown.handle_event(event)
                if self.settings_back.is_clicked():
                    self._save_settings()
                    self.state = GameState.MAIN_MENU
                    
            elif self.state == GameState.CREATE_ROOM:
                self.create_room_back.handle_event(event)
                self.start_game_btn.handle_event(event)
                if self.create_room_back.is_clicked():
                    self.state = GameState.MAIN_MENU
                if self.start_game_btn.is_clicked() and len(self.connected_players) > 0:
                    self._start_multiplayer_game()
                    
            elif self.state == GameState.JOIN_ROOM:
                self.join_room_back.handle_event(event)
                self.ip_input.handle_event(event)
                self.connect_btn.handle_event(event)
                if self.join_room_back.is_clicked():
                    self.state = GameState.MAIN_MENU
                if self.connect_btn.is_clicked():
                    self._join_room()
                    
            elif self.state == GameState.PLAYING:
                for btn in self.play_buttons.values():
                    btn.handle_event(event)
                if self.play_buttons['pause'].is_clicked():
                    self.state = GameState.PAUSED
                if self.play_buttons['jump'].is_clicked():
                    if self.local_player:
                        self.local_player.y = max(100, self.local_player.y - 50)
                if self.play_buttons['run'].is_clicked() and self.local_player:
                    if self.local_player.can_run:
                        self.local_player.is_running = not self.local_player.is_running
                if self.play_buttons['scale_up'].is_clicked() and self.local_player:
                    self.local_player.scale = min(1.5, self.local_player.scale + 0.1)
                if self.play_buttons['scale_down'].is_clicked() and self.local_player:
                    self.local_player.scale = max(0.5, self.local_player.scale - 0.1)
                if self.play_buttons['shoot'].is_clicked() and self.local_player:
                    self._player_shoot()
                    
            elif self.state == GameState.PAUSED:
                resume_btn = Button(SCREEN_WIDTH//2 - 100, 300, 200, 60, "استمرار", COLORS['success'])
                menu_btn = Button(SCREEN_WIDTH//2 - 100, 380, 200, 60, "القائمة", COLORS['warning'])
                resume_btn.handle_event(event)
                menu_btn.handle_event(event)
                if resume_btn.is_clicked():
                    self.state = GameState.PLAYING
                if menu_btn.is_clicked():
                    self.state = GameState.MAIN_MENU
                    
            self.joystick.handle_event(event)
            
    def _update(self):
        if self.state == GameState.PLAYING and self.local_player and self.joystick.active:
            speed = 8 if self.local_player.is_running else 4
            self.local_player.x += self.joystick.direction[0] * speed
            self.local_player.y += self.joystick.direction[1] * speed
            self.local_player.x = max(50, min(SCREEN_WIDTH - 50, self.local_player.x))
            self.local_player.y = max(100, min(SCREEN_HEIGHT - 100, self.local_player.y))
            
            self.camera_x = self.local_player.x - SCREEN_WIDTH // 2
            self.camera_y = self.local_player.y - SCREEN_HEIGHT // 2
            
    def _render(self):
        SCREEN.fill(COLORS['dark'])
        
        if self.state == GameState.MAIN_MENU:
            self._render_main_menu()
        elif self.state == GameState.SETTINGS:
            self._render_settings()
        elif self.state == GameState.CREATE_ROOM:
            self._render_create_room()
        elif self.state == GameState.JOIN_ROOM:
            self._render_join_room()
        elif self.state == GameState.PLAYING:
            self._render_playing()
        elif self.state == GameState.PAUSED:
            self._render_playing()
            self._render_pause_overlay()
            
    def _render_main_menu(self):
        for i in range(30):
            x = (pygame.time.get_ticks() // 50 + i * 50) % (SCREEN_WIDTH + 100) - 50
            y = 100 + i * 20
            alpha = 50 + (i % 5) * 20
            pygame.draw.circle(SCREEN, (*COLORS['accent'][:3],), (x, y), 5)
        
        try:
            font_title = pygame.font.SysFont('dejavusans', 80)
        except:
            font_title = pygame.font.Font(None, 80)
        title = font_title.render("باسم", True, COLORS['accent'])
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 150))
        SCREEN.blit(title, title_rect)
        
        for btn in self.main_menu_buttons:
            btn.draw(SCREEN)
            
    def _render_settings(self):
        try:
            font_large = pygame.font.SysFont('dejavusans', 40)
        except:
            font_large = pygame.font.Font(None, 48)
        title = font_large.render("الإعدادات", True, COLORS['accent'])
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 50))
        SCREEN.blit(title, title_rect)
        
        self.player_name_input.draw(SCREEN)
        for slider in self.sliders.values():
            slider.draw(SCREEN)
        for dropdown in self.dropdowns.values():
            dropdown.draw(SCREEN)
        self.settings_back.draw(SCREEN)
        
    def _render_create_room(self):
        try:
            font_large = pygame.font.SysFont('dejavusans', 40)
            font_medium = pygame.font.SysFont('dejavusans', 30)
        except:
            font_large = pygame.font.Font(None, 48)
            font_medium = pygame.font.Font(None, 36)
            
        title = font_large.render("إنشاء غرفة", True, COLORS['success'])
        SCREEN.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 100)))
        
        ip = self._get_local_ip()
        ip_text = font_medium.render(f"عنوان IP: {ip}", True, COLORS['light'])
        SCREEN.blit(ip_text, ip_text.get_rect(center=(SCREEN_WIDTH//2, 180)))
        
        code = self.room_code or "------"
        code_text = font_large.render(f"رمز الغرفة: {code}", True, COLORS['accent'])
        SCREEN.blit(code_text, code_text.get_rect(center=(SCREEN_WIDTH//2, 250)))
        
        players_label = font_medium.render("اللاعبون:", True, COLORS['text'])
        SCREEN.blit(players_label, (SCREEN_WIDTH//2 - 100, 320))
        
        y = 360
        for pid, name in self.connected_players:
            color = COLORS['success'] if pid == 1 else COLORS['warning']
            player_text = font_medium.render(f"* {name}" + (" [مضيف]" if pid == 1 else ""), True, color)
            SCREEN.blit(player_text, (SCREEN_WIDTH//2 - 80, y))
            y += 40
        
        if len(self.connected_players) >= 1:
            self.start_game_btn.draw(SCREEN)
        self.create_room_back.draw(SCREEN)
        
    def _render_join_room(self):
        try:
            font_large = pygame.font.SysFont('dejavusans', 40)
        except:
            font_large = pygame.font.Font(None, 48)
            
        title = font_large.render("الانضمام للغرفة", True, COLORS['warning'])
        SCREEN.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 100)))
        
        self.ip_input.draw(SCREEN)
        self.connect_btn.draw(SCREEN)
        self.join_room_back.draw(SCREEN)
        
    def _render_playing(self):
        self._render_map()
        for player in self.players.values():
            if player.visible or player.role == "باحث":
                self._render_player(player)
        self._render_game_ui()
        self.joystick.draw(SCREEN)
        for btn in self.play_buttons.values():
            btn.draw(SCREEN)
        if self.local_player and self.local_player.role == "باحث":
            self._render_crosshair()
            
    def _render_map(self):
        map_colors = {
            'غابة': (50, 100, 50),
            'مدينة': (80, 80, 90),
            'مستودع': (100, 80, 60),
            'حديقة حيوان': (60, 120, 60),
            'قرية': (150, 120, 80),
            'ملاهي': (200, 100, 150),
            'مزرعة': (180, 150, 80),
        }
        color = map_colors.get(self.settings.map_type, (50, 100, 50))
        
        pygame.draw.rect(SCREEN, color, (0, 80, SCREEN_WIDTH, SCREEN_HEIGHT - 80))
        pygame.draw.rect(SCREEN, COLORS['dark'], (0, 80, SCREEN_WIDTH, 5))
        
        random.seed(42)
        for i in range(20):
            x = (i * 137) % (SCREEN_WIDTH - 100) + 50
            y = (i * 89) % (SCREEN_HEIGHT - 200) + 150
            
            if self.settings.map_type == 'غابة':
                pygame.draw.rect(SCREEN, (80, 50, 30), (x, y, 20, 40))
                pygame.draw.circle(SCREEN, (30, 100, 30), (x+10, y), 30)
            else:
                pygame.draw.rect(SCREEN, (100, 100, 80), (x, y, 50, 50))
                
    def _render_player(self, player):
        size = int(40 * player.scale)
        color = COLORS['danger'] if player.is_caught else player.color
        
        pygame.draw.ellipse(SCREEN, color, (int(player.x - size//2), int(player.y - size), size, int(size*1.5)))
        
        head_size = int(size * 0.6)
        pygame.draw.circle(SCREEN, color, (int(player.x), int(player.y - size - head_size//2)), head_size//2)
        
        if player.role == "باحث" or not self.is_hiding_phase:
            try:
                font_small = pygame.font.SysFont('dejavusans', 20)
            except:
                font_small = pygame.font.Font(None, 24)
            name_text = font_small.render(player.name, True, COLORS['text'])
            SCREEN.blit(name_text, (int(player.x - name_text.get_width()//2), int(player.y - size*2 - 20)))
            
    def _render_game_ui(self):
        panel_rect = pygame.Rect(SCREEN_WIDTH - 320, 20, 300, 180)
        pygame.draw.rect(SCREEN, (*COLORS['dark'][:3], 220), panel_rect, border_radius=15)
        pygame.draw.rect(SCREEN, COLORS['primary'], panel_rect, 3, border_radius=15)
        
        try:
            font_small = pygame.font.SysFont('dejavusans', 24)
        except:
            font_small = pygame.font.Font(None, 28)
            
        y = 40
        info_items = [
            (f"الوقت: {self._format_time(self.time_remaining)}", COLORS['accent']),
            (f"الاسم: {self.settings.player_name}", COLORS['light']),
            (f"الخريطة: {self.settings.map_type}", COLORS['success']),
            (f"الدور: {self.local_player.role if self.local_player else '?'}", COLORS['warning']),
        ]
        
        if self.local_player and self.local_player.role == "باحث":
            info_items.append((f"ذخيرة: {self.local_player.bullet_count}", COLORS['danger']))
            
        for text, color in info_items:
            text_surf = font_small.render(text, True, color)
            SCREEN.blit(text_surf, (SCREEN_WIDTH - 300, y))
            y += 35
            
    def _render_crosshair(self):
        center = (SCREEN_WIDTH//2, SCREEN_HEIGHT//2)
        time_val = pygame.time.get_ticks()
        
        glow_size = 25 + math.sin(time_val * 0.005) * 5
        pygame.draw.circle(SCREEN, COLORS['danger'], center, int(glow_size), 2)
        
        cross_size = 15
        pygame.draw.line(SCREEN, COLORS['danger'], (center[0] - cross_size, center[1]), (center[0] - 5, center[1]), 3)
        pygame.draw.line(SCREEN, COLORS['danger'], (center[0] + 5, center[1]), (center[0] + cross_size, center[1]), 3)
        pygame.draw.line(SCREEN, COLORS['danger'], (center[0], center[1] - cross_size), (center[0], center[1] - 5), 3)
        pygame.draw.line(SCREEN, COLORS['danger'], (center[0], center[1] + 5), (center[0], center[1] + cross_size), 3)
        pygame.draw.circle(SCREEN, COLORS['danger'], center, 3)
        
    def _render_pause_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(180)
        SCREEN.blit(overlay, (0, 0))
        
        try:
            font_large = pygame.font.SysFont('dejavusans', 40)
        except:
            font_large = pygame.font.Font(None, 48)
        title = font_large.render("إيقاف مؤقت", True, COLORS['accent'])
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 200))
        SCREEN.blit(title, title_rect)
        
        resume_btn = Button(SCREEN_WIDTH//2 - 100, 300, 200, 60, "استمرار", COLORS['success'])
        menu_btn = Button(SCREEN_WIDTH//2 - 100, 380, 200, 60, "القائمة", COLORS['warning'])
        resume_btn.draw(SCREEN)
        menu_btn.draw(SCREEN)
        if resume_btn.is_clicked():
            self.state = GameState.PLAYING
        if menu_btn.is_clicked():
            self.state = GameState.MAIN_MENU
            
    def _start_game(self):
        self.state = GameState.PLAYING
        self._setup_local_game()
        
    def _setup_local_game(self):
        self.local_player = Player(1, self.settings.player_name, SCREEN_WIDTH//2, SCREEN_HEIGHT//2)
        self.local_player.role = "مختبئ" if self.settings.role_type != "باحث" else "باحث"
        self.local_player.color = COLORS['accent']
        self.players[1] = self.local_player
        self.time_remaining = self.settings.hider_time
        self.is_hiding_phase = True
        
        for i in range(2, self.settings.player_count + 1):
            npc = Player(i, f"لاعب {i}", random.randint(100, SCREEN_WIDTH - 100), random.randint(150, SCREEN_HEIGHT - 150))
            npc.role = "مختبئ"
            npc.color = (random.randint(50, 200), random.randint(50, 200), random.randint(100, 255))
            self.players[i] = npc
            
        if self.settings.role_type == "مختلط":
            seeker_id = random.randint(1, self.settings.player_count)
            for pid in self.players:
                self.players[pid].role = "باحث" if pid == seeker_id else "مختبئ"
            self.local_player.role = "باحث" if seeker_id == 1 else "مختبئ"
        elif self.settings.role_type == "باحث":
            self.local_player.role = "باحث"
            self.local_player.bullet_count = 30
            
    def _create_room(self):
        self.room_code = self._generate_room_code()
        self.connected_players = [(1, self.settings.player_name)]
        self.players[1] = Player(1, self.settings.player_name, SCREEN_WIDTH//2, SCREEN_HEIGHT//2)
        self.state = GameState.CREATE_ROOM
        
    def _join_room(self):
        pass  # اتصال الشبكة
        
    def _start_multiplayer_game(self):
        self.state = GameState.PLAYING
        self.time_remaining = self.settings.hider_time
        self.is_hiding_phase = True
        
    def _player_shoot(self):
        if not self.local_player or self.local_player.role != "باحث" or self.local_player.bullet_count <= 0:
            return
        self.local_player.bullet_count -= 1
        
        seeker_x, seeker_y = self.local_player.x, self.local_player.y
        for pid, player in self.players.items():
            if player.role == "مختبئ" and not player.is_caught:
                dx = player.x - seeker_x
                dy = player.y - seeker_y
                dist = math.sqrt(dx*dx + dy*dy)
                if dist < 100:
                    player.is_caught = True
                    player.color = COLORS['danger']
                    break
                    
    def _save_settings(self):
        self.settings.player_name = self.player_name_input.text or "باسم"
        self.settings.player_count = int(self.sliders['player_count'].value)
        self.settings.hider_time = int(self.sliders['hider_time'].value)
        self.settings.seeker_time = int(self.sliders['seeker_time'].value)
        self.settings.role_type = self.dropdowns['role_type'].options[self.dropdowns['role_type'].selected]
        self.settings.map_type = self.dropdowns['map_type'].options[self.dropdowns['map_type'].selected]
        self.settings.difficulty = self.dropdowns['difficulty'].options[self.dropdowns['difficulty'].selected]
        
    def _get_local_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "192.168.1.1"
            
    def _generate_room_code(self):
        chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        return "".join(random.choice(chars) for _ in range(6))
        
    def _format_time(self, seconds):
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins}:{secs:02d}"

if __name__ == "__main__":
    game = Game()
    game.run()
