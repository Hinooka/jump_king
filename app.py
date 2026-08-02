import pygame
import sys

# 初期化と画面設定
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Jump King Style - Redcrown Woods")
clock = pygame.time.Clock()

# フォントの設定
font = pygame.font.SysFont("arial", 28, bold=True)
clear_font = pygame.font.SysFont("arial", 60, bold=True)

# カラーパレット
BG_FOREST_LOWER = (18, 38, 25)  # 下層
BG_FOREST_UPPER = (35, 25, 30)  # 中層
BG_BABE_TOP = (50, 30, 60)  # 最上層
LEAF_TOP_COLOR = (76, 175, 80)  # 本物の足場上面
WOOD_TRUNK_COLOR = (46, 125, 50)  # 本物の足場側面
TRAP_COLOR = (120, 150, 110)  # 偽の足場（見た目は本物そっくり）
TEXT_COLOR = (255, 255, 255)
BABE_COLOR = (255, 215, 0)  # 姫（ゴールド）


# プレイヤー初期化関数
def reset_game():
    global player, pos_x, pos_y, vx, vy, is_grounded, charging, charge_frame, current_map_idx, game_cleared
    player = pygame.Rect(100, 500, 30, 40)
    pos_x = float(player.x)
    pos_y = float(player.y)
    vx, vy = 0.0, 0.0
    is_grounded = False
    charging = False
    charge_frame = 0
    current_map_idx = 0
    game_cleared = False


# ジャンプの設定
MIN_FRAME = 1
MAX_FRAME = 36
GRAVITY = 0.8
WALK_SPEED = 3.5

# --- エリア（マップ）データ ---
# (Rect, is_trap) : True だとすり抜ける「偽の足場」
map_0 = {
    "bg": BG_FOREST_LOWER,
    "name": "Redcrown Woods - Entrance",
    "platforms": [
        (pygame.Rect(0, 550, 800, 50), False),
        (pygame.Rect(100, 440, 180, 20), False),
        (pygame.Rect(400, 360, 220, 20), True),  # ★ 偽の足場！(ショートカットに見えて落ちる)
        (pygame.Rect(150, 260, 160, 20), False),
        (pygame.Rect(450, 160, 180, 20), False),
    ],
}

map_1 = {
    "bg": BG_FOREST_UPPER,
    "name": "Redcrown Woods - High Canopy",
    "platforms": [
        (pygame.Rect(80, 470, 180, 20), False),
        (pygame.Rect(450, 350, 180, 20), True),  # ★ 偽の足場！
        (pygame.Rect(120, 250, 160, 20), False),
        (pygame.Rect(180, 180, 160, 20), False),
        (pygame.Rect(450, 140, 180, 20), False),
    ],
}

map_2 = {
    "bg": BG_BABE_TOP,
    "name": "Redcrown Woods - Babe's Sanctuary",
    "platforms": [
        (pygame.Rect(300, 480, 400, 20), False),  # map1から上がってきた時の足場
        (pygame.Rect(100, 460, 40, 20), False),  # 2F
        (pygame.Rect(100, 200, 40, 20), False),  # 36F
        (pygame.Rect(280, 180, 420, 120), False),  # 姫がいる巨大ブロック
    ],
    "babe": pygame.Rect(630, 130, 30, 50),
}

maps = [map_0, map_1, map_2]
jump_dir = 0

reset_game()

running = True
while running:
    clock.tick(60)
    current_map = maps[current_map_idx]

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_cleared:
                reset_game()

    keys = pygame.key.get_pressed()

    # --- 1. 操作処理 ---
    if is_grounded and not game_cleared:
        should_jump = False

        if keys[pygame.K_SPACE]:
            if not charging:
                charging = True
                charge_frame = MIN_FRAME
            else:
                charge_frame += 1

            vx = 0.0

            if charge_frame >= MAX_FRAME:
                charge_frame = MAX_FRAME
                should_jump = True

            if keys[pygame.K_LEFT]:
                jump_dir = -1
            elif keys[pygame.K_RIGHT]:
                jump_dir = 1
            else:
                jump_dir = 0

        else:
            if charging:
                should_jump = True
            else:
                if keys[pygame.K_LEFT]:
                    vx = -WALK_SPEED
                    jump_dir = -1
                elif keys[pygame.K_RIGHT]:
                    vx = WALK_SPEED
                    jump_dir = 1
                else:
                    vx = 0.0
                    jump_dir = 0

        if should_jump:
            ratio = charge_frame / MAX_FRAME
            jump_speed = 8.0 + ratio * 14.0

            vy = -jump_speed
            if jump_dir != 0:
                vx = float(jump_dir) * (3.0 + ratio * 7.0)
            else:
                vx = 0.0

            charging = False
            is_grounded = False

    # --- 2. 物理演算と移動 ---
    if not game_cleared:
        vy += GRAVITY

        # X軸移動（壁の跳ね返りは本物の足場のみ）
        pos_x += vx
        player.x = int(pos_x)

        if player.left < 0:
            player.left = 0
            pos_x = float(player.x)
            vx = -vx * 0.5
        elif player.right > WIDTH:
            player.right = WIDTH
            pos_x = float(player.x)
            vx = -vx * 0.5

        for plat, is_trap in current_map["platforms"]:
            if is_trap:
                continue  # 偽の足場は横判定もすり抜ける
            if player.colliderect(plat):
                if vx > 0:
                    player.right = plat.left
                    pos_x = float(player.x)
                    vx = -vx * 0.5
                elif vx < 0:
                    player.left = plat.right
                    pos_x = float(player.x)
                    vx = -vx * 0.5

        # Y軸移動
        pos_y += vy
        player.y = int(pos_y)
        is_grounded = False

        # 画面切替処理
        map_changed = False
        if player.top < 0:
            if current_map_idx < len(maps) - 1:
                current_map_idx += 1
                player.bottom = HEIGHT
                pos_y = float(player.y)
                map_changed = True
        elif player.top > HEIGHT:
            if current_map_idx > 0:
                current_map_idx -= 1
                player.top = 0
                pos_y = float(player.y)
                map_changed = True
            else:
                player.bottom = HEIGHT
                pos_y = float(player.y)
                vy = 0

        # 足場判定（縦）
        if not map_changed:
            for plat, is_trap in current_map["platforms"]:
                if is_trap:
                    continue  # 偽の足場はすり抜ける

                if player.colliderect(plat):
                    if vy > 0:  # 着地
                        player.bottom = plat.top
                        pos_y = float(player.y)
                        vy = 0.0
                        if not charging:
                            vx = 0.0
                        is_grounded = True
                    elif vy < 0:  # 頭打ち
                        player.top = plat.bottom
                        pos_y = float(player.y)
                        vy = 0.0

        # 姫接触判定
        if "babe" in current_map:
            babe_rect = current_map["babe"]
            if player.colliderect(babe_rect):
                game_cleared = True
                vx = 0.0
                vy = 0.0

    # --- 3. 描画処理 ---
    screen.fill(current_map["bg"])

    # 足場描画（見た目では本物か偽物かわかりにくく調整）
    for plat, is_trap in current_map["platforms"]:
        base_color = WOOD_TRUNK_COLOR
        pygame.draw.rect(screen, base_color, plat)

        # 偽の足場は上面の葉っぱ（緑色）をあえて描画せず、怪しさを出す（あるいはそっくりにする）
        if not is_trap:
            pygame.draw.rect(screen, LEAF_TOP_COLOR, (plat.x, plat.y, plat.width, 4))
        else:
            # 偽物もちょっとだけ草を生やして擬態させる
            pygame.draw.rect(screen, TRAP_COLOR, (plat.x, plat.y, plat.width, 4))

    # 姫の描画
    if "babe" in current_map:
        pygame.draw.rect(screen, BABE_COLOR, current_map["babe"])
        pygame.draw.rect(screen, (255, 255, 0), (current_map["babe"].x + 5, current_map["babe"].y - 8, 20, 8))

    # プレイヤー描画
    pygame.draw.rect(screen, (240, 100, 100), player)

    # UI表示
    frame_text = f"{charge_frame}f"
    text_surface = font.render(frame_text, True, TEXT_COLOR)
    screen.blit(text_surface, (20, 20))

    area_surface = font.render(current_map["name"], True, (220, 200, 250))
    screen.blit(area_surface, (WIDTH - area_surface.get_width() - 20, 20))

    # クリア画面
    if game_cleared:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))

        clear_text = clear_font.render("YOU FOUND THE BABE!", True, (255, 215, 0))
        sub_text = font.render("Press 'R' to Play Again", True, TEXT_COLOR)

        screen.blit(clear_text, (WIDTH // 2 - clear_text.get_width() // 2, HEIGHT // 2 - 60))
        screen.blit(sub_text, (WIDTH // 2 - sub_text.get_width() // 2, HEIGHT // 2 + 20))

    pygame.display.flip()

pygame.quit()
sys.exit()
