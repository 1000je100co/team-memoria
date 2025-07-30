import pygame
import time

pygame.init()
screen = pygame.display.set_mode((1100, 700))
clock = pygame.time.Clock()

# 변수 설정
boss_hp = 100
turn = 1

# 분홍색 사각형 설정
rect_width, rect_height = 140, 140
rect_color = (255, 105, 180)
left_margin, top_margin, vertical_gap = 40, 80, 10

# 파란색 사각형 설정
blue_rect_width, blue_rect_height = 180, 360
blue_rect_color = (0, 102, 255)
blue_rect_right_margin = 40
blue_rect_x = 1100 - blue_rect_width - blue_rect_right_margin
blue_rect_y = (700 - blue_rect_height) // 2

# 초록색 원(사각형) 설정
green_rect_width, green_rect_height = 100, 100
green_rect_color = (0, 200, 0)
green_left_margin, green_bottom_margin, green_horizontal_gap = 240, 40, 30
green_rect_y = 700 - green_rect_height - green_bottom_margin

# 갈색 버튼 설정
brown_rect_width, brown_rect_height = 200, 80
brown_rect_color = (139, 69, 19)
brown_rect_x = green_left_margin + 4 * (green_rect_width + green_horizontal_gap) + 30
brown_rect_y = green_rect_y

# 핑크색 사각형 이동 관련 변수
moving = False
moving_index = 0
move_speed = 14
wait_timer = 0
wait_duration = 20

rect_positions = [
    [left_margin, top_margin + i * (rect_height + vertical_gap)]
    for i in range(4)
]
rect_original_positions = [pos[:] for pos in rect_positions]
rect_target_positions = [
    [blue_rect_x - rect_width + 40, blue_rect_y + (blue_rect_height - rect_height) // 2]
    for _ in range(4)
]
rect_moving_back = False

font = pygame.font.SysFont(None, 36)

# 이미지 불러오기 및 비율 유지 함수
def load_scaled_image(path, box_w, box_h):
    img_raw = pygame.image.load(path)
    img_rect = img_raw.get_rect()
    img_w, img_h = img_rect.size
    scale = min(box_w / img_w, box_h / img_h)
    new_w = int(img_w * scale)
    new_h = int(img_h * scale)
    img = pygame.transform.smoothscale(img_raw, (new_w, new_h))
    return img, new_w, new_h

# 능력치 딕셔너리 (체력, 공격력, 스피드)
stats = {
    "paladin": {"hp": 6, "atk": 2, "spd": 2},
    "hacker": {"hp": 3, "atk": 3, "spd": 4},
    "sniper": {"hp": 3, "atk": 6, "spd": 1},
    "wizard": {"hp": 4, "atk": 4, "spd": 2},
    "saintess": {"hp": 4, "atk": 3, "spd": 3},
    "black knight": {"hp": 5, "atk": 1, "spd": 4},
    "swordmaster": {"hp": 3, "atk": 5, "spd": 2},
    "nine tail fox": {"hp": 4, "atk": 3, "spd": 3},
    "acher": {"hp": 2, "atk": 6, "spd": 2},
    "bard": {"hp": 4, "atk": 2, "spd": 4},
    "summoner": {"hp": 5, "atk": 4, "spd": 1},
    "doctor": {"hp": 3, "atk": 2, "spd": 5},
    "alchemist": {"hp": 3, "atk": 3, "spd": 4},
    "gambler": {"hp": 3, "atk": 2, "spd": 5}
}

# 캐릭터 선택 화면 함수
def character_select_screen():
    selecting = True
    selected_list = []
    selected_indices = [None, None, None, None]  # 4개 슬롯
    selected_imgs = [None, None, None, None]

    character_names = [
        "paladin", "sniper", "hacker", "wizard", "saintess", "black knight",
        "swordmaster", "nine tail fox", "acher", "bard", "summoner", "doctor", "alchemist", "gambler"
    ]
    character_imgs = []
    for name in character_names:
        img, w, h = load_scaled_image(rf"C:\Users\USER\Desktop\새 폴더\{name}.png", 100, 100)
        character_imgs.append((img, w, h))

    cols = 5
    margin = 4
    img_size = 100
    start_x = (screen.get_width() - (img_size + margin) * cols + margin) // 2
    img_area_top = 270

    # 상단 사각형 위치 계산
    select_rect_width, select_rect_height = 100, 100
    select_rect_gap = 40
    select_rect_top = 110
    total_width = select_rect_width * 4 + select_rect_gap * 3
    start_rect_x = (screen.get_width() - total_width) // 2

    # 스타트 버튼 위치 (오른쪽 하단)
    start_btn_width, start_btn_height = 180, 60
    start_btn_x = screen.get_width() - start_btn_width - 30
    start_btn_y = screen.get_height() - start_btn_height - 30

    while selecting:
        screen.fill((200, 200, 200))
        # 타이틀
        title_font = pygame.font.SysFont(None, 60)
        title = title_font.render("캐릭터를 선택하세요", True, (0, 0, 0))
        screen.blit(title, (screen.get_width() // 2 - title.get_width() // 2, 30))

        # 상단 4개 사각형 및 선택된 캐릭터 이미지 표시
        rect_areas = []
        for i in range(4):
            rect_x = start_rect_x + i * (select_rect_width + select_rect_gap)
            rect_area = pygame.Rect(rect_x, select_rect_top, select_rect_width, select_rect_height)
            rect_areas.append(rect_area)
            pygame.draw.rect(screen, (255, 182, 193), rect_area, border_radius=15)
            if selected_imgs[i]:
                img, w, h = selected_imgs[i]
                img_x = rect_x + (select_rect_width - w) // 2
                img_y = select_rect_top + (select_rect_height - h) // 2
                screen.blit(img, (img_x, img_y))

        # 캐릭터 이미지와 이름 출력
        for idx, (img, w, h) in enumerate(character_imgs):
            row = idx // cols
            col = idx % cols
            x = start_x + col * (img_size + margin)
            y = img_area_top + row * (img_size + 36)
            img_x = x + (img_size - w) // 2
            img_y = y
            # 이미 선택된 캐릭터는 반투명하게
            if idx in selected_indices:
                temp_img = img.copy()
                temp_img.set_alpha(80)
                screen.blit(temp_img, (img_x, img_y))
            else:
                screen.blit(img, (img_x, img_y))
            # 이름 출력
            name_font = pygame.font.SysFont(None, 14)
            name_text = name_font.render(character_names[idx], True, (0, 0, 0))
            name_rect = name_text.get_rect(center=(x + img_size // 2, y + img_size + 10))
            screen.blit(name_text, name_rect)

        # 스타트 버튼 (4개 모두 선택해야 활성화)
        btn_color = (0, 120, 0) if None not in selected_indices else (120, 120, 120)
        pygame.draw.rect(screen, btn_color, (start_btn_x, start_btn_y, start_btn_width, start_btn_height), border_radius=15)
        btn_font = pygame.font.SysFont(None, 36)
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
                # 상단 사각형 클릭 시 해당 선택만 취소 (빈칸 유지, 뒤쪽 캐릭터는 앞으로 오지 않음)
                for i, rect_area in enumerate(rect_areas):
                    if rect_area.collidepoint(mx, my) and selected_indices[i] is not None:
                        selected_indices[i] = None
                        selected_imgs[i] = None
                        break
                else:
                    # 캐릭터 선택
                    for idx in range(len(character_names)):
                        row = idx // cols
                        col = idx % cols
                        x = start_x + col * (img_size + margin)
                        y = img_area_top + row * (img_size + 36)
                        rect = pygame.Rect(x, y, img_size, img_size)
                        if rect.collidepoint(mx, my):
                            if idx not in selected_indices:
                                # 가장 왼쪽 빈칸에만 채움 (빈칸이 여러 개면 가장 왼쪽)
                                for i in range(4):
                                    if selected_indices[i] is None:
                                        selected_indices[i] = idx
                                        selected_imgs[i] = character_imgs[idx]
                                        break
                            break
                    # 스타트 버튼 클릭
                    btn_rect_area = pygame.Rect(start_btn_x, start_btn_y, start_btn_width, start_btn_height)
                    if btn_rect_area.collidepoint(mx, my) and None not in selected_indices:
                        selected_list = [character_names[i] for i in selected_indices]
                        selecting = False
                        break
            elif event.type == pygame.KEYDOWN:
                # 백스페이스로 마지막 선택 취소 (빈칸 유지, 앞으로 당기지 않음)
                if event.key == pygame.K_BACKSPACE:
                    for i in range(3, -1, -1):
                        if selected_indices[i] is not None:
                            selected_indices[i] = None
                            selected_imgs[i] = None
                            break

    return selected_list

# 캐릭터 선택 먼저 실행
selected_characters = character_select_screen()

# 선택된 캐릭터 이미지 미리 로드 (프레임 저하 방지)
selected_character_imgs = []
for char_name in selected_characters:
    img_path = rf"C:\Users\USER\Desktop\새 폴더\{char_name}.png"
    img, w, h = load_scaled_image(img_path, rect_width, rect_height)
    selected_character_imgs.append((img, w, h))

# 이후에 메인 게임 루프 실행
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
    bar_width_max = 400
    bar_height = 20
    bar_color = (255, 0, 0)
    bar_x = (1100 - bar_width_max) // 2
    bar_y = 30
    bar_width = int(bar_width_max * boss_hp / 100)
    pygame.draw.rect(screen, bar_color, (bar_x, bar_y, bar_width, bar_height))

    # 분홍색 사각형 및 이미지 그리기 (선택한 캐릭터 이미지로 표시, 미리 로드된 이미지 사용)
    for idx, pos in enumerate(rect_positions):
        if idx < len(selected_character_imgs):
            img, w, h = selected_character_imgs[idx]
            img_x = pos[0] + (rect_width - w) // 2
            img_y = pos[1] + (rect_height - h) // 2
            screen.blit(img, (img_x, img_y))
        else:
            pygame.draw.rect(screen, rect_color, (*pos, rect_width, rect_height))

    # 초록색 원 그리기 (사각형 대신 원)
    for i in range(4):
        green_circle_x = green_left_margin + i * (green_rect_width + green_horizontal_gap) + green_rect_width // 2
        green_circle_y = green_rect_y + green_rect_height // 2
        pygame.draw.circle(screen, green_rect_color, (green_circle_x, green_circle_y), green_rect_width // 2)

    # 갈색 버튼 그리기
    pygame.draw.rect(screen, brown_rect_color, (brown_rect_x, brown_rect_y, brown_rect_width, brown_rect_height))

    # 갈색 버튼 위에 'START' 출력
    start_font = pygame.font.SysFont(None, 48)
    start_text = start_font.render("START", True, (255, 255, 255))
    text_rect = start_text.get_rect(center=(brown_rect_x + brown_rect_width // 2, brown_rect_y + brown_rect_height // 2))
    screen.blit(start_text, text_rect)

    # 파란색 사각형 그리기
    pygame.draw.rect(screen, blue_rect_color, (blue_rect_x, blue_rect_y, blue_rect_width, blue_rect_height))

    # 화면 왼쪽 위에 턴 값과 'turn' 출력
    turn_text = font.render(f"{turn} turn", True, (0, 0, 0))
    screen.blit(turn_text, (20, 20))

    pygame.display.update()

    # 핑크색 사각형 이동 처리
    if moving and moving_index < 4:
        cur_x, cur_y = rect_positions[moving_index]
        if not rect_moving_back:
            target_x, target_y = rect_target_positions[moving_index]
        else:
            target_x, target_y = rect_original_positions[moving_index]

        dx = target_x - cur_x
        dy = target_y - cur_y
        dist = (dx**2 + dy**2) ** 0.5

        if dist < move_speed:
            rect_positions[moving_index][0] = target_x
            rect_positions[moving_index][1] = target_y
            if not rect_moving_back:
                if wait_timer == 0:
                    boss_hp = max(0, boss_hp - 2)
                    wait_timer = wait_duration  # 멈춤 시작
                else:
                    wait_timer -= 1
                    if wait_timer == 0:
                        rect_moving_back = True
            else:
                moving_index += 1
                rect_moving_back = False
        else:
            if wait_timer == 0:
                rect_positions[moving_index][0] += move_speed * dx / dist
                rect_positions[moving_index][1] += move_speed * dy / dist

        # 모든 사각형 이동 완료 시 턴 증가
        if moving_index == 4:
            moving = False
            turn += 1

    clock.tick(60)
