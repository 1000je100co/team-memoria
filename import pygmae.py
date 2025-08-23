import pygame
import time
import math
import random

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
blue_rect_width, blue_rect_height = 420, 800  # 크기를 크게 조정 (예시: 가로 420, 세로 800)
blue_rect_color = (0, 102, 255)
blue_rect_right_margin = -20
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
move_speed = 7  # 캐릭터 이동 속도 (기존 10 → 5 등으로 줄이면 느려집니다)
wait_timer = 0
wait_duration = 20

# 분홍색 사각형 위치(앞-뒤-앞-뒤로 튀어나오게 배치, 앞쪽=오른쪽, 뒤쪽=왼쪽)
rect_positions = []
z_offset = 80
base_x_offset = 100
base_y_offset = 60
vertical_gap_small = -60  # ★ 기존 -40에서 -80으로 변경하여 상하 간격만 더 좁게
for i in range(4):
    base_y = top_margin + 40 + i * (rect_height + vertical_gap_small) + base_y_offset
    if i % 2 == 0:
        x = left_margin + base_x_offset + z_offset
    else:
        x = left_margin + base_x_offset - z_offset
    rect_positions.append([x, base_y])

rect_original_positions = [pos[:] for pos in rect_positions]
# 캐릭터 이동 목표 위치(더 더 적게 이동)
rect_target_positions = [
    [blue_rect_x - 40, rect_positions[i][1]]  # 기존 -20 → -40 (보스 사각형에 거의 닿기 직전까지)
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
next_char_wait_timer = 0
next_char_wait_duration = 18  # 프레임 단위(0.3초 정도, 원하는 만큼 조절)

ranged_characters = [
    "hacker", "sniper", "wizard", "saintess", "nine tail fox", "acher", "alchemist"
]
bullets = []
bullet_fired = False

paladin_skill_turn = 0    # 성기사 피해감소 남은 턴
hacker_skill_turn = 0     # 해커 피해증가 남은 턴
assassin_buff_turn = 0      # 암살자 버프 남은 턴
assassin_buff_percent = 0   # 암살자 버프 수치(%) (예: 0.15면 15%)
selected_skill_idx = None  # 선택된 스킬 인덱스(0~3), None이면 선택 안 함
skill_ready = True         # 한 턴에 하나만 발동 가능

last_damage = None         # 직전 공격 피해량
last_damage_time = 0       # 피해 표시 시작 시간(초 단위)

black_knight_skill_turn = 0   # 흑기사 버프 남은 턴
black_knight_atk_buff = 0     # 흑기사 공격력 증가치

nine_tail_buff_turn = 0        # 구미호 버프 남은 턴
nine_tail_atk_buff = 0.6       # 아군이 주는 피해 60% 증가
nine_tail_dmg_taken_buff = 0.4 # 아군이 받는 피해 40% 증가

bard_buff_turn = 0 # 음유시인 버프 남은 턴
bard_atk_buff = 0

alchemist_buff_turn = 0 # 연금술사 버프 남은 턴

sniper_special_ammo = 0 #스나이퍼 특수 탄약

swordmaster_skill_count = 0

# --- 전투 단계 변수 추가 ---
battle_stage = 1  # 1~4까지, 1이 첫 전투

# --- 보스 이미지 미리 로드 ---
boss_img_naberius, boss_img_w, boss_img_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\naberius.png", blue_rect_width, blue_rect_height
)
boss_img_bune, boss_img_bune_w, boss_img_bune_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\bune.png", blue_rect_width, blue_rect_height
)
# --- 보스 이미지 미리 로드 부분에 아몬 이미지 추가 ---
boss_img_amon, boss_img_amon_w, boss_img_amon_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\amon.png", blue_rect_width, blue_rect_height
)
# --- 보스 이미지 미리 로드 부분에 폴른 이미지 추가 ---
boss_img_fallen, boss_img_fallen_w, boss_img_fallen_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\fallen.png", blue_rect_width, blue_rect_height
)

# --- 보스 피격 애니메이션 변수 추가 ---
boss_hit_anim = False
boss_hit_anim_timer = 0
boss_anim_offset = 0

# --- while running 위쪽에 한 번만 초기화 ---
attack_wait_timer = [0 for _ in range(4)]  # 근접 캐릭터 공격 후 대기 타이머
return_wait_timer = [0 for _ in range(4)]  # 근접 캐릭터 공격 후 복귀 전 대기

# --- 성기사 쉴드 이미지 미리 로드 (while running 위쪽에 추가) ---
paladin_shild_img, paladin_shild_w, paladin_shild_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\paladin shild.png", rect_width, rect_height
)

# --- while running 위쪽에 스나이퍼 특수 탄약 변수 추가 ---
sniper_special_ammo = 0

# --- 스킬 아이콘 이미지를 미리 로드 (while running 위쪽에 추가) ---
skill_icon_imgs = []
for char_name in selected_characters:
    try:
        icon_size = int(green_rect_width * 1.7)
        img, w, h = load_scaled_image(
            rf"C:\Users\USER\Desktop\새 폴더\{char_name} skill icon.png", icon_size, icon_size
        )
        skill_icon_imgs.append((img, w, h))
    except Exception:
        skill_icon_imgs.append((None, 0, 0))

# --- while running 위쪽에 추가 ---
projectile_imgs = {}
for char_name in ranged_characters:
    try:
        img, w, h = load_scaled_image(
            rf"C:\Users\USER\Desktop\새 폴더\{char_name} a.png", rect_width, rect_height
        )
        projectile_imgs[char_name] = (img, w, h)
    except Exception:
        projectile_imgs[char_name] = (None, 0, 0)

# --- while running 위쪽에 스나이퍼 특수 탄약 투사체 이미지 미리 로드 ---
sniper_skill_img, sniper_skill_w, sniper_skill_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\sniper skill.png", rect_width, rect_height
)

# 검사 스킬 관련 변수 초기화
swordmaster_skill_active = False
swordmaster_skill_phase = 0  # 0: 준비, 1: 이동, 2: 대기, 3: 공격, 4: 복귀
swordmaster_skill_attack_count = 0
swordmaster_skill_timer = 0
swordmaster_skill_idx = None

# --- while running 위쪽에 검사 스킬 이미지 미리 로드 ---
swordmaster_skill_img_m1, sm1_w, sm1_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\swordmaster skill m1.png", rect_width, rect_height
)
swordmaster_skill_img_m2, sm2_w, sm2_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\swordmaster skill m2.png", rect_width, rect_height
)

# 보스 스탯 딕셔너리 추가
boss_stats = {
    1: {"name": "나베리우스", "hp": 30, "atk": 30, "spd": 3},
    2: {"name": "부네", "hp": 50, "atk": 25, "spd": 2},
    3: {"name": "아몬", "hp": 40, "atk": 40, "spd": 4},
    4: {"name": "폴른", "hp": 40, "atk": 35, "spd": 3}
}

# --- while running 위쪽에 각 캐릭터 버프 이미지 미리 로드 ---
summoner_skill_img, summoner_skill_w, summoner_skill_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\summoner skill.png", rect_width, rect_height
)
black_knight_skill_img, bk_skill_w, bk_skill_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\black knight skill.png", rect_width, rect_height
)
bard_skill_img, bard_skill_w, bard_skill_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\bard skill.png", rect_width, rect_height
)

# --- while running 위쪽에 해커 스킬 이미지 미리 4배 크기로 로드 ---
hacker_skill_img, hacker_skill_w, hacker_skill_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\hacker skill.png", rect_width * 2, rect_height * 2
)

# --- 나베리우스 스킬 이미지 미리 로드 ---
naberius_skill1_img, naberius_skill1_w, naberius_skill1_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\naberius skill1.png", rect_width, rect_height
)
naberius_skill2_img, naberius_skill2_w, naberius_skill2_h = load_scaled_image(
    r"C:\Users\USER\Desktop\새 폴더\naberius skill2.png", rect_width * 3, rect_height * 2
)

# --- 나베리우스 스킬 투사체 및 애니메이션 변수 ---
naberius_skill1_bullets = []
naberius_skill2_anim = False
naberius_skill2_y = 0
boss_action_count = 0

# 메인 게임 루프
running = True
while running:
    # --- 이벤트 처리: 반드시 루프 맨 위에 한 번만! ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = event.pos
            # START 버튼 클릭
            if (brown_rect_x <= mouse_x <= brown_rect_x + brown_rect_width and
                brown_rect_y <= mouse_y <= brown_rect_y + brown_rect_height):
                if not moving:
                    moving = True
                    moving_index = 0
                    rect_moving_back = [False for _ in range(4)]
                    bullet_fired = False
                    next_char_wait_timer = 0
            # 스킬 선택(초록색 원 클릭)
            if not moving and skill_ready:
                for i in range(4):
                    green_circle_x = green_left_margin + i * (green_rect_width + green_horizontal_gap) + green_rect_width // 2
                    green_circle_y = green_rect_y + green_rect_height // 2
                    circle_rect = pygame.Rect(
                        green_circle_x - green_rect_width // 2,
                        green_circle_y - green_rect_height // 2,
                        green_rect_width, green_rect_height
                    )
                    if selected_characters[i] == "sniper" and sniper_special_ammo > 0:
                        pass  # continue 삭제
                    if circle_rect.collidepoint(mouse_x, mouse_y):
                        if selected_skill_idx == i:
                            selected_skill_idx = None
                        else:
                            selected_skill_idx = i
                        break

    screen.fill((128, 128, 128))  # 회색 배경

    # --- 보스 체력 바 ---
    bar_width_max = 600
    bar_height = 40
    bar_color = (255, 0, 0)
    bar_x = (SCREEN_WIDTH - bar_width_max) // 2
    bar_y = 50
    bar_width = int(bar_width_max * boss_hp / 2000)
    pygame.draw.rect(screen, bar_color, (bar_x, bar_y, bar_width, bar_height))

    # ★ 보스 체력 백분율(올림) 표시 (체력바 안에 중앙에 표시)
    boss_hp_percent = math.ceil(boss_hp / 2000 * 100)
    percent_font = pygame.font.SysFont("malgungothic", 32)
    percent_text = percent_font.render(f"{boss_hp_percent}%", True, (255, 255, 255))
    percent_rect = percent_text.get_rect(center=(bar_x + bar_width_max // 2, bar_y + bar_height // 2))
    screen.blit(percent_text, percent_rect)

    # --- 분홍색 사각형 및 이미지 그리기 부분(while running 내부) ---
    for idx, pos in enumerate(rect_positions):
        char_name = selected_characters[idx]
        # 검사 스킬 처리 중일 때 이미지 변경
        if char_name == "swordmaster" and swordmaster_skill_active and idx == swordmaster_skill_idx:
            if swordmaster_skill_phase in [1, 2, 4, 5]:
                img, w, h = swordmaster_skill_img_m1, sm1_w, sm1_h
            elif swordmaster_skill_phase == 3:
                img, w, h = swordmaster_skill_img_m2, sm2_w, sm2_h
            else:
                img, w, h = selected_character_imgs[idx]
        # 성기사 버프가 있을 때 쉴드 이미지로 변경
        elif char_name == "paladin" and paladin_skill_turn > 0:
            img, w, h = paladin_shild_img, paladin_shild_w, paladin_shild_h
        # 흑기사 버프가 있을 때 스킬 이미지로 변경
        elif char_name == "black knight" and black_knight_skill_turn > 0:
            img, w, h = black_knight_skill_img, bk_skill_w, bk_skill_h
        # 소환술사 버프가 있을 때 스킬 이미지로 변경
        elif char_name == "summoner" and 'summoner_skill_turn' in globals() and summoner_skill_turn > 0:
            img, w, h = summoner_skill_img, summoner_skill_w, summoner_skill_h
        # ★ 음유시인 버프가 있을 때 스킬 이미지로 변경
        elif char_name == "bard" and bard_buff_turn > 0:
            img, w, h = bard_skill_img, bard_skill_w, bard_skill_h
        else:
            img, w, h = selected_character_imgs[idx]
        img_x = pos[0] + (rect_width - w) // 2
        img_y = pos[1] + (rect_height - h) // 2
        screen.blit(img, (img_x, img_y))

    # 초록색 원 그리기 (중앙 정렬, 간격 넓힘)
    for i in range(4):
        green_circle_x = green_left_margin + i * (green_rect_width + green_horizontal_gap) + green_rect_width // 2
        green_circle_y = green_rect_y + green_rect_height // 2

        # 초록색 원 그리기 (클릭 판정은 그대로)
        pygame.draw.circle(screen, green_rect_color, (green_circle_x, green_circle_y), green_rect_width // 2)

        # ★ 미리 로드한 각 캐릭터별 스킬 아이콘 표시 (초록 원 위치에, 크기를 더 크게!)
        skill_icon_img, icon_w, icon_h = skill_icon_imgs[i]
        if skill_icon_img:
            icon_x = green_circle_x - icon_w // 2
            icon_y = green_circle_y - icon_h // 2
            screen.blit(skill_icon_img, (icon_x, icon_y))

        # 숫자 표시 (아이콘 왼쪽 위, 작고 검은색)
        num_font = pygame.font.SysFont("malgungothic", 22)
        num_text = num_font.render(str(i+1), True, (0, 0, 0))
        num_x = green_circle_x - int(green_rect_width * 1.7) // 2 + 10
        num_y = green_circle_y - int(green_rect_height * 1.7) // 2 + 8
        screen.blit(num_text, (num_x, num_y))

        # 선택된 스킬이면 테두리 강조
        if selected_skill_idx == i:
            pygame.draw.circle(screen, (255, 215, 0), (green_circle_x, green_circle_y), green_rect_width // 2 + 6, 5)

    # 갈색 버튼 그리기 (오른쪽 아래)
    pygame.draw.rect(screen, brown_rect_color, (brown_rect_x, brown_rect_y, brown_rect_width, brown_rect_height))

    # 갈색 버튼 위에 'START' 출력
    start_font = pygame.font.SysFont(None, 72)
    start_text = start_font.render("START", True, (255, 255, 255))
    text_rect = start_text.get_rect(center=(brown_rect_x + brown_rect_width // 2, brown_rect_y + brown_rect_height // 2))
    screen.blit(start_text, text_rect)

    # --- 파란색 사각형 대신 보스 이미지 표시 ---
    boss_draw_x = blue_rect_x
    if boss_hit_anim:
        boss_anim_offset = 18  # 피격 시 오른쪽으로 밀림(픽셀)
        boss_draw_x += boss_anim_offset
    else:
        boss_anim_offset = 0

    if battle_stage == 1:
        img_x = boss_draw_x + (blue_rect_width - boss_img_w) // 2
        img_y = blue_rect_y + (blue_rect_height - boss_img_h) // 2
        screen.blit(boss_img_naberius, (img_x, img_y))
        boss_name_font = pygame.font.SysFont("malgungothic", 24)
        boss_name_text = boss_name_font.render("지옥의 후작 나베리우스", True, (0, 0, 0))
        boss_name_rect = boss_name_text.get_rect(center=(bar_x + bar_width_max // 2, bar_y - 18))
        screen.blit(boss_name_text, boss_name_rect)
    elif battle_stage == 2:
        img_x = boss_draw_x + (blue_rect_width - boss_img_bune_w) // 2
        img_y = blue_rect_y + (blue_rect_height - boss_img_bune_h) // 2
        screen.blit(boss_img_bune, (img_x, img_y))
        boss_name_font = pygame.font.SysFont("malgungothic", 24)
        boss_name_text = boss_name_font.render("차원포식자, 지옥룡 부네", True, (0, 0, 0))
        boss_name_rect = boss_name_text.get_rect(center=(bar_x + bar_width_max // 2, bar_y - 18))
        screen.blit(boss_name_text, boss_name_rect)
    elif battle_stage == 3:
        img_x = boss_draw_x + (blue_rect_width - boss_img_amon_w) // 2
        img_y = blue_rect_y + (blue_rect_height - boss_img_amon_h) // 2
        screen.blit(boss_img_amon, (img_x, img_y))
        boss_name_font = pygame.font.SysFont("malgungothic", 24)
        boss_name_text = boss_name_font.render("지옥의 대후작 아몬", True, (0, 0, 0))
        boss_name_rect = boss_name_text.get_rect(center=(bar_x + bar_width_max // 2, bar_y - 18))
        screen.blit(boss_name_text, boss_name_rect)
    elif battle_stage == 4:
        img_x = boss_draw_x + (blue_rect_width - boss_img_fallen_w) // 2
        img_y = blue_rect_y + (blue_rect_height - boss_img_fallen_h) // 2
        screen.blit(boss_img_fallen, (img_x, img_y))
        boss_name_font = pygame.font.SysFont("malgungothic", 24)
        boss_name_text = boss_name_font.render("타락한 자, 폴른", True, (0, 0, 0))
        boss_name_rect = boss_name_text.get_rect(center=(bar_x + bar_width_max // 2, bar_y - 18))
        screen.blit(boss_name_text, boss_name_rect)
    else:
        pygame.draw.rect(screen, blue_rect_color, (boss_draw_x, blue_rect_y, blue_rect_width, blue_rect_height))

    # --- 보스 위쪽에 해커 버프 이미지 표시 (모든 스테이지에 적용) ---
    # --- 해커 스킬 이미지를 보스 위치의 아주 위쪽에 겹치게 표시 ---
    if hacker_skill_turn > 0 and hacker_skill_img:
        boss_center_x = blue_rect_x + blue_rect_width // 2
        boss_center_y = blue_rect_y + blue_rect_height // 2
        img_x = boss_center_x - hacker_skill_w // 2 - 20
        img_y = boss_center_y - hacker_skill_h // 2 - 250  # 보스 중심보다 아주 위로 올림
        screen.blit(hacker_skill_img, (img_x, img_y))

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

    # --- 버프 상태 표시 (왼쪽 아래) ---
    buff_font = pygame.font.SysFont("malgungothic", 32)
    buff_y = SCREEN_HEIGHT - 60
    buff_x = 40
    buffs = []
    if 'paladin_skill_turn' in globals() and paladin_skill_turn > 0:
        buffs.append(f"피해감소(성기사): {paladin_skill_turn}턴")
    if 'hacker_skill_turn' in globals() and hacker_skill_turn > 0:
        buffs.append(f"피해증가(해커): {hacker_skill_turn}턴")
    if assassin_buff_turn > 0:
        percent = int(assassin_buff_percent * 100)
        buffs.append(f"피해증가(암살자): {percent}% {assassin_buff_turn}턴")
    if black_knight_skill_turn > 0:
        buffs.append(f"공격력+19(흑기사): {black_knight_skill_turn}턴")
    if nine_tail_buff_turn > 0:
        buffs.append(f"피해증가/피해받음(구미호): {nine_tail_buff_turn}턴")
    if 'wizard_buff_turn' in globals() and wizard_buff_turn > 0:
        buffs.append(f"피해증가(마법사): {wizard_buff_turn}턴")
    if bard_buff_turn > 0:
        buffs.append(f"피해증가(바드): {bard_buff_turn}턴")
    if alchemist_buff_turn > 0:
        buffs.append(f"화학 치료: {alchemist_buff_turn}턴")
    # ★ 스나이퍼 특수 탄약 상태 표시
    if "sniper" in selected_characters:
        if sniper_special_ammo > 0:
            buffs.append("스나이퍼 특수 탄약: 장전됨")
        else:
            buffs.append("스나이퍼 특수 탄약: 없음")
    # ★ 소환술사 버프 상태 표시
    if 'summoner_skill_turn' in globals() and summoner_skill_turn > 0:
        buffs.append(f"범 내려온다: {summoner_skill_turn}턴")
    if not buffs:
        buffs.append("버프 없음")
    for i, text in enumerate(buffs):
        buff_text = buff_font.render(text, True, (0, 80, 200))
        screen.blit(buff_text, (buff_x, buff_y + i * 32))

    # --- 투사체 그리기 (while running 루프 내, 화면 그리기 코드 중간에 추가) ---
    for bullet in bullets:
        dx = bullet["tx"] - bullet["x"]
        dy = bullet["ty"] - bullet["y"]
        dist = (dx**2 + dy**2) ** 0.5
        if dist < bullet["speed"]:
            bullet["x"] = bullet["tx"]
            bullet["y"] = bullet["ty"]
            bullet["done"] = True
            # 피해 처리 및 bullet 제거
            if bullet.get("is_skill"):
                damage = bullet["skill_damage"]
                # summoner skill a2: 체력 회복 처리
                if bullet.get("summoner_type") == "a2":
                    idx = bullet["idx"]
                    max_hp = stats[selected_characters[idx]]["hp"] * 1000
                    char_hps[idx] = min(char_hps[idx] + 500, max_hp)
            elif bullet.get("is_special"):
                damage = bullet["special_damage"]
            else:
                acting_name = selected_characters[bullet["idx"]]
                extra_atk = 0
                if black_knight_skill_turn > 0 and acting_name == "black knight":
                    extra_atk = black_knight_atk_buff
                damage = (stats[acting_name]["atk"] + extra_atk) * 5
                total_buff = 1.0
                if hacker_skill_turn > 0:
                    total_buff += 0.3
                if assassin_buff_turn > 0:
                    total_buff += assassin_buff_percent
                if nine_tail_buff_turn > 0:
                    total_buff += nine_tail_atk_buff
                if 'wizard_buff_turn' in globals() and wizard_buff_turn > 0:
                    total_buff += 0.2
                if bard_buff_turn > 0:
                    total_buff += bard_atk_buff
                damage = int(damage * total_buff)
            boss_hp = max(0, boss_hp - damage)
            last_damage = damage
            last_damage_time = time.time()
            bullets[:] = [b for b in bullets if not (b["done"])]
            bullet_fired = False
            boss_hit_anim = True
            boss_hit_anim_timer = 8
            # ★ 투사체가 도달하면 moving_index 증가
            if moving and moving_index < 5 and bullet["idx"] == acting_idx:
                moving_index += 1
                wait_timer = 0
        else:
            bullet["x"] += bullet["speed"] * dx / dist
            bullet["y"] += bullet["speed"] * dy / dist
        screen.blit(bullet["img"], (bullet["x"], bullet["y"]))

        # --- 나베리우스 스킬1 투사체 처리 ---
    for bullet in naberius_skill1_bullets[:]:
        dx = bullet["tx"] - bullet["x"]
        dy = bullet["ty"] - bullet["y"]
        dist = (dx**2 + dy**2) ** 0.5
        if dist < bullet["speed"]:
            bullet["x"] = bullet["tx"]
            bullet["y"] = bullet["ty"]
            bullet["done"] = True
            target_idx = bullet["target_idx"]
            if char_hps[target_idx] > 0:
                damage = boss_stats[1]["atk"] * 40
                dmg_buff = 1.0
                if paladin_skill_turn > 0:
                    dmg_buff -= 0.3
                if nine_tail_buff_turn > 0:
                    dmg_buff += nine_tail_dmg_taken_buff
                damage = int(damage * dmg_buff)
                char_hps[target_idx] = max(0, char_hps[target_idx] - damage)
                last_damage = damage
                last_damage_time = time.time()
                last_damage_color = (0, 128, 255)
            naberius_skill1_bullets.remove(bullet)
        else:
            bullet["x"] += bullet["speed"] * dx / dist
            bullet["y"] += bullet["speed"] * dy / dist
        screen.blit(bullet["img"], (bullet["x"], bullet["y"]))

    # 오른쪽에 직전 공격 피해 표시
    if last_damage is not None:
        # 한 캐릭터 공격이 끝난 직후 1초 동안만 표시 (공격 중 여부와 무관)
        if (time.time() - last_damage_time) < 1:
            dmg_font = pygame.font.SysFont("malgungothic", 40)
            dmg_text = dmg_font.render(f"피해: {last_damage}", True, (255, 0, 0))
            dmg_rect = dmg_text.get_rect(center=(SCREEN_WIDTH - 180, 180))
            screen.blit(dmg_text, dmg_rect)
        # 1초가 지나면 표시 제거
        elif (time.time() - last_damage_time) >= 1:
            last_damage = None

    # --- 나베리우스 스킬2 이미지 애니메이션 (아군 아래에서 위로, 천천히 올라오게) ---
    if naberius_skill2_anim:
        naberius_skill2_y -= 12  # 더 천천히 올라오게
        img_x = green_left_margin + green_total_width // 2 - naberius_skill2_w // 2
        screen.blit(naberius_skill2_img, (img_x, naberius_skill2_y))
        if naberius_skill2_y < green_rect_y - naberius_skill2_h:
            naberius_skill2_anim = False

    pygame.display.update()

    # --- 보스 피격 애니메이션 처리 ---
    if boss_hit_anim:
        boss_hit_anim_timer -= 1
        if boss_hit_anim_timer <= 0:
            boss_hit_anim = False

    # 캐릭터 행동 전환 대기
    if next_char_wait_timer > 0:
        next_char_wait_timer -= 1
        pygame.display.update()
        clock.tick(60)
        continue

    # --- 나베리우스 행동 및 애니메이션 완료 후 캐릭터 행동 ---
    if moving and battle_stage == 1:
        action_order = sorted(
            range(len(selected_characters)),
            key=lambda i: (-stats[selected_characters[i]]["spd"], i)
        )
        boss_spd = boss_stats[1]["spd"]
        boss_action_pos = 0
        for idx, i in enumerate(action_order):
            if stats[selected_characters[i]]["spd"] < boss_spd:
                boss_action_pos = idx
                break
            elif stats[selected_characters[i]]["spd"] == boss_spd:
                boss_action_pos = idx + 1  # 캐릭터가 먼저 행동
                break
            else:
                boss_action_pos = idx + 1
                break

        # 보스 행동 시작 (속도에 따라 캐릭터들 중간에 행동)
        if boss_action_count == 0 and moving_index == boss_action_pos:
            skill_type = random.choice([1, 2])
            if skill_type == 1:
                alive_indices = [i for i, hp in enumerate(char_hps) if hp > 0]
                if alive_indices:
                    target_idx = random.choice(alive_indices)
                    start_x = blue_rect_x + blue_rect_width // 2 - naberius_skill1_w // 2
                    start_y = blue_rect_y + blue_rect_height // 2 - naberius_skill1_h // 2
                    target_x = rect_positions[target_idx][0] + rect_width // 2 - naberius_skill1_w // 2
                    target_y = rect_positions[target_idx][1] + rect_height // 2 - naberius_skill1_h // 2
                    naberius_skill1_bullets.append({
                        "img": naberius_skill1_img,
                        "x": start_x,
                        "y": start_y,
                        "tx": target_x,
                        "ty": target_y,
                        "speed": 32,
                        "target_idx": target_idx,
                        "done": False
                    })
                boss_action_count = 1
            else:
                naberius_skill2_anim = True
                naberius_skill2_y = SCREEN_HEIGHT + 40
                damage = boss_stats[1]["atk"] * 25
                dmg_buff = 1.0
                if paladin_skill_turn > 0:
                    dmg_buff -= 0.3
                if nine_tail_buff_turn > 0:
                    dmg_buff += nine_tail_dmg_taken_buff
                damage = int(damage * dmg_buff)
                for i in range(len(char_hps)):
                    if char_hps[i] > 0:
                        char_hps[i] = max(0, char_hps[i] - damage)
                last_damage = damage
                last_damage_time = time.time()
                last_damage_color = (0, 128, 255)
                boss_action_count = 2

        # 스킬1 투사체가 모두 사라진 뒤에 다음 캐릭터 행동
        if boss_action_count == 1:
            if len(naberius_skill1_bullets) == 0:
                boss_action_count = 0
                wait_timer = 0
                next_char_wait_timer = next_char_wait_duration
                moving_index += 1  # ★ 추가: 보스 행동이 끝난 뒤 다음 캐릭터로 넘어감

        # 스킬2 애니메이션이 끝난 뒤에 다음 캐릭터 행동
        if boss_action_count == 2:
            if not naberius_skill2_anim:
                boss_action_count = 0
                wait_timer = 0
                next_char_wait_timer = next_char_wait_duration
                moving_index += 1  # ★ 추가: 보스 행동이 끝난 뒤 다음 캐릭터로 넘어감

    # --- 캐릭터 행동/공격 코드 ---
    # 보스 행동 위치에서도 캐릭터가 행동하도록 조건 수정!
    if moving and moving_index < len(selected_characters) and boss_action_count == 0:
        action_order = sorted(
            range(len(selected_characters)),
            key=lambda i: (-stats[selected_characters[i]]["spd"], i)
        )
        acting_idx = action_order[moving_index]
        acting_name = selected_characters[acting_idx]

        # 1. 스킬 발동 분기
        if selected_skill_idx == acting_idx and skill_ready:
            # --- 성기사 스킬: 3턴간 아군 피해 30% 감소 ---
            if acting_name == "paladin":
                paladin_skill_turn = 3

            # --- 해커 스킬: 3턴간 아군 피해 30% 증가 ---
            elif acting_name == "hacker":
                hacker_skill_turn = 3

            # --- 암살자 스킬: 3턴간 아군 피해 10~40% 중 랜덤 증가 ---
            elif acting_name == "assassin":
                assassin_buff_turn = 3
                assassin_buff_percent = random.choice([0.10, 0.15, 0.20, 0.30, 0.35, 0.40])

            # --- 흑기사 스킬 ---
            elif acting_name == "black knight":
                idx = acting_idx
                if char_hps[idx] > 3000:
                    black_knight_skill_turn = 4
                    black_knight_atk_buff = 19
                    char_hps[idx] = max(0, char_hps[idx] - 3000)

            # --- 구미호 스킬 ---
            elif acting_name == "nine tail fox":
                nine_tail_buff_turn = 3

            # --- 마법사 스킬 ---
            elif acting_name == "wizard":
                damage = stats[acting_name]["atk"] * 30
                total_buff = 1.0
                if hacker_skill_turn > 0:
                    total_buff += 0.3
                if assassin_buff_turn > 0:
                    total_buff += assassin_buff_percent
                if nine_tail_buff_turn > 0:
                    total_buff += nine_tail_atk_buff
                damage = int(damage * total_buff)
                boss_hp = max(0, boss_hp - damage)
                last_damage = damage
                last_damage_time = time.time()
                wizard_buff_turn = 3
                if 'wizard_atk_buff' not in globals():
                    wizard_atk_buff = 0.2

            # --- 의사 스킬 ---
            elif acting_name == "doctor":
                min_hp = min(char_hps)
                min_idx = char_hps.index(min_hp)
                max_hp = stats[selected_characters[min_idx]]["hp"] * 1000
                char_hps[min_idx] = min(char_hps[min_idx] + 2000, max_hp)

            # --- 성녀 스킬 ---
            elif acting_name == "saintess":
                for i in range(len(char_hps)):
                    max_hp = stats[selected_characters[i]]["hp"] * 1000
                    char_hps[i] = min(char_hps[i] + 1000, max_hp)

            # --- 아처 스킬: 버프 적용 추가 ---
            elif acting_name == "acher":
                skill_img, sw, sh = load_scaled_image(
                    r"C:\Users\USER\Desktop\새 폴더\acher skill.png", rect_width, rect_height
                )
                start_x = rect_positions[acting_idx][0] + rect_width // 2 - sw // 2
                start_y = rect_positions[acting_idx][1] + rect_height // 2 - sh // 2
                target_x = blue_rect_x + blue_rect_width // 2 + blue_rect_width // 36 - sw // 2
                target_y = start_y
                # ★ 모든 버프 적용
                total_buff = 1.0
                if hacker_skill_turn > 0:
                    total_buff += 0.3
                if assassin_buff_turn > 0:
                    total_buff += assassin_buff_percent
                if nine_tail_buff_turn > 0:
                    total_buff += nine_tail_atk_buff
                if 'wizard_buff_turn' in globals() and wizard_buff_turn > 0:
                    total_buff += 0.2
                if bard_buff_turn > 0:
                    total_buff += bard_atk_buff
                skill_damage = int(stats[acting_name]["atk"] * 100 * total_buff)
                bullets.append({
                    "img": skill_img,
                    "x": start_x,
                    "y": start_y,
                    "tx": target_x,
                    "ty": target_y,
                    "speed": 18,
                    "done": False,
                    "idx": acting_idx,
                    "is_skill": True,
                    "skill_damage": skill_damage
                })
                bullet_fired = True
                skill_ready = False
                selected_skill_idx = None
                wait_timer = 0
                next_char_wait_timer = 0

            # --- 바드 스킬 ---
            elif acting_name == "bard":
                for i in range(len(char_hps)):
                    max_hp = stats[selected_characters[i]]["hp"] * 1000
                    char_hps[i] = min(char_hps[i] + 700, max_hp)
                bard_buff_turn = 3
                bard_atk_buff = 0.1

            # --- 연금술사 스킬 ---
            elif acting_name == "alchemist":
                alchemist_buff_turn = 3

            # --- 스나이퍼 스킬: 특수 탄약 장전 ---
            elif acting_name == "sniper":
                if sniper_special_ammo == 0:
                    sniper_special_ammo = 1

            # --- 소환술사 스킬: 4턴간 특수 버프(원거리화) ---
            elif acting_name == "summoner":
                summoner_skill_turn = 4  # 4턴 동안 원거리 버프 활성화

            # --- 검사 스킬: 7연타 공격 ---
            elif acting_name == "swordmaster":
                #변수 설정
                swordmaster_skill_active = True
                swordmaster_skill_phase = 1  # 이동 시작
                swordmaster_skill_attack_count = 0
                swordmaster_skill_timer = 12
                skill_ready = False
                selected_skill_idx = None
                swordmaster_skill_idx = acting_idx  # ★ 인덱스 저장


            if acting_name != "acher" and acting_name != "swordmaster":
                skill_ready = False
                selected_skill_idx = None
                moving_index += 1
                rect_moving_back[acting_idx] = False
                wait_timer = 0
                bullet_fired = False
                next_char_wait_timer = next_char_wait_duration
                if boss_hp <= 0:
                    if battle_stage < 4:
                        battle_stage += 1
                        boss_hp = 2000
                        turn = 1
                        moving = False
                        moving_index = 0
                        bullets.clear()
                        skill_ready = True
                        selected_skill_idx = None
                        rect_moving_back = [False for _ in range(4)]
                        wait_timer = 0
                        attack_wait_timer = [0 for _ in range(4)]
                        return_wait_timer = [0 for _ in range(4)]
                    else:
                        running = False

        # --- 원거리 캐릭터 일반공격 처리 ---
        elif (acting_name in ranged_characters or (acting_name == "summoner" and 'summoner_skill_turn' in globals() and summoner_skill_turn > 0)) and not bullet_fired:
            # 소환술사 특수 버프가 활성화된 경우
            if acting_name == "summoner" and 'summoner_skill_turn' in globals() and summoner_skill_turn > 0:
                # 50% 확률로 a1 또는 a2 발사
                if random.random() < 0.5:
                    # summoner skill a1: 공격력의 80배 피해
                    skill_img, sw, sh = load_scaled_image(
                        r"C:\Users\USER\Desktop\새 폴더\summoner skill a1.png", rect_width, rect_height
                    )
                    start_x = rect_positions[acting_idx][0] + rect_width // 2 - sw // 2
                    start_y = rect_positions[acting_idx][1] + rect_height // 2 - sh // 2
                    target_x = blue_rect_x + blue_rect_width // 2 + blue_rect_width // 36 - sw // 2
                    target_y = start_y
                    # 버프 적용
                    total_buff = 1.0
                    if hacker_skill_turn > 0:
                        total_buff += 0.3
                    if assassin_buff_turn > 0:
                        total_buff += assassin_buff_percent
                    if nine_tail_buff_turn > 0:
                        total_buff += nine_tail_atk_buff
                    if 'wizard_buff_turn' in globals() and wizard_buff_turn > 0:
                        total_buff += 0.2
                    if bard_buff_turn > 0:
                        total_buff += bard_atk_buff
                    skill_damage = int(stats[acting_name]["atk"] * 80 * total_buff)
                    bullets.append({
                        "img": skill_img,
                        "x": start_x,
                        "y": start_y,
                        "tx": target_x,
                        "ty": target_y,
                        "speed": 14,
                        "done": False,
                        "idx": acting_idx,
                        "is_skill": True,
                        "skill_damage": skill_damage,
                        "summoner_type": "a1"
                    })
                else:
                    # summoner skill a2: 공격력의 10배 피해 + 체력 회복
                    skill_img, sw, sh = load_scaled_image(
                        r"C:\Users\USER\Desktop\새 폴더\summoner skill a2.png", rect_width, rect_height
                    )
                    start_x = rect_positions[acting_idx][0] + rect_width // 2 - sw // 2
                    start_y = rect_positions[acting_idx][1] + rect_height // 2 - sh // 2
                    target_x = blue_rect_x + blue_rect_width // 2 + blue_rect_width // 36 - sw // 2
                    target_y = start_y
                    # 버프 적용
                    total_buff = 1.0
                    if hacker_skill_turn > 0:
                        total_buff += 0.3
                    if assassin_buff_turn > 0:
                        total_buff += assassin_buff_percent
                    if nine_tail_buff_turn > 0:
                        total_buff += nine_tail_atk_buff
                    if 'wizard_buff_turn' in globals() and wizard_buff_turn > 0:
                        total_buff += 0.2
                    if bard_buff_turn > 0:
                        total_buff += bard_atk_buff
                    skill_damage = int(stats[acting_name]["atk"] * 10 * total_buff)
                    bullets.append({
                        "img": skill_img,
                        "x": start_x,
                        "y": start_y,
                        "tx": target_x,
                        "ty": target_y,
                        "speed": 14,
                        "done": False,
                        "idx": acting_idx,
                        "is_skill": True,
                        "skill_damage": skill_damage,
                        "summoner_type": "a2"
                    })
                bullet_fired = True
                wait_timer = 0
                continue  # 투사체 발사 후 반드시 루프를 빠져나가야 함!

            # 스나이퍼가 스킬을 쓴 턴에는 일반공격을 건너뜀
            if acting_name == "sniper" and selected_skill_idx == acting_idx and skill_ready:
                pass
            else:
                # 스나이퍼 특수 탄약 발사: 모든 버프 적용
                if acting_name == "sniper" and sniper_special_ammo > 0:
                    bullet_img, bw, bh = sniper_skill_img, sniper_skill_w, sniper_skill_h
                    start_x = rect_positions[acting_idx][0] + rect_width // 2 - bw // 2
                    start_y = rect_positions[acting_idx][1] + rect_height // 2 - bh // 2
                    target_x = blue_rect_x + blue_rect_width // 2 + blue_rect_width // 36 - bw // 2
                    target_y = start_y
                    # ★ 모든 버프 적용
                    total_buff = 1.0
                    if hacker_skill_turn > 0:
                        total_buff += 0.3
                    if assassin_buff_turn > 0:
                        total_buff += assassin_buff_percent
                    if nine_tail_buff_turn > 0:
                        total_buff += nine_tail_atk_buff
                    if 'wizard_buff_turn' in globals() and wizard_buff_turn > 0:
                        total_buff += 0.2
                    if bard_buff_turn > 0:
                        total_buff += bard_atk_buff
                    special_damage = int(stats[acting_name]["atk"] * 100 * total_buff)
                    bullets.append({
                        "img": bullet_img,
                        "x": start_x,
                        "y": start_y,
                        "tx": target_x,
                        "ty": target_y,
                        "speed": 9,
                        "done": False,
                        "idx": acting_idx,
                        "is_special": True,
                        "special_damage": special_damage
                    })
                    bullet_fired = True
                    wait_timer = 0
                    sniper_special_ammo = 0
                else:
                    bullet_img, bw, bh = projectile_imgs[acting_name]
                    start_x = rect_positions[acting_idx][0] + rect_width // 2 - bw // 2
                    start_y = rect_positions[acting_idx][1] + rect_height // 2 - bh // 2
                    target_x = blue_rect_x + blue_rect_width // 2 + blue_rect_width // 36 - bw // 2
                    target_y = start_y
                    bullets.append({
                        "img": bullet_img,
                        "x": start_x,
                        "y": start_y,
                        "tx": target_x,
                        "ty": target_y,
                        "speed": 9,
                        "done": False,
                        "idx": acting_idx
                    })
                    bullet_fired = True
                    wait_timer = 0
                continue  # 투사체 발사 후 반드시 루프를 빠져나가야 함!

        # --- 근거리 캐릭터 처리 ---
        elif acting_name not in ranged_characters or (acting_name == "summoner" and ('summoner_skill_turn' not in globals() or summoner_skill_turn == 0)):
            # 소환술사 특수 버프가 진행 중이면 근접공격을 건너뜀
            if acting_name == "summoner" and 'summoner_skill_turn' in globals() and summoner_skill_turn > 0:
                pass  # 버프가 있으면 근접공격을 하지 않음
            elif acting_name == "swordmaster" and swordmaster_skill_active:
                pass
            else:
                # 근접 캐릭터 이동/공격/복귀 처리
                cur_x, cur_y = rect_positions[acting_idx]
                if not rect_moving_back[acting_idx]:
                    target_x, target_y = rect_target_positions[acting_idx]
                else:
                    target_x, target_y = rect_original_positions[acting_idx]

                dx = target_x - cur_x
                dy = target_y - cur_y
                if not rect_moving_back[acting_idx]:
                    dy = 0
                    target_y = cur_y

                dist = (dx**2 + dy**2) ** 0.5

                if dist > move_speed and attack_wait_timer[acting_idx] == 0 and return_wait_timer[acting_idx] == 0:
                    rect_positions[acting_idx][0] += move_speed * dx / dist
                    rect_positions[acting_idx][1] += move_speed * dy / dist
                elif dist <= move_speed and attack_wait_timer[acting_idx] < 30 and not rect_moving_back[acting_idx]:
                    attack_wait_timer[acting_idx] += 1
                elif dist <= move_speed and attack_wait_timer[acting_idx] >= 30 and not rect_moving_back[acting_idx] and return_wait_timer[acting_idx] == 0:
                    extra_atk = 0
                    if black_knight_skill_turn > 0 and acting_name == "black knight":
                        extra_atk = black_knight_atk_buff
                    damage = (stats[acting_name]["atk"] + extra_atk) * 5
                    total_buff = 1.0
                    if hacker_skill_turn > 0:
                        total_buff += 0.3
                    if assassin_buff_turn > 0:
                        total_buff += assassin_buff_percent
                    if nine_tail_buff_turn > 0:
                        total_buff += nine_tail_atk_buff
                    if 'wizard_buff_turn' in globals() and wizard_buff_turn > 0:
                        total_buff += 0.2
                    if bard_buff_turn > 0:
                        total_buff += bard_atk_buff
                    damage = int(damage * total_buff)
                    boss_hp = max(0, boss_hp - damage)
                    if black_knight_skill_turn > 0 and acting_name == "black knight":
                        idx = acting_idx
                        max_hp = stats[acting_name]["hp"] * 1000
                        char_hps[idx] = min(char_hps[idx] + 250, max_hp)
                    last_damage = damage
                    last_damage_time = time.time()
                    bullet_fired = False
                    boss_hit_anim = True
                    boss_hit_anim_timer = 8
                    wait_timer = 0
                    return_wait_timer[acting_idx] = 30
                elif dist <= move_speed and return_wait_timer[acting_idx] > 0 and not rect_moving_back[acting_idx]:
                    return_wait_timer[acting_idx] -= 1
                    if return_wait_timer[acting_idx] == 0:
                        rect_moving_back[acting_idx] = True
                        attack_wait_timer[acting_idx] = 0
                elif rect_moving_back[acting_idx]:
                    dx = target_x - cur_x
                    dy = target_y - cur_y
                    dist = (dx**2 + dy**2) ** 0.5
                    if dist > move_speed:
                        rect_positions[acting_idx][0] += move_speed * dx / dist
                        rect_positions[acting_idx][1] += move_speed * dy / dist
                    else:
                        rect_positions[acting_idx][0] = target_x
                        rect_positions[acting_idx][1] = target_y
                        moving_index += 1
                        rect_moving_back[acting_idx] = False
                        bullet_fired = False
                        last_damage_time = time.time()
                        return_wait_timer[acting_idx] = 0
                        attack_wait_timer[acting_idx] = 0
                        if boss_hp <= 0:
                            if battle_stage < 4:
                                battle_stage += 1
                                boss_hp = 2000
                                turn = 1
                                moving = False
                                moving_index = 0
                                bullets.clear()
                                skill_ready = True
                                selected_skill_idx = None
                                rect_moving_back = [False for _ in range(4)]
                                wait_timer = 0
                            else:
                                running = False

    # --- 턴 종료 체크 (모든 캐릭터 행동이 끝난 뒤) ---
    if moving and moving_index == len(selected_characters):
        moving = False
        turn += 1
        bullets.clear()
        skill_ready = True
        selected_skill_idx = None
        rect_moving_back = [False for _ in range(4)]
        wait_timer = 0
        attack_wait_timer = [0 for _ in range(4)]
        return_wait_timer = [0 for _ in range(4)]
        boss_action_count = 0  # ★ 나베리우스 행동 초기화!

        if paladin_skill_turn > 0:
            paladin_skill_turn -= 1
        if hacker_skill_turn > 0:
            hacker_skill_turn -= 1
        if assassin_buff_turn > 0:
            assassin_buff_turn -= 1
            if assassin_buff_turn == 0:
                assassin_buff_percent = 0
        if black_knight_skill_turn > 0:
            black_knight_skill_turn -= 1
            if black_knight_skill_turn == 0:
                black_knight_atk_buff = 0
        if nine_tail_buff_turn > 0:
            nine_tail_buff_turn -= 1
        if 'wizard_buff_turn' in globals() and wizard_buff_turn > 0:
            wizard_buff_turn -= 1
        if bard_buff_turn > 0:
            bard_buff_turn -= 1
            if bard_buff_turn == 0:
                bard_atk_buff = 0
        if alchemist_buff_turn > 0:
            for i in range(len(char_hps)):
                max_hp = stats[selected_characters[i]]["hp"] * 1000
                char_hps[i] = min(char_hps[i] + 400, max_hp)
            alchemist_buff_turn -= 1
        # ★ 소환술사 버프 턴 감소 추가
        if 'summoner_skill_turn' in globals() and summoner_skill_turn > 0:
            summoner_skill_turn -= 1
        if boss_hp <= 0:
            if battle_stage < 4:
                battle_stage += 1
                boss_hp = 2000
                turn = 1
                moving = False
                moving_index = 0
                bullets.clear()
                skill_ready = True
                selected_skill_idx = None
                rect_moving_back = [False for _ in range(4)]
                wait_timer = 0
                attack_wait_timer = [0 for _ in range(4)]
                return_wait_timer = [0 for _ in range(4)]
            else:
                running = False



    # 검사 스킬 처리
    if swordmaster_skill_active:
        idx = swordmaster_skill_idx
        # 1. 이동
        if swordmaster_skill_phase == 1:
            # m1 이미지로 이미 그려짐
            cur_x, cur_y = rect_positions[idx]
            target_x, target_y = rect_target_positions[idx]
            dx = target_x - cur_x
            dy = target_y - cur_y
            dist = (dx**2 + dy**2) ** 0.5
            if dist > move_speed:
                rect_positions[idx][0] += move_speed * dx / dist
                rect_positions[idx][1] += move_speed * dy / dist
            else:
                swordmaster_skill_phase = 2
                swordmaster_skill_timer = 18  # 0.3초 대기
        # 2. 대기
        elif swordmaster_skill_phase == 2:
            # m1 이미지로 이미 그려짐
            swordmaster_skill_timer -= 1
            if swordmaster_skill_timer <= 0:
                swordmaster_skill_phase = 3
                swordmaster_skill_attack_count = 0
                swordmaster_skill_timer = 12  # 0.2초 대기
        # 3. 7연타 공격
        elif swordmaster_skill_phase == 3:
            # m2 이미지로 그려짐
            if swordmaster_skill_attack_count < 7:
                if swordmaster_skill_timer == 6:
                    total_buff = 1.0
                    if hacker_skill_turn > 0:
                        total_buff += 0.3
                   
                    if assassin_buff_turn > 0:
                        total_buff += assassin_buff_percent
                    if nine_tail_buff_turn > 0:
                        total_buff += nine_tail_atk_buff
                    if 'wizard_buff_turn' in globals() and wizard_buff_turn > 0:
                        total_buff += 0.2
                    if bard_buff_turn > 0:
                        total_buff += bard_atk_buff
                    damage = int(stats["swordmaster"]["atk"] * 15 * total_buff)
                    boss_hp = max(0, boss_hp - damage)
                    last_damage = damage
                    last_damage_time = time.time()
                    boss_hit_anim = True
                    boss_hit_anim_timer = 8
                swordmaster_skill_timer -= 1
                if swordmaster_skill_timer <= 0:
                    swordmaster_skill_attack_count += 1
                    swordmaster_skill_timer = 12  # 0.2초 대기
            else:
                # 마지막 공격 후 m1 이미지로 복귀 전 대기
                swordmaster_skill_phase = 5
                swordmaster_skill_timer = 120  # 2초 대기
        # 5. 복귀 전 대기
        elif swordmaster_skill_phase == 5:
            # m1 이미지로 그려짐
            swordmaster_skill_timer -= 1
            if swordmaster_skill_timer <= 0:
                swordmaster_skill_phase = 4  # 복귀 시작
        # 4. 복귀
        elif swordmaster_skill_phase == 4:
            # m1 이미지로 그려짐
            cur_x, cur_y = rect_positions[idx]
            orig_x, orig_y = rect_original_positions[idx]
            dx = orig_x - cur_x
            dy = orig_y - cur_y
            dist = (dx**2 + dy**2) ** 0.5
            if dist > move_speed:
                rect_positions[idx][0] += move_speed * dx / dist
                rect_positions[idx][1] += move_speed * dy / dist
            else:
                swordmaster_skill_active = False
                swordmaster_skill_phase = 0
                swordmaster_skill_idx = None
                moving_index += 1
                rect_moving_back[idx] = False
                wait_timer = 0
                bullet_fired = False
                next_char_wait_timer = next_char_wait_duration
                # 복귀 후 평상시 이미지로 자동 변경됨
               
                if boss_hp <= 0:
                    if battle_stage < 4:
                        battle_stage += 1
                        boss_hp = 2000
                        turn = 1
                        moving = False
                        moving_index = 0
                        bullets.clear()
                        skill_ready = True
                        selected_skill_idx = None
                        rect_moving_back = [False for _ in range(4)]
                        wait_timer = 0
                        attack_wait_timer = [0 for _ in range(4)]
                        return_wait_timer = [0 for _ in range(4)]
                    else:
                        running = False

# --- 게임 종료 후 정리 ---
pygame.quit()