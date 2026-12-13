import tkinter as tk
import math
import random
import time
WIDTH = 1100
HEIGHT = 700
FPS = 30
PLAYER_SPEED = 6
BULLET_SPEED = 13
MAX_PLAYER_HP = 100
root = tk.Tk()
root.title("SHADOW ARENA")
root.geometry(f"{WIDTH}x{HEIGHT}")
root.resizable(False, False)
root.configure(bg="#090b10")
canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg="#0b0f16",
    highlightthickness=0
)
canvas.pack()
keys = set()
mouse_x = WIDTH // 2
mouse_y = HEIGHT // 2
mouse_down = False
running = True
paused = False
game_over = False
score = 0
wave = 1
kills = 0
player_hp = MAX_PLAYER_HP
last_time = time.time()
shoot_timer = 0
enemy_spawn_timer = 0
enemies = []
bullets = []
particles = []
floating_texts = []
player = {
    "x": WIDTH // 2,
    "y": HEIGHT // 2,
    "radius": 18,
    "speed": PLAYER_SPEED,
    "hp": MAX_PLAYER_HP,
    "fire_rate": 0.16,
    "damage": 25
}
def distance(x1, y1, x2, y2):
    return math.sqrt(
        (x2 - x1) ** 2 +
        (y2 - y1) ** 2
    )
def normalize(dx, dy):
    length = math.sqrt(dx * dx + dy * dy)
    if length == 0:
        return 0, 0
    return dx / length, dy / length
def clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))
def create_particles(x, y, amount=12):
    for _ in range(amount):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1, 5)
        particles.append({
            "x": x,
            "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": random.randint(15, 35),
            "size": random.randint(2, 5)
        })
def update_particles():
    for particle in particles[:]:
        particle["x"] += particle["vx"]
        particle["y"] += particle["vy"]
        particle["vx"] *= 0.94
        particle["vy"] *= 0.94
        particle["life"] -= 1
        if particle["life"] <= 0:
            particles.remove(particle)
def draw_particles():
    for p in particles:
        size = p["size"]
        canvas.create_oval(
            p["x"] - size,
            p["y"] - size,
            p["x"] + size,
            p["y"] + size,
            fill="#8fdcff",
            outline=""
        )
def floating_text(x, y, text):
    floating_texts.append({
        "x": x,
        "y": y,
        "text": text,
        "life": 35
    })
def update_floating_texts():
    for item in floating_texts[:]:
        item["y"] -= 1
        item["life"] -= 1
        if item["life"] <= 0:
            floating_texts.remove(item)
def draw_floating_texts():
    for item in floating_texts:
        canvas.create_text(
            item["x"],
            item["y"],
            text=item["text"],
            fill="#ffffff",
            font=("Arial", 13, "bold")
        )
def spawn_enemy():
    side = random.randint(0, 3)
    if side == 0:
        x = random.randint(0, WIDTH)
        y = -40

    elif side == 1:
        x = WIDTH + 40
        y = random.randint(0, HEIGHT)
    elif side == 2:
        x = random.randint(0, WIDTH)
        y = HEIGHT + 40
    else:
        x = -40
        y = random.randint(0, HEIGHT)
    enemy_type = random.random()
    if enemy_type < 0.70:
        enemy = {
            "x": x,
            "y": y,
            "radius": 17,
            "speed": random.uniform(1.5, 2.5) + wave * 0.05,
            "hp": 50 + wave * 5,
            "max_hp": 50 + wave * 5,
            "damage": 8,
            "color": "#d84b55",
            "type": "normal"
        }
    elif enemy_type < 0.92:
        enemy = {
            "x": x,
            "y": y,
            "radius": 12,
            "speed": random.uniform(3.0, 4.0),
            "hp": 25 + wave * 2,
            "max_hp": 25 + wave * 2,
            "damage": 5,
            "color": "#f0a64a",
            "type": "fast"
        }
    else:
        enemy = {
            "x": x,
            "y": y,
            "radius": 27,
            "speed": random.uniform(0.8, 1.2),
            "hp": 180 + wave * 15,
            "max_hp": 180 + wave * 15,
            "damage": 18,
            "color": "#9147d8",
            "type": "tank"
        }
    enemies.append(enemy)
def spawn_boss():
    enemy = {
        "x": WIDTH // 2,
        "y": -70,
        "radius": 48,
        "speed": 0.8,
        "hp": 1000 + wave * 100,
        "max_hp": 1000 + wave * 100,
        "damage": 25,
        "color": "#e33a8f",
        "type": "boss"
    }
    enemies.append(enemy)
def shoot():
    global shoot_timer
    if shoot_timer > 0:
        return
    dx = mouse_x - player["x"]
    dy = mouse_y - player["y"]
    nx, ny = normalize(dx, dy)
    if nx == 0 and ny == 0:
        return
    bullets.append({
        "x": player["x"] + nx * 24,
        "y": player["y"] + ny * 24,
        "vx": nx * BULLET_SPEED,
        "vy": ny * BULLET_SPEED,
        "damage": player["damage"],
        "life": 60
    })
    create_particles(
        player["x"] + nx * 22,
        player["y"] + ny * 22,
        4
    )
    shoot_timer = player["fire_rate"]
def update_player(dt):
    dx = 0
    dy = 0
    if "w" in keys:
        dy -= 1
    if "s" in keys:
        dy += 1
    if "a" in keys:
        dx -= 1
    if "d" in keys:
        dx += 1
    nx, ny = normalize(dx, dy)
    player["x"] += nx * player["speed"]
    player["y"] += ny * player["speed"]
    player["x"] = clamp(
        player["x"],
        player["radius"],
        WIDTH - player["radius"]
    )
    player["y"] = clamp(
        player["y"],
        player["radius"],
        HEIGHT - player["radius"]
    )
def update_bullets():
    global score, kills
    for bullet in bullets[:]:
        bullet["x"] += bullet["vx"]
        bullet["y"] += bullet["vy"]
        bullet["life"] -= 1
        remove_bullet = False
        if (
            bullet["x"] < -30 or
            bullet["x"] > WIDTH + 30 or
            bullet["y"] < -30 or
            bullet["y"] > HEIGHT + 30
        ):
            remove_bullet = True
        for enemy in enemies[:]:
            if distance(
                bullet["x"],
                bullet["y"],
                enemy["x"],
                enemy["y"]
            ) < enemy["radius"] + 5:
                enemy["hp"] -= bullet["damage"]
                create_particles(
                    bullet["x"],
                    bullet["y"],
                    5
                )
                floating_text(
                    enemy["x"],
                    enemy["y"] - enemy["radius"] - 8,
                    f"-{bullet['damage']}"
                )
                remove_bullet = True
                if enemy["hp"] <= 0:
                    if enemy["type"] == "boss":
                        score += 1000
                        kills += 10
                        floating_text(
                            enemy["x"],
                            enemy["y"],
                            "BOSS DEFEATED!"
                        )
                    elif enemy["type"] == "tank":
                        score += 100
                        kills += 2
                    elif enemy["type"] == "fast":
                        score += 75
                        kills += 1
                    else:
                        score += 50
                        kills += 1

                    create_particles(
                        enemy["x"],
                        enemy["y"],
                        25
                    )
                    enemies.remove(enemy)
                break
        if remove_bullet or bullet["life"] <= 0:
            if bullet in bullets:
                bullets.remove(bullet)
def update_enemies():
    global player_hp, game_over
    for enemy in enemies[:]:
        dx = player["x"] - enemy["x"]
        dy = player["y"] - enemy["y"]
        nx, ny = normalize(dx, dy)
        enemy["x"] += nx * enemy["speed"]
        enemy["y"] += ny * enemy["speed"]
        d = distance(
            enemy["x"],
            enemy["y"],
            player["x"],
            player["y"]
        )
        if d < enemy["radius"] + player["radius"]:
            player_hp -= enemy["damage"] * 0.025
            enemy["x"] -= nx * 3
            enemy["y"] -= ny * 3
            create_particles(
                player["x"],
                player["y"],
                1
            )
            if player_hp <= 0:
                player_hp = 0
                game_over = True
def update_wave():
    global wave
    target_wave = 1 + kills // 10
    if target_wave > wave:
        wave = target_wave
        floating_text(
            WIDTH // 2,
            100,
            f"WAVE {wave}"
        )
        if wave % 5 == 0:
            spawn_boss()
def draw_background():
    canvas.delete("all")
    canvas.create_rectangle(
        0,
        0,
        WIDTH,
        HEIGHT,
        fill="#080b11",
        outline=""
    )
    grid_size = 50
    for x in range(0, WIDTH, grid_size):
        canvas.create_line(
            x,
            0,
            x,
            HEIGHT,
            fill="#111925"
        )
    for y in range(0, HEIGHT, grid_size):
        canvas.create_line(
            0,
            y,
            WIDTH,
            y,
            fill="#111925"
        )
    canvas.create_rectangle(
        18,
        18,
        WIDTH - 18,
        HEIGHT - 18,
        outline="#26384d",
        width=2
    )
def draw_player():
    x = player["x"]
    y = player["y"]
    r = player["radius"]
    canvas.create_oval(
        x - r - 8,
        y - r - 8,
        x + r + 8,
        y + r + 8,
        outline="#245c8a",
        width=2
    )
    canvas.create_oval(
        x - r,
        y - r,
        x + r,
        y + r,
        fill="#36a8ff",
        outline="#d9f3ff",
        width=2
    )
    dx = mouse_x - x
    dy = mouse_y - y
    nx, ny = normalize(dx, dy)
    canvas.create_line(
        x,
        y,
        x + nx * 28,
        y + ny * 28,
        fill="#ffffff",
        width=3
    )
def draw_enemies():
    for enemy in enemies:
        x = enemy["x"]
        y = enemy["y"]
        r = enemy["radius"]
        canvas.create_oval(
            x - r - 5,
            y - r - 5,
            x + r + 5,
            y + r + 5,
            outline="#321c42"
        )
        canvas.create_oval(
            x - r,
            y - r,
            x + r,
            y + r,
            fill=enemy["color"],
            outline="#ffffff",
            width=1
        )
        if enemy["type"] != "tank":
            canvas.create_oval(
                x - r * 0.45,
                y - r * 0.25,
                x - r * 0.15,
                y + r * 0.05,
                fill="#ffffff",
                outline=""
            )
            canvas.create_oval(
                x + r * 0.15,
                y - r * 0.25,
                x + r * 0.45,
                y + r * 0.05,
                fill="#ffffff",
                outline=""
            )
        bar_width = r * 2
        health_ratio = max(
            0,
            enemy["hp"] / enemy["max_hp"]
        )
        canvas.create_rectangle(
            x - bar_width / 2,
            y - r - 12,
            x + bar_width / 2,
            y - r - 7,
            fill="#281b22",
            outline=""
        )
        canvas.create_rectangle(
            x - bar_width / 2,
            y - r - 12,
            x - bar_width / 2 +
            bar_width * health_ratio,
            y - r - 7,
            fill="#55e37c",
            outline=""
        )
def draw_bullets():
    for bullet in bullets:
        canvas.create_oval(
            bullet["x"] - 4,
            bullet["y"] - 4,
            bullet["x"] + 4,
            bullet["y"] + 4,
            fill="#ffe66d",
            outline=""
        )
def draw_hud():
    canvas.create_rectangle(
        30,
        30,
        350,
        130,
        fill="#0d131d",
        outline="#27394d",
        width=2
    )
    canvas.create_text(
        50,
        52,
        text="SHADOW ARENA",
        anchor="w",
        fill="#ffffff",
        font=("Arial", 20, "bold")
    )
    canvas.create_text(
        50,
        84,
        text=f"SCORE  {score}",
        anchor="w",
        fill="#75caff",
        font=("Arial", 15, "bold")
    )
    canvas.create_text(
        190,
        84,
        text=f"WAVE  {wave}",
        anchor="w",
        fill="#f2c75c",
        font=("Arial", 15, "bold")
    )
    canvas.create_text(
        50,
        110,
        text=f"KILLS  {kills}",
        anchor="w",
        fill="#d7dce4",
        font=("Arial", 13)
    )
    bar_x = WIDTH - 300
    bar_y = 40
    bar_w = 240
    bar_h = 24
    canvas.create_text(
        bar_x,
        bar_y - 10,
        text="HEALTH",
        anchor="sw",
        fill="#ffffff",
        font=("Arial", 12, "bold")
    )
    canvas.create_rectangle(
        bar_x,
        bar_y,
        bar_x + bar_w,
        bar_y + bar_h,
        fill="#26151a",
        outline="#52252c"
    )
    ratio = player_hp / MAX_PLAYER_HP
    canvas.create_rectangle(
        bar_x,
        bar_y,
        bar_x + bar_w * ratio,
        bar_y + bar_h,
        fill="#e64c5c",
        outline=""
    )
    canvas.create_text(
        bar_x + bar_w / 2,
        bar_y + bar_h / 2,
        text=f"{int(player_hp)} / {MAX_PLAYER_HP}",
        fill="#ffffff",
        font=("Arial", 11, "bold")
    )
    canvas.create_text(
        WIDTH // 2,
        HEIGHT - 27,
        text="W A S D  MOVE     |     MOUSE  AIM     |     LEFT CLICK  FIRE     |     P  PAUSE     |     ESC  EXIT",
        fill="#68788b",
        font=("Arial", 11)
    )
def draw_pause():
    canvas.create_rectangle(
        0,
        0,
        WIDTH,
        HEIGHT,
        fill="#05070b",
        stipple="gray50",
        outline=""
    )
    canvas.create_text(
        WIDTH // 2,
        HEIGHT // 2 - 30,
        text="PAUSED",
        fill="#ffffff",
        font=("Arial", 52, "bold")
    )
    canvas.create_text(
        WIDTH // 2,
        HEIGHT // 2 + 35,
        text="Press P to continue",
        fill="#8aa0b8",
        font=("Arial", 17)
    )
def draw_game_over():
    canvas.create_rectangle(
        0,
        0,
        WIDTH,
        HEIGHT,
        fill="#05070b",
        stipple="gray50",
        outline=""
    )
    canvas.create_text(
        WIDTH // 2,
        HEIGHT // 2 - 90,
        text="GAME OVER",
        fill="#e65361",
        font=("Arial", 60, "bold")
    )
    canvas.create_text(
        WIDTH // 2,
        HEIGHT // 2 - 15,
        text=f"SCORE  {score}",
        fill="#ffffff",
        font=("Arial", 25, "bold")
    )
    canvas.create_text(
        WIDTH // 2,
        HEIGHT // 2 + 25,
        text=f"WAVE  {wave}     KILLS  {kills}",
        fill="#9bb0c7",
        font=("Arial", 16)
    )
    canvas.create_text(
        WIDTH // 2,
        HEIGHT // 2 + 85,
        text="Press R to restart",
        fill="#f2c75c",
        font=("Arial", 18, "bold")
    )
    canvas.create_text(
        WIDTH // 2,
        HEIGHT // 2 + 120,
        text="Press ESC to exit",
        fill="#66788d",
        font=("Arial", 13)
    )
def reset_game():
    global score
    global wave
    global kills
    global player_hp
    global game_over
    global paused
    global enemies
    global bullets
    global particles
    global floating_texts
    score = 0
    wave = 1
    kills = 0
    player_hp = MAX_PLAYER_HP
    player["x"] = WIDTH // 2
    player["y"] = HEIGHT // 2
    player["hp"] = MAX_PLAYER_HP
    enemies = []
    bullets = []
    particles = []
    floating_texts = []
    game_over = False
    paused = False
def key_press(event):
    key = event.keysym.lower()
    keys.add(key)
    if key == "p" and not game_over:
        global paused
        paused = not paused
    if key == "r" and game_over:
        reset_game()
    if key == "escape":
        root.destroy()
def key_release(event):
    key = event.keysym.lower()
    if key in keys:
        keys.remove(key)
def mouse_move(event):
    global mouse_x
    global mouse_y
    mouse_x = event.x
    mouse_y = event.y
def mouse_press(event):
    global mouse_down
    if event.num == 1:
        mouse_down = True
def mouse_release(event):
    global mouse_down
    if event.num == 1:
        mouse_down = False
def game_loop():
    global last_time
    global shoot_timer
    global enemy_spawn_timer
    current_time = time.time()
    dt = current_time - last_time
    last_time = current_time
    dt = min(dt, 0.1)
    if not paused and not game_over:
        update_player(dt)
        if mouse_down:
            shoot()
        shoot_timer -= dt
        if shoot_timer < 0:
            shoot_timer = 0
        update_bullets()
        update_enemies()
        update_particles()
        update_floating_texts()
        update_wave()
        enemy_spawn_timer -= dt
        spawn_delay = max(
            0.30,
            1.20 - wave * 0.035
        )
        if enemy_spawn_timer <= 0:
            spawn_enemy()
            if wave >= 4 and random.random() < 0.20:
                spawn_enemy()
            enemy_spawn_timer = spawn_delay
    else:
        update_particles()
        update_floating_texts()
    draw_background()
    draw_particles()
    draw_bullets()
    draw_enemies()
    draw_player()
    draw_floating_texts()
    draw_hud()
    if paused and not game_over:
        draw_pause()
    if game_over:
        draw_game_over()

    root.after(
        int(1000 / FPS),
        game_loop
    )
root.bind("<KeyPress>", key_press)
root.bind("<KeyRelease>", key_release)
canvas.bind(
    "<Motion>",
    mouse_move
)
canvas.bind(
    "<ButtonPress-1>",
    mouse_press
)
canvas.bind(
    "<ButtonRelease-1>",
    mouse_release
)
canvas.focus_set()
game_loop()
root.mainloop()
