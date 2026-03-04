import pgzrun
import random
import math

# Розмір вікна гри
WIDTH = 320
HEIGHT = 480
TITLE = "1945"
# Стан гри
STATE_MENU = 0
STATE_PLAYING = 1
STATE_GAME_OVER = 4 #2
game_state = STATE_MENU

# Глобальні змінні
enemies = []
shots = []
explosions = []
background_elements = []  # Тут тепер буде не більше 1 елемента
player = None
score = 0
shots_fired = 0
enemies_hit = 0
lives = 3
bombs = 3
press_start_frame = 0
press_start_counter = 0
menu_blink_timer = 0
water_scroll = 0
background_scroll = 0

# Завантаження звуків
try:
    sounds.fusion
    sounds.shot
    sounds.thump
    sounds.cannon
    sounds.start
    sounds.music_1
except:
    pass

# Ініціалізація гравця
def create_player():
    global player, lives, bombs, score, shots_fired, enemies_hit
    player = Actor('p1_plane_1', pos=(WIDTH // 2, HEIGHT - 80))
    player.animation_frames = ['p1_plane_1', 'p1_plane_2', 'p1_plane_3']
    player.current_frame = 0
    player.frame_counter = 0
    player.lives = 3
    player.bombs = 3
    player.score = 0
    player.shots = 0
    player.hits = 0
    lives = 3
    bombs = 3
    score = 0
    shots_fired = 0
    enemies_hit = 0

# Створення ворога
def create_enemy():
    if len(enemies) < 8:
        enemy = Actor('e_plane_1', 
                     pos=(random.randint(20, WIDTH - 20), random.randint(-150, -30)))
        enemy.animation_frames = ['e_plane_1', 'e_plane_2', 'e_plane_3']
        enemy.current_frame = 0
        enemy.frame_counter = 0
        enemy.speed = random.uniform(1.5, 3.0)
        enemy.shot_timer = random.randint(60, 120)
        enemies.append(enemy)

# Створення пострілу гравця
def create_player_shot():
    global shots_fired
    if player:
        shot = Actor('fire_1', pos=(player.x, player.y - 25))
        shot.type = 'player'
        shot.speed = 10
        shots.append(shot)
        shots_fired += 1
        try:
            sounds.shot.play()
        except:
            pass

# Створення пострілу ворога
def create_enemy_shot(enemy):
    shot = Actor('e_shot', center=(enemy.x, enemy.y + 20))
    shot.type = 'enemy'
    shot.speed = 4
    shots.append(shot)

# Створення вибуху
def create_explosion(x, y, is_player=False):
    global enemies_hit
    if is_player:
        explosion = Actor('p1_explode_1', pos=(x - 32, y - 32))
        explosion.frames = [f'p1_explode_{i}' for i in range(1, 8)]
    else:
        explosion = Actor('explode_1', center=(x, y))
        explosion.frames = [f'explode_{i}' for i in range(1, 7)]
        enemies_hit += 1
    
    explosion.current_frame = 0
    explosion.is_player = is_player
    explosions.append(explosion)
    try:
        sounds.thump.play()
    except:
        pass

# Створення фонових елементів (модифіковано)
def create_background():
    # Створюємо об'єкт вище екрана, щоб він плавно випливав
    bg = Actor('background_1', pos=(random.randint(40, WIDTH - 40), -100))
    bg.speed = random.uniform(0.5, 1.2)
    bg.image_variants = ['background_1', 'background_2', 'background_3', 'background_4']
    bg.image = random.choice(bg.image_variants)
    background_elements.append(bg)

# Оновлення анімації
def update_animation(actor, frame_duration=5):
    actor.frame_counter += 1
    if actor.frame_counter >= frame_duration:
        actor.frame_counter = 0
        actor.current_frame = (actor.current_frame + 1) % len(actor.animation_frames)
        actor.image = actor.animation_frames[actor.current_frame]

# Головна функція оновлення
def update():
    global game_state, press_start_counter, menu_blink_timer, water_scroll
    global background_scroll, lives, bombs, score
    
    if game_state == STATE_MENU:
        menu_blink_timer += 1
        press_start_counter = 0 if menu_blink_timer % 40 < 20 else 1
        return
    
    if game_state == STATE_GAME_OVER:
        if lives > 0 and keyboard.F1:
            game_state = STATE_PLAYING
            create_player()
            enemies.clear()
            shots.clear()
            explosions.clear()
            background_elements.clear()
            create_background() # Лише один при старті
        return
    
    # Оновлення гравця
    if player and game_state == STATE_PLAYING:
        if keyboard.left and player.x > 20: player.x -= 5
        if keyboard.right and player.x < WIDTH - 20: player.x += 5
        if keyboard.up and player.y > 100: player.y -= 5
        if keyboard.down and player.y < HEIGHT - 50: player.y += 5
        
        update_animation(player, 6)
        
        if keyboard.space:
            if not hasattr(player, 'shot_cooldown') or player.shot_cooldown <= 0:
                create_player_shot()
                player.shot_cooldown = 10
        if hasattr(player, 'shot_cooldown') and player.shot_cooldown > 0:
            player.shot_cooldown -= 1
        
        if keyboard.lctrl and bombs > 0:
            bombs -= 1
            for enemy in enemies[:]:
                create_explosion(enemy.x, enemy.y)
                enemies.remove(enemy)
                score += 100
            for shot in shots[:]:
                if shot.type == 'enemy': shots.remove(shot)
            try: sounds.cannon.play()
            except: pass

    # Створення ворогів
    if random.randint(0, 30) == 0 and game_state == STATE_PLAYING:
        create_enemy()
    
    # Оновлення ворогів
    for enemy in enemies[:]:
        enemy.y += enemy.speed
        enemy.shot_timer -= 1
        if enemy.shot_timer <= 0 and enemy.y > 80:
            create_enemy_shot(enemy)
            enemy.shot_timer = random.randint(80, 150)
        update_animation(enemy, 8)
        if enemy.y > HEIGHT + 20:
            enemies.remove(enemy)
        elif player and player.colliderect(enemy):
            create_explosion(player.x, player.y, is_player=True)
            create_explosion(enemy.x, enemy.y)
            lives -= 1
            enemies.remove(enemy)
            if lives <= 0: game_state = STATE_GAME_OVER
            else: player.pos = (WIDTH // 2, HEIGHT - 80)

    # Оновлення пострілів
    for shot in shots[:]:
        if shot.type == 'player':
            shot.y -= shot.speed
            if shot.y < -20: shots.remove(shot)
            else:
                for enemy in enemies[:]:
                    if shot.colliderect(enemy):
                        create_explosion(enemy.x, enemy.y)
                        enemies.remove(enemy)
                        if shot in shots: shots.remove(shot)
                        score += 100
                        break
        elif shot.type == 'enemy':
            shot.y += shot.speed
            if shot.y > HEIGHT + 20: shots.remove(shot)
            elif player and shot.colliderect(player):
                create_explosion(player.x, player.y, is_player=True)
                if shot in shots: shots.remove(shot)
                lives -= 1
                if lives <= 0: game_state = STATE_GAME_OVER
                else: player.pos = (WIDTH // 2, HEIGHT - 80)

    # Оновлення вибухів
    for explosion in explosions[:]:
        explosion.current_frame += 1
        if explosion.current_frame < len(explosion.frames):
            explosion.image = explosion.frames[explosion.current_frame]
        else:
            explosions.remove(explosion)
    
    # Прокрутка води
    water_scroll = (water_scroll + 1.5) % 48
    
    # --- ЛОГІКА ОДНОГО ФОНУ ---
    if len(background_elements) < 1:
        # Додаємо невелику паузу перед появою наступного зображення
        if random.randint(0, 100) < 20: 
            create_background()
    
    for bg in background_elements[:]:
        bg.y += bg.speed
        if bg.y > HEIGHT + 150: # Чекаємо, поки повністю вийде за межі
            background_elements.remove(bg)

# Обробка натискання клавіш
def on_key_down(key):
    global game_state
    if (game_state == STATE_MENU) or (game_state == STATE_GAME_OVER):
        if key == keys.RETURN or key == keys.SPACE:
            game_state = STATE_PLAYING
            create_player()
            background_elements.clear()
            create_background() # Лише один
            try:
                sounds.start.play()
                sounds.music_1.play(-1)
            except:
                pass
    elif game_state == STATE_PLAYING:
        if key == keys.SPACE:
            print("Shot")
            create_player_shot()

# Малювання гри
def draw():
    screen.fill((0, 67, 171))
    
    # Прокручувана вода
    for y in range(-1, (HEIGHT // 48) + 1): # По вертикалі
        for x in range(0, (WIDTH // 48) + 1): # По горизонталі (якщо картинка вузька)
            screen.blit('waterbgext', (x * 48, y * 48 + water_scroll))
    
    # Фонові елементи (малюємо їх під літаками)
    for bg in background_elements:
        bg.draw()
    
    for enemy in enemies: enemy.draw()
    for shot in shots: shot.draw()
    for explosion in explosions: explosion.draw()
    
    if player and game_state == STATE_PLAYING:
        player.draw()
    
    draw_hud()
    
    if game_state == STATE_MENU:
        screen.blit('menu', (0, 0))
        screen.blit(f'press_start_{press_start_counter + 1}', (80, 250))
    
    if game_state == STATE_GAME_OVER:
        screen.draw.text("GAME OVER", center=(WIDTH//2, HEIGHT//2 - 20), 
                        fontsize=36, color=(255, 50, 50), bold=True)
        screen.draw.text(f"SCORE: {score}", center=(WIDTH//2, HEIGHT//2 + 20), 
                        fontsize=24, color=(255, 255, 255))
        screen.draw.text("Press ENTER to restart", center=(WIDTH//2, HEIGHT//2 + 50), 
                        fontsize=20, color=(200, 200, 200))

# Малювання HUD
def draw_hud():
    screen.draw.text("PLAYER 1", (10, 5), fontsize=16, color=(255, 255, 255))
    screen.draw.text("HIGH SCORE", (187, 5), fontsize=16, color=(255, 215, 0))
    screen.draw.text(str(score), (10, 22), fontsize=18, color=(191, 191, 191))
    screen.draw.text(str(score), (187, 22), fontsize=18, color=(191, 191, 191))
    
    for i in range(bombs):
        screen.blit('p1_bomb', (255 + i * 20, HEIGHT - 25))
    for i in range(lives):
        screen.blit('p1_life', (10 + i * 28, HEIGHT - 25))

# Початковий запуск (лише один елемент)
create_background()

pgzrun.go()
