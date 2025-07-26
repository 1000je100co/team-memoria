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

# 초록색 사각형 설정 (더 왼쪽으로 이동)
green_rect_width, green_rect_height = 100, 100
green_rect_color = (0, 200, 0)
green_left_margin, green_bottom_margin, green_horizontal_gap = 240, 40, 30  # 340에서 240으로 변경
green_rect_y = 700 - green_rect_height - green_bottom_margin

# 갈색 버튼 설정 (초록색 사각형 기준 오른쪽, 위치 자동 조정)
brown_rect_width, brown_rect_height = 200, 80
brown_rect_color = (139, 69, 19)
brown_rect_x = green_left_margin + 4 * (green_rect_width + green_horizontal_gap) + 30
brown_rect_y = green_rect_y

# 핑크색 사각형 이동 관련 변수
moving = False
moving_index = 0
move_speed = 14  # 14 속도로 이동
wait_timer = 0   # 도착 후 잠시 멈춤을 위한 변수
wait_duration = 20  # 프레임 단위로 멈추는 시간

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

# 이미지 불러오기 및 비율 유지
def load_scaled_image(path, box_w, box_h):
    img_raw = pygame.image.load(path)
    img_rect = img_raw.get_rect()
    img_w, img_h = img_rect.size
    scale = min(box_w / img_w, box_h / img_h)
    new_w = int(img_w * scale)
    new_h = int(img_h * scale)
    img = pygame.transform.smoothscale(img_raw, (new_w, new_h))
    return img, new_w, new_h

paladin_img, paladin_w, paladin_h = load_scaled_image(r"C:\Users\USER\Desktop\새 폴더\paladin.png", rect_width, rect_height)
sniper_img, sniper_w, sniper_h = load_scaled_image(r"C:\Users\USER\Desktop\새 폴더\sniper.png", rect_width, rect_height)
hacker_img, hacker_w, hacker_h = load_scaled_image(r"C:\Users\USER\Desktop\새 폴더\hacker.png", rect_width, rect_height)
wizard_img, wizard_w, wizard_h = load_scaled_image(r"C:\Users\USER\Desktop\새 폴더\wizard.png", rect_width, rect_height)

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

    # 분홍색 사각형 및 이미지 그리기
    for idx, pos in enumerate(rect_positions):
        if idx == 0:
            img_x = pos[0] + (rect_width - paladin_w) // 2
            img_y = pos[1] + (rect_height - paladin_h) // 2
            screen.blit(paladin_img, (img_x, img_y))
        elif idx == 1:
            img_x = pos[0] + (rect_width - sniper_w) // 2
            img_y = pos[1] + (rect_height - sniper_h) // 2
            screen.blit(sniper_img, (img_x, img_y))
        elif idx == 2:
            img_x = pos[0] + (rect_width - hacker_w) // 2
            img_y = pos[1] + (rect_height - hacker_h) // 2
            screen.blit(hacker_img, (img_x, img_y))
        elif idx == 3:
            img_x = pos[0] + (rect_width - wizard_w) // 2
            img_y = pos[1] + (rect_height - wizard_h) // 2
            screen.blit(wizard_img, (img_x, img_y))
        else:
            pygame.draw.rect(screen, rect_color, (*pos, rect_width, rect_height))

    # 초록색 사각형 그리기
    for i in range(4):
        green_rect_x = green_left_margin + i * (green_rect_width + green_horizontal_gap)
        pygame.draw.rect(screen, green_rect_color, (green_rect_x, green_rect_y, green_rect_width, green_rect_height))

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
