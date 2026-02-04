import pygame
import sys
import random
import math
import os

# --- INITIALISATION ---
pygame.init()
pygame.font.init()
pygame.mixer.init() # Initialisation du son

# --- CONSTANTES DE CONFIGURATION ---
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("PY-SMASH ARENA - DJ EDITION")

# --- PALETTE DE COULEURS ---
BG_COLOR = (20, 25, 35)
PLATFORM_COLOR = (70, 70, 80)
TEXT_COLOR = (245, 245, 240)
HIT_COLOR = (255, 215, 0)       # Or
PAUSE_BG_COLOR = (0, 0, 0, 180)

# --- PHYSIQUE ---
GRAVITY = 0.8
FRICTION = 0.85
JUMP_FORCE = -19
MOVE_SPEED = 6

# ==========================================
# === MUSIQUE DE FOND (PLAYLIST) ===
# ==========================================
print("--- Chargement Audio (DJ Snoop) ---")

# Liste de tes musiques
playlist = ["SnoppDogg2.mp3", "SnoppDogg.mp3"]

# On en choisit une au hasard
track_name = random.choice(playlist)
music_path = os.path.join("assets", "music", track_name)

try:
    if os.path.exists(music_path):
        print(f"[AUDIO] Lecture de : {track_name}")
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.set_volume(0.4) # Volume à 40%
        pygame.mixer.music.play(-1) # Lecture en boucle
    else:
        print(f"[INFO] Fichier introuvable : {music_path}")
        # Essai de secours : on essaie l'autre si le premier n'est pas là
        other_track = playlist[1] if track_name == playlist[0] else playlist[0]
        backup_path = os.path.join("assets", "music", other_track)
        if os.path.exists(backup_path):
             print(f"[AUDIO] Secours : Lecture de {other_track}")
             pygame.mixer.music.load(backup_path)
             pygame.mixer.music.play(-1)

except Exception as e:
    print(f"[ERREUR] Problème audio : {e}")


# ==========================================
# === CONFIGURATION DES PERSONNAGES ===
# ==========================================
CHARACTERS_DATA = [
    {
        "name": "SNOOP",
        "color": (30, 100, 250), # Bleu Royal
        "files": {
            'idle': 'SnoppImobile.png',
            'jump': 'SnoppSaut.png',
            'right': 'SnoppDroite.png',
            'left': 'SnoppGauche.png'
        }
    },
    {
        "name": "BADIX",
        "color": (50, 200, 50), # Vert toxique
        "files": {
            'idle': 'BadixImobile.png',
            'jump': 'BadixSaut.png',
            'right': 'BadixDroite.png',
            'left': 'BadixGauche.png'
        }
    },
    {
        "name": "DRYS",
        "color": (255, 60, 60), # Rouge Vif
        "files": {
            'idle': 'DrysImobile.png',
            'jump': 'DrysSaut.png',
            'right': 'DrysDroite.png',
            'left': 'DrysGauche.png'
        }
    }
]

# ==========================================
# === CHARGEMENT DES ASSETS ===
# ==========================================

# 1. POLICES
font_dir = os.path.join("assets", "fonts")
title_font_path = os.path.join(font_dir, "Anton-Regular.ttf")
ui_font_path = os.path.join(font_dir, "RobotoCondensed-Bold.ttf")

try:
    if os.path.exists(title_font_path) and os.path.exists(ui_font_path):
        font_title_big = pygame.font.Font(title_font_path, 80)
        font_title_medium = pygame.font.Font(title_font_path, 60)
        font_ui_normal = pygame.font.Font(ui_font_path, 30)
        font_ui_large = pygame.font.Font(ui_font_path, 40)
    else:
        raise FileNotFoundError
except:
    print("Polices introuvables, utilisation système.")
    font_title_big = pygame.font.SysFont("Arial Black", 80, bold=True)
    font_title_medium = pygame.font.SysFont("Arial Black", 60, bold=True)
    font_ui_normal = pygame.font.SysFont("Arial", 30, bold=True)
    font_ui_large = pygame.font.SysFont("Arial", 40, bold=True)

# 2. FONDS D'ÉCRAN
backgrounds = {}
img_dir = os.path.join("assets", "images")
map_files = {
    "CENTRE VILLE": os.path.join(img_dir, "CarteCentreVille.png"),
    "PLAGE": os.path.join(img_dir, "CartePlage.png"),
    "LONG BEACH": os.path.join(img_dir, "CarteLongBeach.png"),
    "STUDIO": os.path.join(img_dir, "CarteStudio.png"),
    "MENU_BG": os.path.join(img_dir, "ImageFond.png")
}

print("--- Chargement des décors ---")
try:
    for map_name, file_path in map_files.items():
        if os.path.exists(file_path):
            img = pygame.image.load(file_path).convert()
            backgrounds[map_name] = pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
        else:
            raise FileNotFoundError(f"Manquant: {file_path}")
except Exception as e:
    print(f"Erreur décors : {e}. Utilisation fonds unis.")
    for map_name in map_files:
        bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        bg.fill(BG_COLOR)
        backgrounds[map_name] = bg

# 3. PRE-CHARGEMENT DES IMAGES DE PERSONNAGES (POUR LE MENU)
char_previews = []
perso_common_dir = os.path.join("assets", "images", "perso")

for char in CHARACTERS_DATA:
    try:
        path = os.path.join(perso_common_dir, char["files"]["idle"])
        img = pygame.image.load(path).convert_alpha()
        img_large = pygame.transform.scale(img, (120, 180)) 
        char_previews.append(img_large)
    except Exception as e:
        print(f"Erreur chargement preview {char['name']}: {e}")
        surf = pygame.Surface((120, 180))
        surf.fill(char["color"])
        char_previews.append(surf)


# ==========================================
# === CLASSES ===
# ==========================================

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface((w, h))
        self.image.fill(PLATFORM_COLOR)
        pygame.draw.rect(self.image, (90,90,100), (0,0,w,5))
        self.rect = self.image.get_rect(topleft=(x, y))

class Fighter(pygame.sprite.Sprite):
    def __init__(self, x, y, char_data, controls=None, is_bot=False):
        super().__init__()
        self.is_bot = is_bot
        self.controls = controls
        self.color = char_data["color"]
        self.name = char_data["name"]
        
        # --- CHARGEMENT PERSONNAGE ---
        perso_dir = os.path.join("assets", "images", "perso")
        self.target_size = (60, 90) 
        file_names = char_data["files"]

        try:
            self.sprites = {
                'idle': pygame.transform.scale(pygame.image.load(os.path.join(perso_dir, file_names['idle'])).convert_alpha(), self.target_size),
                'jump': pygame.transform.scale(pygame.image.load(os.path.join(perso_dir, file_names['jump'])).convert_alpha(), self.target_size),
                'right': pygame.transform.scale(pygame.image.load(os.path.join(perso_dir, file_names['right'])).convert_alpha(), self.target_size),
                'left': pygame.transform.scale(pygame.image.load(os.path.join(perso_dir, file_names['left'])).convert_alpha(), self.target_size),
            }
        except Exception as e:
            print(f"Erreur sprite {self.name}: {e}")
            fallback = pygame.Surface(self.target_size)
            fallback.fill(self.color)
            self.sprites = {'idle': fallback, 'jump': fallback, 'right': fallback, 'left': fallback}

        self.image = self.sprites['idle']
        self.rect = self.image.get_rect(center=(x, y))
        self.current_state = 'idle'

        # Physique
        self.vel_x = 0; self.vel_y = 0
        self.on_ground = False
        self.jumps_left = 2
        self.facing_right = True
        
        # Combat
        self.percentage = 0
        self.stocks = 3
        self.attack_cooldown = 0
        self.stun_timer = 0

    def animate(self):
        if not self.on_ground:
            self.image = self.sprites['jump']
            if not self.facing_right:
                self.image = pygame.transform.flip(self.sprites['jump'], True, False)
        elif self.vel_x > 0.5:
            self.image = self.sprites['right']
            self.facing_right = True
        elif self.vel_x < -0.5:
            self.image = self.sprites['left']
            self.facing_right = False
        else:
            self.image = self.sprites['idle']

    def reset_pos(self, x, y):
        self.rect.center = (x, y)
        self.vel_x = 0; self.vel_y = 0
        self.percentage = 0
        self.jumps_left = 2; self.stun_timer = 0
        self.image = self.sprites['idle']

    def take_damage(self, damage, knockback_x, knockback_y):
        self.percentage += damage
        self.stun_timer = 15
        scaling = (1 + (self.percentage / 50)) * 1.2
        self.vel_x = knockback_x * scaling
        self.vel_y = knockback_y * scaling
        self.on_ground = False

    def attack(self, enemy):
        if self.attack_cooldown == 0 and self.stun_timer == 0:
            self.attack_cooldown = 25
            hit_w, hit_h = 60, 50
            hit_x = self.rect.right if self.facing_right else self.rect.left - hit_w
            hit_y = self.rect.centery - 20
            attack_rect = pygame.Rect(hit_x, hit_y, hit_w, hit_h)
            
            if attack_rect.colliderect(enemy.rect):
                dir_x = 1 if self.facing_right else -1
                enemy.take_damage(14, dir_x * 12, -10)
                return True
        return False

    def update(self, platforms, enemy):
        self.vel_y += GRAVITY
        
        if self.stun_timer > 0: self.stun_timer -= 1
        else:
            if not self.is_bot: self.handle_input()
            else: self.handle_ai(enemy)

        # Mouvement X
        self.rect.x += self.vel_x
        self.vel_x *= FRICTION
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vel_x > 0: self.rect.right = p.rect.left
                if self.vel_x < 0: self.rect.left = p.rect.right
                self.vel_x = 0

        # Mouvement Y
        self.rect.y += self.vel_y
        self.on_ground = False
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vel_y > 0:
                    self.rect.bottom = p.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                    self.jumps_left = 2
                elif self.vel_y < 0:
                    self.rect.top = p.rect.bottom
                    self.vel_y = 0

        self.animate()
        if self.attack_cooldown > 0: self.attack_cooldown -= 1
        
        if self.rect.top > SCREEN_HEIGHT + 50 or self.rect.left < -100 or self.rect.right > SCREEN_WIDTH + 100:
            self.stocks -= 1
            self.reset_pos(SCREEN_WIDTH//2, 100)
            return "DIED"
        return "ALIVE"

    # --- INPUT ---
    def handle_input(self):
        keys = pygame.key.get_pressed()
        if not self.controls: return

        if keys[self.controls['left']]: self.vel_x = -MOVE_SPEED
        if keys[self.controls['right']]: self.vel_x = MOVE_SPEED
        
        if self.controls['attack'] == 'MOUSE_LEFT':
            if pygame.mouse.get_pressed()[0]: pass 
        elif keys[self.controls['attack']]: pass

    def jump(self):
        if self.jumps_left > 0:
            self.vel_y = JUMP_FORCE
            self.jumps_left -= 1

    # --- IA ---
    def handle_ai(self, target):
        global BOT_DIFFICULTY
        if BOT_DIFFICULTY == "EASY":
            reaction, aggression, recovery_skill = 0.02, 0.3, 0.4
        elif BOT_DIFFICULTY == "NORMAL":
            reaction, aggression, recovery_skill = 0.05, 0.6, 0.8
        else:
            reaction, aggression, recovery_skill = 0.15, 0.9, 1.0

        danger_y = self.rect.y > SCREEN_HEIGHT - 150 
        danger_x = self.rect.right < 0 or self.rect.left > SCREEN_WIDTH

        if danger_y or danger_x:
            if random.random() < recovery_skill:
                if self.jumps_left > 0 and self.vel_y > 0: self.jump()
                center_x = SCREEN_WIDTH // 2
                if self.rect.centerx < center_x: self.vel_x = MOVE_SPEED
                else: self.vel_x = -MOVE_SPEED
            return

        dx = target.rect.centerx - self.rect.centerx
        dy = target.rect.centery - self.rect.centery
        dist = math.sqrt(dx**2 + dy**2)

        if dist < 80:
            self.vel_x = 0
            if dx > 0: self.facing_right = True
            else: self.facing_right = False
            if random.random() < (reaction * 3) or aggression > 0.8: self.attack(target)
        else:
            speed = MOVE_SPEED * (0.5 if BOT_DIFFICULTY == "EASY" else 1.0)
            if dx > 0: 
                self.vel_x = speed
                self.facing_right = True
            else: 
                self.vel_x = -speed
                self.facing_right = False
            if dy < -50 and self.jumps_left > 0:
                 if random.random() < reaction: self.jump()


# ==========================================
# === UI & ETATS ===
# ==========================================

def draw_text_centered(screen, text, font, y, color=TEXT_COLOR):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(SCREEN_WIDTH//2, y))
    screen.blit(surf, rect)

def draw_pause_screen(screen, selection):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill(PAUSE_BG_COLOR)
    screen.blit(overlay, (0,0))
    draw_text_centered(screen, "PAUSE", font_title_big, 150, HIT_COLOR)
    options = ["REPRENDRE LA PARTIE", "QUITTER VERS LE MENU"]
    for i, option in enumerate(options):
        color = TEXT_COLOR
        prefix = ""; suffix = ""
        if i == selection:
            color = HIT_COLOR
            prefix = "> "; suffix = " <"
        draw_text_centered(screen, prefix + option + suffix, font_ui_large, 300 + (i * 70), color)

# --- MENU ---
def menu_screen():
    clock = pygame.time.Clock()
    
    # ÉTATS DU MENU
    game_modes = ["1 JOUEUR (VS BOT)", "2 JOUEURS (LOCAL)"]
    maps = ["CENTRE VILLE", "PLAGE", "LONG BEACH", "STUDIO"]
    diffs = ["EASY", "NORMAL", "HARD"]
    lives = [3, 5, 10, 99]
    
    # Variables de sélection
    stage = 0
    mode_sel = 0
    
    p1_char_idx = 0
    p2_char_idx = 0
    
    map_sel = 0
    diff_sel = 1
    life_sel = 0
    
    while True:
        screen.blit(backgrounds["MENU_BG"], (0, 0))
        draw_text_centered(screen, "PY-SMASH ARENA", font_title_medium, 50, HIT_COLOR)
        
        # --- GESTION DE L'AFFICHAGE SELON L'ÉTAPE ---
        
        # ETAPE 0 : MODE DE JEU
        if stage == 0:
            draw_text_centered(screen, "CHOISIR LE MODE", font_ui_large, 200)
            val = game_modes[mode_sel]
            draw_text_centered(screen, f"< {val} >", font_title_medium, 300, (50, 255, 255))
        
        # ETAPE 1 : CHOIX P1
        elif stage == 1:
            draw_text_centered(screen, "JOUEUR 1 : CHOISIS TON COMBATTANT", font_ui_large, 150, (100, 150, 255))
            
            # Afficher l'image du perso
            preview = char_previews[p1_char_idx]
            rect = preview.get_rect(center=(SCREEN_WIDTH//2, 300))
            screen.blit(preview, rect)
            
            char_name = CHARACTERS_DATA[p1_char_idx]["name"]
            draw_text_centered(screen, f"< {char_name} >", font_title_big, 450, CHARACTERS_DATA[p1_char_idx]["color"])

        # ETAPE 2 : CHOIX P2 (ou BOT)
        elif stage == 2:
            opponent_type = "BOT" if mode_sel == 0 else "JOUEUR 2"
            color_op = (255, 100, 100)
            draw_text_centered(screen, f"{opponent_type} : CHOISIS TON COMBATTANT", font_ui_large, 150, color_op)
            
            preview = char_previews[p2_char_idx]
            rect = preview.get_rect(center=(SCREEN_WIDTH//2, 300))
            screen.blit(preview, rect)
            
            char_name = CHARACTERS_DATA[p2_char_idx]["name"]
            draw_text_centered(screen, f"< {char_name} >", font_title_big, 450, CHARACTERS_DATA[p2_char_idx]["color"])

        # ETAPE 3 : MAP
        elif stage == 3:
            draw_text_centered(screen, "CHOISIR LE TERRAIN", font_ui_large, 200)
            val = maps[map_sel]
            draw_text_centered(screen, f"< {val} >", font_title_medium, 300, HIT_COLOR)

        # ETAPE 4 : OPTIONS
        elif stage == 4:
            draw_text_centered(screen, "OPTIONS DE MATCH", font_ui_large, 150)
            
            # Vies
            draw_text_centered(screen, f"VIES : < {lives[life_sel]} >", font_ui_normal, 250)
            
            # Difficulté (seulement si bot)
            if mode_sel == 0:
                draw_text_centered(screen, f"BOT : < {diffs[diff_sel]} >", font_ui_normal, 320)
            
            draw_text_centered(screen, "Appuie sur ENTREE pour LANCER !", font_title_medium, 500, (0, 255, 0))

        # Footer commun
        if stage < 4:
            draw_text_centered(screen, "Appuie sur ENTREE pour valider", font_ui_normal, 550)

        # --- GESTION DES TOUCHES ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                
                # NAVIGATION GAUCHE / DROITE
                if event.key == pygame.K_LEFT:
                    if stage == 0: mode_sel = (mode_sel - 1) % 2
                    elif stage == 1: p1_char_idx = (p1_char_idx - 1) % len(CHARACTERS_DATA)
                    elif stage == 2: p2_char_idx = (p2_char_idx - 1) % len(CHARACTERS_DATA)
                    elif stage == 3: map_sel = (map_sel - 1) % len(maps)
                    elif stage == 4: life_sel = (life_sel - 1) % len(lives)

                if event.key == pygame.K_RIGHT:
                    if stage == 0: mode_sel = (mode_sel + 1) % 2
                    elif stage == 1: p1_char_idx = (p1_char_idx + 1) % len(CHARACTERS_DATA)
                    elif stage == 2: p2_char_idx = (p2_char_idx + 1) % len(CHARACTERS_DATA)
                    elif stage == 3: map_sel = (map_sel + 1) % len(maps)
                    elif stage == 4: life_sel = (life_sel + 1) % len(lives)

                # HAUT / BAS (Pour changer la difficulte en etape 4)
                if stage == 4:
                    if event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                        if mode_sel == 0: # Seulement si bot
                             diff_sel = (diff_sel + 1) % len(diffs)

                # VALIDATION
                if event.key == pygame.K_RETURN:
                    stage += 1
                    if stage > 4:
                        return {
                            "mode": game_modes[mode_sel],
                            "p1_char": CHARACTERS_DATA[p1_char_idx],
                            "p2_char": CHARACTERS_DATA[p2_char_idx],
                            "map": maps[map_sel],
                            "lives": lives[life_sel],
                            "difficulty": diffs[diff_sel]
                        }

        pygame.display.flip(); clock.tick(FPS)

def create_map(map_name):
    platforms = pygame.sprite.Group()
    if map_name == "CENTRE VILLE": platforms.add(Platform(200, 450, 600, 50))
    elif map_name == "PLAGE":
        platforms.add(Platform(200, 500, 600, 50)); platforms.add(Platform(250, 350, 150, 20))
        platforms.add(Platform(600, 350, 150, 20)); platforms.add(Platform(425, 250, 150, 20))
    elif map_name == "LONG BEACH":
        platforms.add(Platform(300, 550, 400, 30)); platforms.add(Platform(150, 400, 200, 30))
        platforms.add(Platform(650, 400, 200, 30)); platforms.add(Platform(400, 250, 200, 30))
    elif map_name == "STUDIO":
        platforms.add(Platform(100, 500, 800, 50)); platforms.add(Platform(350, 300, 300, 30))
    return platforms

def main():
    global BOT_DIFFICULTY
    
    # 1. On récupère TOUTES les configurations depuis le nouveau menu
    config = menu_screen()
    
    BOT_DIFFICULTY = config["difficulty"]
    map_choice = config["map"]
    life_choice = config["lives"]
    
    clock = pygame.time.Clock()
    platforms = create_map(map_choice)
    
    controls_p1 = {'left': pygame.K_q, 'right': pygame.K_d, 'jump': pygame.K_z, 'attack': pygame.K_SPACE}
    controls_p2 = {'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'jump': pygame.K_UP, 'attack': 'MOUSE_LEFT'}

    # CREATION DES JOUEURS
    p1 = Fighter(SCREEN_WIDTH//2 - 200, 200, config["p1_char"], controls=controls_p1, is_bot=False)
    
    if config["mode"] == "2 JOUEURS (LOCAL)":
        p2 = Fighter(SCREEN_WIDTH//2 + 200, 200, config["p2_char"], controls=controls_p2, is_bot=False)
    else:
        # Mode Bot
        p2 = Fighter(SCREEN_WIDTH//2 + 200, 200, config["p2_char"], controls=None, is_bot=True)

    p1.stocks = life_choice; p2.stocks = life_choice
    players = pygame.sprite.Group(p1, p2)
    
    game_over = False; winner_text = ""
    paused = False; pause_selection = 0
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and not game_over:
                    paused = not paused; pause_selection = 0
                
                if paused:
                    if event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                        pause_selection = (pause_selection + 1) % 2
                    if event.key == pygame.K_RETURN:
                        if pause_selection == 0: paused = False
                        elif pause_selection == 1: running = False
                
                elif not game_over:
                    if event.key == controls_p1['jump']: p1.jump()
                    if event.key == controls_p1['attack']: p1.attack(p2)
                    if not p2.is_bot:
                        if event.key == controls_p2['jump']: p2.jump()

                elif game_over and event.key == pygame.K_RETURN: running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN and not paused and not game_over and not p2.is_bot:
                if event.button == 1: p2.attack(p1)

        if not game_over and not paused:
            if p1.update(platforms, p2) == "DIED" and p1.stocks <= 0: game_over = True; winner_text = f"{p2.name} WINS!"
            if p2.update(platforms, p1) == "DIED" and p2.stocks <= 0: game_over = True; winner_text = f"{p1.name} WINS!"

        screen.blit(backgrounds[map_choice], (0, 0))
        platforms.draw(screen)
        players.draw(screen)
        
        for p in players:
            if p.attack_cooldown > 20:
                hit_x = p.rect.right if p.facing_right else p.rect.left - 40
                pygame.draw.rect(screen, HIT_COLOR, (hit_x, p.rect.centery-10, 40, 20))

        # UI dynamique avec les noms
        draw_text_centered(screen, f"{p1.name}: {int(p1.percentage)}%", font_title_medium, 520, p1.color)
        draw_text_centered(screen, "O " * p1.stocks, font_ui_normal, 560, p1.color)
        
        txt_p2 = font_title_medium.render(f"{p2.name}: {int(p2.percentage)}%", True, p2.color)
        screen.blit(txt_p2, (SCREEN_WIDTH - 250, 490))
        txt_lives_p2 = font_ui_normal.render("O " * p2.stocks, True, p2.color)
        screen.blit(txt_lives_p2, (SCREEN_WIDTH - 250, 550))

        if paused:
            draw_pause_screen(screen, pause_selection)
        elif game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill(PAUSE_BG_COLOR)
            screen.blit(overlay, (0,0))
            draw_text_centered(screen, "FIN DU MATCH!", font_title_big, 200, HIT_COLOR)
            draw_text_centered(screen, winner_text, font_title_medium, 300, TEXT_COLOR)
            draw_text_centered(screen, "Appuie sur ENTREE pour le Menu", font_ui_normal, 500)

        pygame.display.flip(); clock.tick(FPS)

if __name__ == "__main__":
    while True:
        main()