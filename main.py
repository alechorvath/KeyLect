import pygame
from pygame.locals import *
from sys import exit
import math
import random
import text
import time

pygame.init()
pygame.mixer.pre_init(44100, 16, 2, 4096)
pygame.mixer.set_num_channels(32)
pygame.mixer.init()

pygame.display.set_caption("KeyLect")
pygame.display.set_icon(pygame.image.load('assets/images/icon32.png'))
window = pygame.display.set_mode((1280, 720))
display = pygame.Surface((1920, 1080))
clock = pygame.time.Clock()

# VARIABLES
fullscreen = False

ts = 48

shop = False

# CLASSES
class Bullet:
    def __init__(self, pos, name, angle, speed):
        self.x, self.y = pos
        self.name = name
        self.angle = angle
        self.speed = speed

class Enemy:
    def __init__(self, pos, name, health, speed, key=False, burst_count=0, burst_rate=0):
        self.x, self.y = pos
        self.name = name
        self.health = health
        self.speed = speed
        self.key = key
        self.dir = 0
        self.last_shot = time.time() + random.randint(-25, 25)/100

        if name == 'demon':
            self.size = 30
            self.fire_rate = 1.5
        elif name == 'ice':
            self.size = 30
            self.fire_rate = 2
        elif name == 'demon_boss':
            self.size = 125
            self.fire_rate = 0.1
            self.burst = 0
            self.burst_count = burst_count
            self.burst_rate = burst_rate

class Chest:
    def __init__(self, pos, rot, item, count):
        self.x, self.y = pos
        self.rot = rot
        self.item = item
        self.count = count
        self.opened = False

class Item:
    def __init__(self, pos, name):
        self.x, self.y = pos
        self.name = name

        if name == 'coin':
            self.size = 10
        elif name == 'key':
            self.size = 20
        elif name == 'hp':
            self.size = 20

class Room:
    def __init__(self, pos, size, grid, dx):
        self.x, self.y = pos
        self.w, self.h = size
        self.grid = grid
        self.dx = dx

# FUNCTIONS
def load_image(path):
    image = pygame.image.load(f'assets/images/{path}').convert_alpha()
    return image

def scale_image(image, scale):
    return pygame.transform.scale(image, (image.get_width() * scale, image.get_height() * scale))

def render_image(image, pos, scroll=False, angle=None, centered=False):
    x, y = pos
    if scroll:
        x -= camera.x - 1920/2
        y -= camera.y - 1080/2
    if angle is not None:
        image = pygame.transform.rotate(image, angle)
        x -= image.get_width() / 2
        y -= image.get_height() / 2
    elif centered:
        x -= image.get_width() / 2
        y -= image.get_height() / 2
    display.blit(image, (x, y))

def load_sound(path, volume=1.0):
    sound = pygame.mixer.Sound(f'assets/audio/{path}')
    sound.set_volume(volume)
    return sound

def get_events():
    keys_down = mb_down = []
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            exit()
        elif event.type == KEYDOWN:
            keys_down.append(event.key)
        elif event.type == MOUSEBUTTONDOWN:
            mb_down.append(event.button)

    return keys_down, mb_down

def generate_room(cr):
    if cr == 0:
        w, h = 14, 14
    elif cr % 10 == 1 and cr != 1:
        w, h = 24, 24
    elif shop:
        w, h = 10, 10
    else:
        w, h = random.randint(10 + cr, 20 + cr), random.randint(10 + cr, 20 + cr)

    grid = [[1 for i in range(w)]]
    for i in range(h - 2):
        row = [1]
        row.extend([0 for i in range(w - 2)])
        row.append(1)
        grid.append(row)
    grid.append([1 for i in range(w)])

    if cr == 0:
        door_x = 6
        grid[0][door_x] = 2
        grid[0][door_x + 1] = 3
    elif shop:
        door_x = 4
        grid[0][door_x] = 2
        grid[0][door_x + 1] = 3

        grid[9][door_x] = 4
        grid[9][door_x + 1] = 5
    elif cr % 10 == 1 and cr != 1:
        door_x = 12
        grid[0][door_x] = 2
        grid[0][door_x + 1] = 3

        grid[23][door_x] = 4
        grid[23][door_x + 1] = 5
    else:
        door_x = random.randint(1, w - 3)
        grid[0][door_x] = 2
        grid[0][door_x + 1] = 3

        door_x = random.randint(1, w - 3)
        grid[h-1][door_x] = 4
        grid[h-1][door_x + 1] = 5

    return Room((-ts * w / 2, -ts * h / 2), (w, h), grid, door_x + 1)

def spawn_chests(cr, room):
    chests = []

    for c in range(random.randint(1, math.floor(cr/4) + 1)):
        if random.randint(0, 1) == 0:
            x = ((room.w - 3) * ts / 2) - 10
            rot = -90
        else:
            x = (-(room.w - 3) * ts / 2) + 10
            rot = 90
        y_limit = (room.h - 3) * ts // 2 - 16
        y = random.randint(-y_limit, y_limit)
        if random.randint(0, 2) == 0:
            chests.append(Chest((x, y), rot, 'hp', 1))
        else:
            chests.append(Chest((x, y), rot, 'coin', random.randint(4, 7)))

    return chests

def spawn_enemies(cr, room):
    enemies = []

    x_limit = (room.w - 3) * ts // 2
    y_limit = (room.h - 3) * ts // 2
    for e in range(random.randint(math.floor(cr/8) + 1, math.floor(cr/4) + 1)):
        x = random.randint(-x_limit, x_limit)
        y = random.randint(-y_limit, y_limit)
        if random.randint(0, 1) == 0:
            enemies.append(Enemy((x, y), 'demon', 20, random.randint(10, 20)/10))
        else:
            enemies.append(Enemy((x, y), 'ice', 20, random.randint(5, 10)/10))

    return enemies

def get_tile(room, pos):
    x, y = pos
    x += room.x
    y += room.y
    try:
        return room.grid[math.floor(y / ts)][math.floor(x / ts)]
    except IndexError:
        return 999

# LOOPS
def menu():
    # IMAGES
    smoke = load_image('smoke.png')
    title = load_image('title.png')
    title = scale_image(title, 0.33)

    # AUDIO
    menu_theme = load_sound('music/menu.wav', 0.25)

    # VARIABLES
    # ...

    menu_theme.play(-1)

    in_menu = True
    while in_menu:
        keys_down, mb_down = get_events()
        mouse = pygame.Vector2(pygame.mouse.get_pos())

        if K_SPACE in keys_down:
            in_menu = False

        global fullscreen, window
        if K_F11 in keys_down:
            if fullscreen:
                fullscreen = False
                window = pygame.display.set_mode((1280, 720))
            else:
                fullscreen = True
                window = pygame.display.set_mode((1920, 1080), FULLSCREEN)

        display.fill((0, 0, 0))
        c_smoke = scale_image(smoke, 1)
        b = int((255/10) - math.sin((time.time() - start_time) * 1) * 8)
        c_smoke.fill((b, b, b), special_flags=BLEND_RGB_MULT)
        display.blit(c_smoke, (1920 / 2 - smoke.get_width() / 2, 1080 / 2 - smoke.get_height() / 2))
        render_image(title, (1920/2, 1080 * 0.4 + math.sin(time.time() - start_time) * 10), centered=True)
        text.render(display, (255, 255, 255), "PRESS SPACE TO START", 'tales_of_scare_fx_filled.ttf', 32, (1920 / 2, 1080 * 0.7), centered=True)

        window.blit(pygame.transform.scale(display, window.get_size()), (0, 0))
        pygame.display.flip()

        clock.tick(60)

    # RUN AFTER LOOP
    menu_theme.stop()
    game()

def game():
    pygame.mixer.set_num_channels(32)
    pygame.mouse.set_visible(False)

    # IMAGES
    smoke = load_image('smoke.png')
    b = int(255/10)
    smoke.fill((b, b, b), special_flags=BLEND_RGB_MULT)
    player_img = pygame.transform.scale(load_image('player.png'), (120, 120))
    pistol = scale_image(load_image('weapons/pistol.png'), 0.15)
    bullet = scale_image(load_image('projectiles/bullet.png'), 0.15)
    heart = scale_image(load_image('ui/heart.png'), 0.2)
    heart_extra = scale_image(heart, 1)
    heart.fill((255, 20, 60), special_flags=BLEND_RGB_MULT)
    heart_extra.fill((0, 255, 255), special_flags=BLEND_RGB_MULT)
    heart_empty = scale_image(load_image('ui/heart_empty.png'), 0.2)
    demon = pygame.transform.scale(load_image('enemies/demon.png'), (100, 100))
    fireball = scale_image(load_image('projectiles/fireball.png'), 0.15)
    fireball_big = scale_image(load_image('projectiles/fireball.png'), 0.25)
    ice = pygame.transform.scale(load_image('enemies/ice.png'), (100, 100))
    shard = scale_image(load_image('projectiles/shard.png'), 0.15)
    demon_boss = pygame.transform.scale(load_image('enemies/demon_boss.png'), (250, 250))
    chest = scale_image(load_image('items/chest.png'), 0.15)
    chest_opened = scale_image(load_image('items/chest_opened.png'), 0.15)
    b = int(255/1.5)
    chest_opened.fill((b, b, b), special_flags=BLEND_RGB_MULT)
    coin = pygame.transform.scale(load_image('items/coin.png'), (100, 100))
    hp = pygame.transform.scale(load_image('items/hp.png'), (100, 100))
    key = scale_image(load_image('items/key.png'), 0.2)
    shop_table = scale_image(load_image('shop_table.png'), 0.4)
    shopkeeper = scale_image(load_image('shopkeeper.png'), 0.2)
    floor_tile = pygame.transform.scale(load_image('tiles/floor.png'), (ts, ts))
    door_left = pygame.transform.scale(load_image('tiles/door_left.png'), (ts, ts))
    door_right = pygame.transform.flip(door_left, True, False)
    door_old_left = pygame.transform.flip(door_left, False, True)
    b = int(255/2)
    door_old_left.fill((b, b, b), special_flags=BLEND_RGB_MULT)
    door_old_right = pygame.transform.flip(door_right, False, True)
    b = int(255/2)
    door_old_right.fill((b, b, b), special_flags=BLEND_RGB_MULT)
    cursor = scale_image(load_image('ui/cursor.png'), 2)

    # AUDIO
    main_theme = load_sound('music/main.wav', 0.2)
    combat_overlay = load_sound('music/combat_overlay.wav', 0.0)
    shop_theme = load_sound('music/shop.wav', 0.2)
    boss_theme = load_sound('music/boss.wav', 0.0)

    coin_sfx = load_sound('sfx/coin.wav', 0.5)
    coins_sfx = load_sound('sfx/coins.wav', 0.5)
    coins_drop_sfx = load_sound('sfx/coins_drop.mp3', 0.5)
    fireball_sfx = load_sound('sfx/fireball.wav', 0.2)
    heal_sfx = load_sound('sfx/heal.mp3', 0.5)
    key_drop_sfx = load_sound('sfx/key_drop.wav', 0.5)
    key_pickup_sfx = load_sound('sfx/key_pickup.wav', 0.5)
    locked_sfx = load_sound('sfx/locked.wav', 0.5)
    open_sfx = load_sound('sfx/open.wav', 0.5)
    pistol_sfx = load_sound('sfx/pistol.mp3', 0.33)
    player_hit_sfx = load_sound('sfx/player_hit.wav', 0.5)
    shard_sfx = load_sound('sfx/shard.wav', 0.5)
    failed = load_sound('sfx/failed.wav',0.25)

    # VARIABLES
    global camera
    camera = pygame.Vector2(0, 0)

    player = pygame.Vector2(0, 0)
    player_size = 64
    player_dir = 0

    health = 5
    max_health = 5

    game_over = False

    pistol_rate = 0.4
    pistol_wait = time.time()

    bullets = []

    enemies = []
    enemies.append(Enemy((0, -200), 'demon', 20, 0, key=True))

    chests = []

    items = []

    coins = 0

    has_key = False

    locked_time = time.time()

    cur_room = 0
    room = generate_room(cur_room)

    global shop
    shop = False

    score = 0

    cr_alpha = 255

    main_theme.play(-1)
    combat_overlay.play(-1)

    in_game = True
    while in_game:
        keys_down, mb_down = get_events()
        mouse = pygame.Vector2(pygame.mouse.get_pos())
        global window
        mouse.x *= display.get_width() / window.get_width()
        mouse.y *= display.get_height() / window.get_height()

        global fullscreen
        if K_F11 in keys_down:
            if fullscreen:
                fullscreen = False
                window = pygame.display.set_mode((1280, 720))
            else:
                fullscreen = True
                window = pygame.display.set_mode((1920, 1080), FULLSCREEN)

        if shop:
            if K_q in keys_down:
                if coins >= 10 and health < 5:
                    coins -= 10
                    coins_drop_sfx.play()
                    health += 1
                    heal_sfx.play()
                else:
                    failed.play()
            if K_e in keys_down:
                if coins >= 20 and health >= 5 and health < 10:
                    coins -= 20
                    coins_drop_sfx.play()
                    health += 1
                    if health > max_health:
                        max_health = health
                    heal_sfx.play()
                else:
                    failed.play()
            if K_r in keys_down:
                if coins >= 75 and round(pistol_rate, 2) > 0.1:
                    coins -= 75
                    coins_drop_sfx.play()
                    pistol_rate -= 0.1
                    heal_sfx.play()
                else:
                    failed.play()
        if game_over and K_SPACE in keys_down:
            in_game = False

        pressed = pygame.key.get_pressed()
        if not game_over:
            if pressed[K_w]:
                player.y -= 6
                if get_tile(room, (player.x, player.y)) in (2, 3):
                    if has_key:
                        has_key = False
                        open_sfx.play()
                        cur_room += 1
                        score += 100
                        if cur_room % 5 == 0 and cur_room != 0:
                            shop = True
                            main_theme.stop()
                            combat_overlay.stop()
                            shop_theme.play(-1)
                        else:
                            cr_alpha = 255
                        if cur_room % 5 == 1 and cur_room != 1:
                            shop = False
                            shop_theme.stop()
                            main_theme.play(-1)
                            combat_overlay.play(-1)
                        room = generate_room(cur_room)
                        enemies.clear()
                        bullets.clear()
                        chests.clear()
                        items.clear()
                        if cur_room % 10 == 1 and cur_room != 1:
                            enemies.append(Enemy((0, 0), 'demon_boss', 100 + ((cur_room - 1) * 10), 2,
                                           key=True, burst_count=2 + (cur_room-1)/10, burst_rate=1.1 - (cur_room-1)/100))
                            main_theme.stop()
                            combat_overlay.stop()
                            boss_theme.play(-1)
                        elif shop:
                            has_key = True
                        else:
                            chests = spawn_chests(cur_room, room)
                            enemies = spawn_enemies(cur_room, room)
                            if random.randint(0, 1) == 0:
                                chests[random.randint(0, len(chests) - 1)].item = 'key'
                            else:
                                enemies[random.randint(0, len(enemies) - 1)].key = True
                        if cur_room % 10 == 2 and cur_room != 2:
                            boss_theme.stop()
                            main_theme.play(-1)
                            combat_overlay.play(-1)
                        player.x, player.y = -(len(room.grid[0]) * ts) / 2 + (room.dx * ts), (len(room.grid) - 3) * ts / 2
                        camera = pygame.Vector2(player.x, player.y)
                    else:
                        if time.time() - locked_time >= 1:
                            locked_sfx.play()
                            locked_time = time.time()
                        while get_tile(room, (player.x, player.y)) > 0:
                            player.y += 1
                else:
                    while get_tile(room, (player.x, player.y)) > 0:
                        player.y += 1
            if pressed[K_a]:
                player.x -= 6
                while get_tile(room, (player.x, player.y)) > 0:
                    player.x += 1
            if pressed[K_s]:
                player.y += 6
                while get_tile(room, (player.x, player.y)) > 0:
                    player.y -= 1
            if pressed[K_d]:
                player.x += 6
                while get_tile(room, (player.x, player.y)) > 0:
                    player.x -= 1

            if pygame.mouse.get_pressed()[0] and time.time() - pistol_wait > pistol_rate:
                bullets.append(Bullet((player.x + math.sin(player_dir) * 70,
                                       player.y + math.cos(player_dir) * 70), 'bullet', player_dir, 24))
                pistol_sfx.play()
                pistol_wait = time.time()

            target = pygame.Vector2(mouse.x + camera.x - 1920/2, mouse.y + camera.y - 1080/2)
            start = pygame.Vector2(player.x, player.y)
            player_dir = -math.atan2(target.y - start.y, target.x - start.x) + math.radians(90)

        camera.x += (player.x - camera.x) / 24
        camera.y += (player.y - camera.y) / 24

        display.fill((0, 0, 0))
        display.blit(smoke, (1920/2 - smoke.get_width()/2 - camera.x/8, 1080/2 - smoke.get_height()/2 - camera.y/8))
        top = []
        y = room.y
        for row in room.grid:
            x = room.x
            for tile in row:
                cx, cy = x - camera.x + 1920/2, y - camera.y + 1080/2
                if tile == 0:
                    render_image(floor_tile, (x, y), scroll=True)
                elif tile == 1:
                    top.append(['wall', pygame.Rect(cx, cy, ts, ts)])
                elif tile == 2:
                    render_image(floor_tile, (cx, cy))
                    top.append(['door_left', pygame.Rect(cx, cy, ts, ts)])
                elif tile == 3:
                    render_image(floor_tile, (cx, cy))
                    top.append(['door_right', pygame.Rect(cx, cy, ts, ts)])
                elif tile == 4:
                    render_image(floor_tile, (cx, cy))
                    top.append(['door_old_left', pygame.Rect(cx, cy, ts, ts)])
                elif tile == 5:
                    render_image(floor_tile, (cx, cy))
                    top.append(['door_old_right', pygame.Rect(cx, cy, ts, ts)])
                x += ts
            y += ts
        for i, b in enumerate(bullets):
            b.x += math.sin(b.angle) * b.speed
            b.y += math.cos(b.angle) * b.speed
            if b.name != 'bullet':
                if math.dist((player.x, player.y), (b.x, b.y)) <= player_size:
                    health -= 1
                    if max_health > 5:
                        max_health -= 1
                    if health <= 0:
                        game_over = True
                        pygame.mixer.set_num_channels(0)
                    player_hit_sfx.play()
                    bullets.pop(i)
            if get_tile(room, (b.x, b.y)) > 0:
                bullets.pop(i)

            if b.name == 'bullet':
                bullet_img = bullet
            elif b.name == 'fireball':
                bullet_img = fireball
            elif b.name == 'fireball_big':
                bullet_img = fireball_big
            elif b.name == 'shard':
                bullet_img = shard
            render_image(bullet_img, (b.x, b.y), scroll=True, angle=math.degrees(b.angle))
        for c in chests:
            if math.dist((player.x, player.y), (c.x, c.y)) <= player_size:
                if not c.opened:
                    if c.item == 'coin':
                        coins += c.count
                        coins_sfx.play()
                    elif c.item == 'key':
                        has_key = True
                        key_pickup_sfx.play()
                    elif c.item == 'hp':
                        if health < 5:
                            health += 1
                        heal_sfx.play()
                    score += 10
                c.opened = True
            if c.opened:
                render_image(chest_opened, (c.x, c.y), scroll=True, angle=c.rot)
            else:
                render_image(chest, (c.x, c.y), scroll=True, angle=c.rot)
        for i, item in enumerate(items):
            if item.name == 'coin':
                item_img = coin
            elif item.name == 'key':
                item_img = key
            elif item.name == 'hp':
                item_img = hp
            if math.dist((item.x, item.y), (player.x, player.y)) <= item.size + player_size/2:
                if item.name == 'coin':
                    coins += 1
                    coin_sfx.play()
                elif item.name == 'key':
                    has_key = True
                    key_pickup_sfx.play()
                elif item.name == 'hp':
                    if health < 5:
                        health += 1
                    heal_sfx.play()
                items.pop(i)
            rx, ry = item.x, item.y
            if item.name == 'key':
                ry += math.sin((time.time() - start_time) * 4) * 6
            render_image(item_img, (rx, ry), scroll=True, centered=True)
            # pygame.draw.circle(display, (0, 255, 0), (item.x - camera.x + 1920/2, item.y - camera.y + 1080/2), item.size)
        for e, enemy in enumerate(enemies):
            target = pygame.Vector2(player.x, player.y)
            start = pygame.Vector2(enemy.x, enemy.y)
            enemy.dir = -math.atan2(target.y - start.y, target.x - start.x) + math.radians(90)
            enemy.x += math.sin(enemy.dir) * enemy.speed
            enemy.y += math.cos(enemy.dir) * enemy.speed
            if time.time() - enemy.last_shot >= enemy.fire_rate:
                ls_offset = 0
                if enemy.name == 'demon':
                    bullets.append(Bullet((enemy.x, enemy.y), 'fireball', enemy.dir, 5))
                    fireball_sfx.play()
                elif enemy.name == 'ice':
                    bullets.append(Bullet((enemy.x, enemy.y), 'shard', enemy.dir, 10))
                    shard_sfx.play()
                elif enemy.name == 'demon_boss':
                    bullets.append(Bullet((enemy.x, enemy.y), 'fireball_big', enemy.dir, 10))
                    enemy.burst += 1
                    if enemy.burst == enemy.burst_count:
                        ls_offset = enemy.burst_rate
                        enemy.burst = 0
                    fireball_sfx.play()
                enemy.last_shot = time.time() + ls_offset
            for i, b in enumerate(bullets):
                if b.name == 'bullet':
                    if math.dist((enemy.x, enemy.y), (b.x, b.y)) <= enemy.size:
                        enemy.health -= 10
                        score += 25
                        if enemy.health <= 0:
                            if enemy.name == 'demon_boss':
                                for c in range(random.randint(25, 45)):
                                    items.append(Item((enemy.x + random.randint(-90, 90), enemy.y + random.randint(-90, 90)), 'coin'))
                                    coins_drop_sfx.play()
                                items.append(Item((enemy.x, enemy.y), 'key'))
                                key_drop_sfx.play()
                            elif enemy.key:
                                items.append(Item((enemy.x, enemy.y), 'key'))
                                key_drop_sfx.play()
                            else:
                                if enemy.name == 'demon':
                                    if random.randint(0, 4) == 0:
                                        items.append(Item((enemy.x, enemy.y), 'hp'))
                                    else:
                                        for c in range(random.randint(1, 2)):
                                            items.append(Item((enemy.x, enemy.y), 'coin'))
                                        coins_drop_sfx.play()
                                elif enemy.name == 'ice':
                                    if random.randint(0, 4) == 0:
                                        items.append(Item((enemy.x + random.randint(-30, 30), enemy.y + random.randint(0, 0)), 'hp'))
                                    else:
                                        for c in range(random.randint(1, 3)):
                                            items.append(Item((enemy.x + random.randint(-30, 30), enemy.y + random.randint(-30, 30)), 'coin'))
                                        coins_drop_sfx.play()
                            enemies.pop(e)
                            score += 50
                        bullets.pop(i)
            if enemy.name == 'demon':
                enemy_img = demon
            elif enemy.name == 'ice':
                enemy_img = ice
            elif enemy.name == 'demon_boss':
                enemy_img = demon_boss
            render_image(enemy_img, (enemy.x, enemy.y), scroll=True, angle=math.degrees(enemy.dir))
            # pygame.draw.circle(display, (255, 0, 0), (enemy.x - camera.x + 1920 / 2, enemy.y - camera.y + 1080 / 2), enemy.size)
        if len(enemies) > 0:
            mt_vol = 0.2
            co_vol = 0.2
            bt_vol = 0.2
        else:
            mt_vol = 0.075
            co_vol = 0.0
            bt_vol = 0.0
        main_theme.set_volume(mt_vol)
        combat_overlay.set_volume(co_vol)
        boss_theme.set_volume(bt_vol)
        render_image(pistol, (player.x + math.sin(player_dir) * 56, player.y + math.cos(player_dir) * 56), scroll=True, angle=math.degrees(player_dir))
        render_image(player_img, (player.x, player.y), scroll=True, angle=math.degrees(player_dir))
        # pygame.draw.circle(display, (255, 255, 255), (player.x - camera.x + 1920/2, player.y - camera.y + 1080/2), player_size / 2)
        if shop:
            render_image(shop_table, (80, 0), scroll=True, angle=-90)
            render_image(shopkeeper, (140, 0), scroll=True, angle=-90)
        for tile in top:
            if tile[0] == 'wall':
                pygame.draw.rect(display, (41, 18, 5), tile[1])
            elif tile[0] == 'door_left':
                render_image(door_left, (tile[1].x, tile[1].y))
            elif tile[0] == 'door_right':
                render_image(door_right, (tile[1].x, tile[1].y))
            elif tile[0] == 'door_old_left':
                render_image(door_old_left, (tile[1].x, tile[1].y))
            elif tile[0] == 'door_old_right':
                render_image(door_old_right, (tile[1].x, tile[1].y))
        if not game_over:
            text.render(display, (255, 255, 255), str(cur_room), 'tales_of_scare_fx.ttf', 128, (1920 / 2, 1080 / 8), alpha=cr_alpha, centered=True)
            cr_alpha -= 255/100
            if cr_alpha < 0:
                cr_alpha = 0
            for h in range(max_health):
                if h >= health:
                    heart_img = heart_empty
                else:
                    heart_img = heart
                if h >= 5:
                    heart_img = heart_extra
                render_image(heart_img, (45 + 60 * h, 50), centered=True)
            render_image(coin, (45, 50 + 90), centered=True)
            key_img = scale_image(key, 0.66)
            if not has_key:
                b = int(255/2)
                key_img.fill((b, b, b), special_flags=BLEND_RGB_MULT)
            render_image(key_img, (45, 110 + 90), angle=-90)
            text.render(display, (255, 255, 255), str(coins), 'font.ttf', 48, (80, 15 + 90))
        if shop:
            text.render(display, (255, 255, 255), "SHOP", 'burnstown_dam.ttf', 128, (1920/2, 1080/10), centered=True)
            text.render(display, (255, 255, 255), "[Q] +1 Heart (10C)", 'burnstown_dam.ttf', 48, (1920 / 2, 1080 / 5), centered=True)
            text.render(display, (255, 255, 255), "[E] +1 Extra Heart (20c)", 'burnstown_dam.ttf', 48, (1920 / 2, 1080 / 5 + 48), centered=True)
            text.render(display, (255, 255, 255), "[R] Pistol Upgrade (75c)", 'burnstown_dam.ttf', 48, (1920 / 2, 1080 / 5 + 48*2), centered=True)
        if game_over:
            text.render(display, (255, 0, 0), "GAME OVER", 'tales_of_scare_fx_filled.ttf', 192, (1920 / 2, 1080 * 0.35), centered=True)
            text.render(display, (255, 255, 255), f"SCORE: {score}", 'tales_of_scare_fx_filled.ttf', 64, (1920 / 2, 1080 * 0.65), centered=True)
            text.render(display, (255, 255, 255), f"PRESS SPACE TO RESTART", 'tales_of_scare_fx_filled.ttf', 32, (1920 / 2, 1080 * 0.75), centered=True)
        else:
            text.render(display, (255, 255, 255), str(score), 'tales_of_scare_fx_filled.ttf', 32,
                        (24, 1080 - 80), alpha=255 / 4)
        render_image(cursor, (mouse.x, mouse.y), centered=True)

        window.blit(pygame.transform.scale(display, window.get_size()), (0, 0))
        pygame.display.flip()

        clock.tick(60)

    # RUN AFTER LOOP
    game()

if __name__ == "__main__":
    start_time = time.time()
    menu()
