import pygame
import time

pygame.init()

# 화면 크기 및 요소 크기 설정
SCREEN_WIDTH, SCREEN_HEIGHT = 1440, 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

# 게임 변수
boss_hp = 2000  # 보스 체력을 2000으로 증가
turn = 1

# 캐릭터(분홍색 사각형) 설정
rect_width, rect_height = 160, 160
rect_color = (255, 105, 180)
left_margin, top_margin = 50, 80

# 보스(파란색 사각형) 설정
blue_rect_width, blue_rect_height = 220, 600  # 세로 크기를 600으로 늘림
blue_rect_color = (0, 102, 255)
blue_rect_right_margin = 50
blue_rect_x = SCREEN_WIDTH - blue_rect_width - blue_rect_right_margin
blue_rect_y = (SCREEN_HEIGHT - blue_rect_height) // 2

# 초록색 원(사각형) 설정 (중앙 정렬, 간격 넓힘)
green_rect_width, green_rect_height = 100, 100
green_rect_color = (0, 200, 0)
green_horizontal_gap = 40
green_total_width = green_rect_width * 4 + green_horizontal_gap * 3
green_left_margin = (SCREEN_WIDTH - green_total_width) // 2
green_bottom_margin = 50
green_rect_y = SCREEN_HEIGHT - green_rect_height - green_bottom_margin

# START 버튼(갈색) 설정 (오른쪽 아래)
brown_rect_width, brown_rect_height = 200, 80
brown_rect_color = (139, 69, 19)
brown_rect_x = SCREEN_WIDTH - brown_rect_width - 30
brown_rect_y = SCREEN_HEIGHT - brown_rect_height - 30

# 핑크색 사각형 이동 관련 변수
moving = False
moving_index = 0
move_speed = 14
wait_timer = 0
wait_duration = 20

# 분홍색 사각형 위치(앞-뒤-앞-뒤로 튀어나오게 배치, 앞쪽=오른쪽, 뒤쪽=왼쪽)
rect_positions = []
z_offset = 80
base_x_offset = 100
base_y_offset = 60
vertical_gap_small = -40
for i in range(4):
    base_y = top_margin + 40 + i * (rect_height + vertical_gap_small) + base_y_offset
    if i % 2 == 0:
        x = left_margin + base_x_offset + z_offset
    else:
        x = left_margin + base_x_offset - z_offset
    rect_positions.append([x, base_y])

rect_original_positions = [pos[:] for pos in rect_positions]
rect_target_positions = [
    [blue_rect_x - rect_width + 40, rect_positions[i][1]]
    for i in range(4)
]

font = pygame.font.SysFont(None, 40)

# 이미지 불러오기 및 비율 유지 함수
def load_scaled_image(path, box_w, box_h):
    """이미지 파일을 비율을 유지하며 box_w, box_h 크기에 맞게 불러온다."""
    img_raw = pygame.image.load(path)
    img_rect = img_raw.get_rect()
    img_w, img_h = img_rect.size
    scale = min(box_w / img_w, box_h / img_h)
    new_w = int(img_w * scale)
    new_h = int(img_h * scale)
    img = pygame.transform.smoothscale(img_raw, (new_w, new_h))
    return img, new_w, new_h

# 캐릭터 능력치 딕셔너리
stats = {
    "paladin": {"hp": 7, "atk": 1, "spd": 2},
    "hacker": {"hp": 3, "atk": 3, "spd": 4},
    "sniper": {"hp": 2, "atk": 7, "spd": 1},
    "wizard": {"hp": 4, "atk": 4, "spd": 2},
    "saintess": {"hp": 4, "atk": 3, "spd": 3},
    "black knight": {"hp": 5, "atk": 1, "spd": 4},
    "swordmaster": {"hp": 3, "atk": 5, "spd": 2},
    "nine tail fox": {"hp": 4, "atk": 3, "spd": 3},
    "acher": {"hp": 2, "atk": 6, "spd": 2},
    "bard": {"hp": 4, "atk": 2, "spd": 4},
    "summoner": {"hp": 5, "atk": 4, "spd": 1},
    "doctor": {"hp": 3, "atk": 3, "spd": 4},
    "alchemist": {"hp": 3, "atk": 3, "spd": 4},
    "assassin": {"hp": 3, "atk": 2, "spd": 5}  
}

# 캐릭터 타입별 분류 (첫 번째 속성 기준)
tanker_characters = [
    "paladin",      # 성기사
    "summoner"      # 소환사 (탱/딜)
]

dealer_characters = [
    "sniper",       # 스나이퍼
    "black knight", # 흑기사
    "swordmaster",  # 검사
    "acher"         # 화랑
]

supporter_characters = [
    "hacker",         # 해커
    "wizard",         # 마법사 (서포터/딜러)
    "nine tail fox",  # 구미호
    "assassin"        # 암살자 (gambler → assassin)
]

healer_characters = [
    "saintess",     # 성녀
    "bard",         # 음유시인 (힐러/서포터)
    "doctor",       # 의사
    "alchemist"     # 연금술사
]

# 캐릭터 선택 화면 함수
def character_select_screen():
    """캐릭터 선택 화면을 표시하고, 4명의 캐릭터를 선택하면 리스트로 반환한다."""
    selecting = True
    selected_list = []
    selected_indices = [None, None, None, None]
    selected_imgs = [None, None, None, None]

    character_names = [
        "paladin", "sniper", "hacker", "wizard", "saintess", "black knight",
        "swordmaster", "nine tail fox", "acher", "bard", "summoner", "doctor", "alchemist", "assassin"  # gambler → assassin
    ]
    character_imgs = []
    for name in character_names:
        img, w, h = load_scaled_image(rf"C:\Users\USER\Desktop\새 폴더\{name}.png", 100, 100)
        character_imgs.append((img, w, h))

    cols = 5
    margin = 8
    img_size = 100
    start_x = (SCREEN_WIDTH - (img_size + margin) * cols + margin) // 2
    img_area_top = 260

    # 상단 선택 사각형 위치 계산
    select_rect_width, select_rect_height = 100, 100
    select_rect_gap = 30
    select_rect_top = 90
    total_width = select_rect_width * 4 + select_rect_gap * 3
    start_rect_x = (SCREEN_WIDTH - total_width) // 2

    # 스타트 버튼 위치 (오른쪽 하단)
    start_btn_width, start_btn_height = 140, 50
    start_btn_x = SCREEN_WIDTH - start_btn_width - 30
    start_btn_y = SCREEN_HEIGHT - start_btn_height - 30

    while selecting:
        screen.fill((200, 200, 200))
        # 타이틀
        title_font = pygame.font.SysFont(None, 54)
        title = title_font.render("Select Your Team", True, (0, 0, 0))
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))

        # --- 오른쪽에 돋보기 버튼(사각형) 추가 ---
        magnifier_btn_size = 60
        magnifier_btn_x = SCREEN_WIDTH - magnifier_btn_size - 40  # 오른쪽 여백 40
        magnifier_btn_y = 120
        magnifier_btn_rect = pygame.Rect(magnifier_btn_x, magnifier_btn_y, magnifier_btn_size, magnifier_btn_size)
        pygame.draw.rect(screen, (230, 230, 230), magnifier_btn_rect, border_radius=16)
        # 돋보기 그림(원 + 손잡이)
        pygame.draw.circle(screen, (100, 100, 100), (magnifier_btn_x + 22, magnifier_btn_y + 22), 18, 4)
        pygame.draw.line(
            screen, (100, 100, 100),
            (magnifier_btn_x + 34, magnifier_btn_y + 34),
            (magnifier_btn_x + 50, magnifier_btn_y + 50), 6
        )

        # 상단 4개 사각형 및 선택된 캐릭터 이미지/이름 표시
        rect_areas = []
        for i in range(4):
            rect_x = start_rect_x + i * (select_rect_width + select_rect_gap)
            rect_area = pygame.Rect(rect_x, select_rect_top, select_rect_width, select_rect_height)
            rect_areas.append(rect_area)
            pygame.draw.rect(screen, (255, 182, 193), rect_area, border_radius=18)
            if selected_imgs[i]:
                img, w, h = selected_imgs[i]
                img_x = rect_x + (select_rect_width - w) // 2
                img_y = select_rect_top + (select_rect_height - h) // 2  # 반드시 select_rect_top 사용!
                screen.blit(img, (img_x, img_y))
                # 선택된 캐릭터 이름 표시 (이미지 아래 중앙)
                idx = selected_indices[i]
                if idx is not None:
                    name = character_names[idx]
                    name_font = pygame.font.SysFont(None, 20)
                    name_text = name_font.render(name, True, (0, 0, 0))
                    name_rect = name_text.get_rect(center=(rect_x + select_rect_width // 2, img_y + h + 18))
                    screen.blit(name_text, name_rect)

        # 타입별 라벨 및 캐릭터 묶음 나열 (역할군 옆에 캐릭터 가로로 나열)
        type_labels = ["TANK", "DAMAGE DEALER", "SUPPORT", "HEALER"]
        type_lists = [tanker_characters, dealer_characters, supporter_characters, healer_characters]

        margin = 8
        img_size = 100
        row_gap = 30  # 역할군 줄 간격

        # 한 줄에 가장 많은 캐릭터 수를 기준으로 전체 폭 계산
        max_chars = max(len(lst) for lst in type_lists)
        total_width = (img_size + margin) * max_chars + 120  # 120: 라벨 공간 여유

        start_x = (SCREEN_WIDTH - total_width) // 2 + 80  # 80: 라벨 공간 확보
        start_y = img_area_top - 10
        label_x = start_x - 100  # 라벨 x좌표(캐릭터 묶음 왼쪽, 충분히 여유있게)

        for t_idx, (label, char_list) in enumerate(zip(type_labels, type_lists)):
            label_font = pygame.font.SysFont(None, 28)
            y = start_y + t_idx * (img_size + row_gap)
            # 각 역할군의 첫 번째 캐릭터 위치 계산
            first_char_x = start_x
            label_text = label_font.render(label, True, (0, 0, 128))
            # 라벨을 첫 캐릭터보다 왼쪽에 띄워서 배치
            label_x_dynamic = first_char_x - label_text.get_width() - 20
            label_y = y + img_size // 2 - label_text.get_height() // 2
            screen.blit(label_text, (label_x_dynamic, label_y))

            # 해당 타입 캐릭터들 한 줄로 가로 나열
            for c_idx, name in enumerate(char_list):
                idx = character_names.index(name)
                img, w, h = character_imgs[idx]
                x = start_x + c_idx * (img_size + margin)
                img_x = x + (img_size - w) // 2
                img_y = y + 10
                # 이미 선택된 캐릭터는 반투명하게
                if idx in selected_indices:
                    temp_img = img.copy()
                    temp_img.set_alpha(80)
                    screen.blit(temp_img, (img_x, img_y))
                else:
                    screen.blit(img, (img_x, img_y))
                # 이름 출력 (이미지 아래)
                name_font = pygame.font.SysFont(None, 20)
                name_text = name_font.render(name, True, (0, 0, 0))
                name_rect = name_text.get_rect(center=(x + img_size // 2, img_y + h + 18))
                screen.blit(name_text, name_rect)

        # 스타트 버튼 (4개 모두 선택해야 활성화)
        btn_color = (0, 120, 0) if None not in selected_indices else (120, 120, 120)
        pygame.draw.rect(screen, btn_color, (start_btn_x, start_btn_y, start_btn_width, start_btn_height), border_radius=12)
        btn_font = pygame.font.SysFont(None, 32)
        btn_text = btn_font.render("START", True, (255, 255, 255))
        btn_rect = btn_text.get_rect(center=(start_btn_x + start_btn_width // 2, start_btn_y + start_btn_height // 2))
        screen.blit(btn_text, btn_rect)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                # 상단 사각형 클릭 시 해당 선택만 취소
                for i, rect_area in enumerate(rect_areas):
                    if rect_area.collidepoint(mx, my) and selected_indices[i] is not None:
                        selected_indices[i] = None
                        selected_imgs[i] = None
                        break
                else:
                    # 캐릭터 선택
                    found = False
                    for t_idx, char_list in enumerate(type_lists):
                        y = start_y + t_idx * (img_size + row_gap)
                        for c_idx, name in enumerate(char_list):
                            idx = character_names.index(name)
                            x = start_x + c_idx * (img_size + margin)
                            rect = pygame.Rect(x, y + 10, img_size, img_size)  # img_y와 동일하게 y+10
                            if rect.collidepoint(mx, my):
                                if idx not in selected_indices:
                                    for i in range(4):
                                        if selected_indices[i] is None:
                                            selected_indices[i] = idx
                                            selected_imgs[i] = character_imgs[idx]
                                            found = True
                                            break
                                break
                        if found:
                            break
                    # 스타트 버튼 클릭
                    btn_rect_area = pygame.Rect(start_btn_x, start_btn_y, start_btn_width, start_btn_height)
                    if btn_rect_area.collidepoint(mx, my) and None not in selected_indices:
                        selected_list = [character_names[i] for i in selected_indices]
                        selecting = False
                        break
            elif event.type == pygame.KEYDOWN:
                # 백스페이스로 마지막 선택 취소
                if event.key == pygame.K_BACKSPACE:
                    for i in range(3, -1, -1):
                        if selected_indices[i] is not None:
                            selected_indices[i] = None
                            selected_imgs[i] = None
                            break

    return selected_list

# 캐릭터 선택 먼저 실행
selected_characters = character_select_screen()

# 선택된 캐릭터 이미지 미리 로드
selected_character_imgs = []
for char_name in selected_characters:
    img_path = rf"C:\Users\USER\Desktop\새 폴더\{char_name}.png"
    img, w, h = load_scaled_image(img_path, rect_width, rect_height)
    selected_character_imgs.append((img, w, h))

# ★ 여기서 char_hps를 반드시 새로 초기화!
char_hps = [stats[name]["hp"] * 1000 for name in selected_characters]

# --- while running 위쪽에 추가 ---
ranged_characters = [
    "hacker", "sniper", "wizard", "saintess", "nine tail fox", "acher", "alchemist"
]
bullets = []
bullet_fired = False

# 메인 게임 루프
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = event.pos
            if (brown_rect_x <= mouse_x <= brown_rect_x + brown_rect_width and
                brown_rect_y <= mouse_y <= brown_rect_y + brown_rect_height):
                if not moving:
                    moving = True
                    moving_index = 0
                    rect_moving_back = False

    screen.fill((128, 128, 128))  # 회색 배경

    # 보스 체력 바
    bar_width_max = 600
    bar_height = 40
    bar_color = (255, 0, 0)
    bar_x = (SCREEN_WIDTH - bar_width_max) // 2
    bar_y = 50
    # 체력바 길이를 보스 체력의 백분율로 계산 (최대 체력: 2000)
    bar_width = int(bar_width_max * boss_hp / 2000)
    pygame.draw.rect(screen, bar_color, (bar_x, bar_y, bar_width, bar_height))

    # 분홍색 사각형 및 이미지 그리기 (선택한 캐릭터 이미지로 표시)
    for idx, pos in enumerate(rect_positions):
        if idx < len(selected_character_imgs):
            img, w, h = selected_character_imgs[idx]
            img_x = pos[0] + (rect_width - w) // 2
            img_y = pos[1] + (rect_height - h) // 2
            screen.blit(img, (img_x, img_y))
        else:
            pygame.draw.rect(screen, rect_color, (*pos, rect_width, rect_height))

    # 초록색 원 그리기 (중앙 정렬, 간격 넓힘)
    for i in range(4):
        green_circle_x = green_left_margin + i * (green_rect_width + green_horizontal_gap) + green_rect_width // 2
        green_circle_y = green_rect_y + green_rect_height // 2
        pygame.draw.circle(screen, green_rect_color, (green_circle_x, green_circle_y), green_rect_width // 2)

    # 갈색 버튼 그리기 (오른쪽 아래)
    pygame.draw.rect(screen, brown_rect_color, (brown_rect_x, brown_rect_y, brown_rect_width, brown_rect_height))

    # 갈색 버튼 위에 'START' 출력
    start_font = pygame.font.SysFont(None, 72)
    start_text = start_font.render("START", True, (255, 255, 255))
    text_rect = start_text.get_rect(center=(brown_rect_x + brown_rect_width // 2, brown_rect_y + brown_rect_height // 2))
    screen.blit(start_text, text_rect)

    # 파란색 사각형 그리기 (보스)
    pygame.draw.rect(screen, blue_rect_color, (blue_rect_x, blue_rect_y, blue_rect_width, blue_rect_height))

    # 화면 왼쪽 위에 턴 값과 'turn' 출력
    turn_text = font.render(f"{turn} turn", True, (0, 0, 0))
    screen.blit(turn_text, (40, 40))

    # 화면 왼쪽 위에 선택된 캐릭터 이름과 체력바를 한 줄씩 출력
    name_font = pygame.font.SysFont(None, 28)
    bar_width_max = 180
    bar_height = 18
    bar_bg_expand = 6  # 검은 바가 빨간 바보다 얼마나 크게 보일지

    for idx, name in enumerate(selected_characters):
        # 이름 출력
        name_text = name_font.render(name, True, (0, 0, 0))
        name_x = 40
        name_y = 90 + idx * 48  # 간격을 늘려 바와 겹치지 않게
        screen.blit(name_text, (name_x, name_y))

        # 체력 계산
        max_hp = stats[name]["hp"] * 1000
        # 캐릭터별 현재 체력 관리 (없으면 최대체력으로 초기화)
        if "char_hps" not in globals():
            char_hps = [max_hp for _ in selected_characters]
        if idx >= len(char_hps):
            char_hps.append(max_hp)
        # 현재 체력은 최대 체력을 넘지 않게
        char_hps[idx] = min(char_hps[idx], max_hp)

        # 체력바 위치
        bar_x = name_x
        bar_y = name_y + name_text.get_height() + 6

        # 검은색(배경) 바
        pygame.draw.rect(
            screen, (0, 0, 0),
            (bar_x - bar_bg_expand // 2, bar_y - bar_bg_expand // 2, bar_width_max + bar_bg_expand, bar_height + bar_bg_expand),
            border_radius=8
        )
        # 빨간색(실제 체력) 바
        hp_ratio = char_hps[idx] / max_hp
        bar_width = int(bar_width_max * hp_ratio)
        pygame.draw.rect(
            screen, (220, 0, 0),
            (bar_x, bar_y, bar_width, bar_height),
            border_radius=6
        )

    # --- 투사체 그리기 (while running 루프 내, 화면 그리기 코드 중간에 추가) ---
    for bullet in bullets:
        screen.blit(bullet["img"], (bullet["x"], bullet["y"]))

    pygame.display.update()

    # 핑크색 사각형 이동 처리 (수평 이동만)
    if moving and moving_index < 4:
        # 행동 순서(속도 순) 인덱스
        action_order = sorted(
            range(len(selected_characters)),
            key=lambda i: (-stats[selected_characters[i]]["spd"], i)
        )
        acting_idx = action_order[moving_index]
        acting_name = selected_characters[acting_idx]

        if acting_name in ranged_characters:
            # 원거리 캐릭터는 잠깐 기다렸다가 투사체 발사
            if wait_timer < 15:  # 15프레임(0.25초 정도) 대기
                wait_timer += 1
            elif not bullet_fired:
                bullet_img, bw, bh = load_scaled_image(
                    rf"C:\Users\USER\Desktop\새 폴더\{acting_name} a.png", rect_width, rect_height
                )
                start_x = rect_positions[acting_idx][0] + rect_width // 2 - bw // 2
                start_y = rect_positions[acting_idx][1] + rect_height // 2 - bh // 2
                target_x = blue_rect_x + blue_rect_width // 2 - bw // 2
                target_y = start_y
                bullets.append({
                    "img": bullet_img,
                    "x": start_x,
                    "y": start_y,
                    "tx": target_x,
                    "ty": target_y,
                    "speed": 12,
                    "done": False,
                    "idx": acting_idx
                })
                bullet_fired = True

            # 투사체 이동 및 충돌 판정
            for bullet in bullets:
                if bullet["idx"] == acting_idx and not bullet["done"]:
                    dx = bullet["tx"] - bullet["x"]
                    dy = bullet["ty"] - bullet["y"]
                    dist = (dx**2 + dy**2) ** 0.5
                    bullet_rect = pygame.Rect(bullet["x"], bullet["y"], bw, bh)
                    boss_rect = pygame.Rect(blue_rect_x, blue_rect_y, blue_rect_width, blue_rect_height)
                    if bullet_rect.colliderect(boss_rect) or dist < bullet["speed"]:
                        bullet["x"] = bullet["tx"]
                        bullet["y"] = bullet["ty"]
                        bullet["done"] = True
                        damage = stats[acting_name]["atk"] * 5
                        boss_hp = max(0, boss_hp - damage)
                        wait_timer = wait_duration
                    else:
                        bullet["x"] += bullet["speed"] * dx / dist
                        bullet["y"] += bullet["speed"] * dy / dist
            # 투사체가 도착하면 다음 캐릭터로
            if any(b["idx"] == acting_idx and b["done"] for b in bullets):
                bullets[:] = [b for b in bullets if not (b["idx"] == acting_idx and b["done"])]
                bullet_fired = False
                moving_index += 1
                rect_moving_back = False
                wait_timer = 0  # 다음 캐릭터가 바로 행동하도록

        else:
            # 근접 캐릭터는 기존대로 이동/공격
            cur_x, cur_y = rect_positions[acting_idx]
            if not rect_moving_back:
                target_x, target_y = rect_target_positions[acting_idx]
            else:
                target_x, target_y = rect_original_positions[acting_idx]

            dx = target_x - cur_x
            dy = target_y - cur_y
            if not rect_moving_back:
                dy = 0
                target_y = cur_y  # y좌표 고정

            dist = (dx**2 + dy**2) ** 0.5

            if dist < move_speed:
                rect_positions[acting_idx][0] = target_x
                rect_positions[acting_idx][1] = target_y
                if not rect_moving_back:
                    if wait_timer == 0:
                        damage = stats[acting_name]["atk"] * 5
                        boss_hp = max(0, boss_hp - damage)
                        wait_timer = wait_duration
                        bullet_fired = False  # ★ 추가: 혹시 남아있을 수 있으니 명확히
                    else:
                        wait_timer -= 1
                        if wait_timer == 0:
                            rect_moving_back = True
                else:
                    moving_index += 1
                    rect_moving_back = False
                    bullet_fired = False  # ★ 추가
            else:
                if wait_timer == 0:
                    rect_positions[acting_idx][0] += move_speed * dx / dist
                    rect_positions[acting_idx][1] += move_speed * dy / dist

        # 모든 사각형 이동 완료 시 턴 증가
        if moving_index == 4:
            moving = False
            turn += 1
            bullets.clear()  # 다음 턴을 위해 투사체 초기화

    clock.tick(60)
