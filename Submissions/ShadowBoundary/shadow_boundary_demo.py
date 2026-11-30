from pico2d import *


WIDTH, HEIGHT = 800, 450
FPS = 60
GRAVITY = 1500
PLAYER_SPEED = 250
JUMP_SPEED = 560
GROUND_Y = 58

STAGES = (
    {
        "name": "경계의 문",
        "box_x": 340,
        "switch_x": 600,
        "exit_world": "그림자",
        "door_x": 720,
        "door_y": 370,
        "platforms": {
            "현실": [(110, 280, 125), (390, 560, 255)],
            "그림자": [(250, 420, 190), (530, 700, 320), (660, 780, 370)],
        },
    },
    {
        "name": "엇갈린 발판",
        "box_x": 390,
        "switch_x": 630,
        "exit_world": "현실",
        "door_x": 730,
        "door_y": 375,
        "platforms": {
            "현실": [(270, 440, 195), (550, 720, 325), (680, 790, 375)],
            "그림자": [(130, 300, 130), (410, 580, 260)],
        },
    },
    {
        "name": "마지막 경계",
        "box_x": 270,
        "switch_x": 615,
        "exit_world": "그림자",
        "door_x": 730,
        "door_y": 375,
        "platforms": {
            "현실": [(115, 290, 130), (395, 570, 260)],
            "그림자": [(260, 435, 195), (540, 710, 325), (670, 790, 375)],
        },
    },
)


class Player:
    def __init__(self):
        self.x = 100
        self.y = GROUND_Y
        self.vy = 0
        self.direction = 1
        self.on_ground = True
        self.frame = 0
        self.anim_time = 0

    def update(self, dt, keys, platforms):
        moving = 0
        if SDLK_LEFT in keys or SDLK_a in keys:
            moving -= 1
        if SDLK_RIGHT in keys or SDLK_d in keys:
            moving += 1
        if moving:
            self.direction = moving
            self.x += moving * PLAYER_SPEED * dt
        self.x = max(22, min(WIDTH - 22, self.x))

        old_y = self.y
        self.vy -= GRAVITY * dt
        self.y += self.vy * dt
        self.on_ground = False

        if self.vy <= 0:
            for left, right, top in [(0, WIDTH, GROUND_Y), *platforms]:
                overlaps = self.x + 18 > left and self.x - 18 < right
                crossed_top = old_y >= top and self.y <= top
                if overlaps and crossed_top:
                    self.y = top
                    self.vy = 0
                    self.on_ground = True
                    break

        if moving:
            self.anim_time += dt
            self.frame = int(self.anim_time * 10) % 8
        else:
            self.frame = 0

    def jump(self):
        if self.on_ground:
            self.vy = JUMP_SPEED
            self.on_ground = False

    def draw(self):
        x, y = self.x, self.y
        facing = self.direction
        shirt = (246, 202, 112) if self.frame == 0 else (246, 185, 90)
        draw_circle(x, y + 44, 13, 43, 74, 91, filled=True)
        draw_rectangle(x - 11, y + 6, x + 11, y + 34, *shirt, filled=True)
        draw_rectangle(x - 20, y + 27, x + 20, y + 33, 54, 105, 78, filled=True)
        draw_line(x + facing * 10, y + 27, x + facing * 22, y + 12, 244, 194, 139)
        draw_line(x - facing * 10, y + 27, x - facing * 18, y + 15, 244, 194, 139)
        step = 5 if self.frame % 2 else -5
        draw_line(x - 5, y + 7, x - 8 + step, y - 2, 42, 54, 72)
        draw_line(x + 5, y + 7, x + 8 - step, y - 2, 42, 54, 72)
        draw_rectangle(x - 15 + step, y - 5, x - 4 + step, y, 35, 40, 54, filled=True)
        draw_rectangle(x + 4 - step, y - 5, x + 15 - step, y, 35, 40, 54, filled=True)


class ShadowBoundaryDemo:
    def __init__(self):
        self.reset()

    def reset(self):
        self.load_stage(0)
        self.keys = set()
        self.won = False
        self.finished = False
        self.running = True

    def restart_stage(self):
        self.load_stage(self.stage_index)
        self.keys = set()
        self.won = False
        self.finished = False

    def load_stage(self, stage_index):
        self.stage_index = stage_index
        self.stage = STAGES[stage_index]
        self.player = Player()
        self.box_x = self.stage["box_x"]
        self.box_y = GROUND_Y + 18
        self.box_vx = 0
        self.box_vy = 0
        self.world_index = 0

    def advance_stage(self):
        if self.stage_index + 1 == len(STAGES):
            self.finished = True
            self.won = True
            return
        self.load_stage(self.stage_index + 1)
        self.keys = set()
        self.won = False

    @property
    def world_name(self):
        return ("현실", "그림자")[self.world_index]

    @property
    def platforms(self):
        return self.stage["platforms"][self.world_name]

    @property
    def switch_on(self):
        return (
            abs(self.box_x - self.stage["switch_x"]) < 27
            and abs(self.box_y - (GROUND_Y + 18)) < 3
        )

    @property
    def door_open(self):
        return self.switch_on and self.world_name == self.stage["exit_world"]

    def handle_events(self):
        for event in get_events():
            if event.type == SDL_QUIT:
                self.running = False
            elif event.type == SDL_KEYDOWN:
                was_pressed = event.key not in self.keys
                self.keys.add(event.key)
                if event.key == SDLK_ESCAPE:
                    self.running = False
                elif was_pressed and (event.key == SDLK_SPACE or event.key == SDLK_UP):
                    self.player.jump()
                elif was_pressed and event.key == SDLK_z and not self.won:
                    self.world_index = 1 - self.world_index
                elif was_pressed and event.key == SDLK_r:
                    self.restart_stage()
                elif was_pressed and event.key == SDLK_RETURN and self.won:
                    if self.finished:
                        self.reset()
                    else:
                        self.advance_stage()
            elif event.type == SDL_KEYUP:
                self.keys.discard(event.key)

    def update(self, dt):
        if self.won:
            return

        old_box_y = self.box_y
        pushing = SDLK_e in self.keys
        player_near_box = (
            abs(self.player.x - self.box_x) < 58
            and abs(self.player.y - (self.box_y - 18)) < 16
        )
        push_direction = 1 if self.player.x < self.box_x else -1
        old_player_x = self.player.x

        self.player.update(dt, set() if pushing and player_near_box else self.keys, self.platforms)

        if not pushing and abs(self.player.y - (self.box_y - 18)) < 12:
            if old_player_x < self.box_x and self.player.x + 18 > self.box_x - 18:
                self.player.x = self.box_x - 36
            elif old_player_x > self.box_x and self.player.x - 18 < self.box_x + 18:
                self.player.x = self.box_x + 36

        if pushing and player_near_box:
            self.player.direction = push_direction
            self.box_vx += push_direction * 720 * dt
        self.box_vx *= 0.80
        self.box_vx = max(-220, min(220, self.box_vx))
        self.box_x += self.box_vx * dt
        self.box_x = max(25, min(WIDTH - 25, self.box_x))

        self.box_vy -= GRAVITY * dt
        self.box_y += self.box_vy * dt
        if self.box_y - 18 < GROUND_Y:
            self.box_y = GROUND_Y + 18
            self.box_vy = 0
        else:
            for left, right, top in self.platforms:
                overlaps = self.box_x + 18 > left and self.box_x - 18 < right
                crossed_top = old_box_y - 18 >= top and self.box_y - 18 <= top
                if overlaps and crossed_top and self.box_vy <= 0:
                    self.box_y = top + 18
                    self.box_vy = 0
                    break

        if pushing and player_near_box:
            self.player.x = self.box_x - push_direction * 38

        if (
            self.door_open
            and self.player.x >= self.stage["door_x"]
            and self.player.y >= self.stage["door_y"] - 4
        ):
            self.won = True

    def draw_world(self):
        if self.world_index == 0:
            draw_rectangle(0, 0, WIDTH, HEIGHT, 174, 218, 245, filled=True)
            draw_rectangle(0, 0, WIDTH, GROUND_Y, 104, 170, 114, filled=True)
            draw_rectangle(0, GROUND_Y - 10, WIDTH, GROUND_Y, 94, 126, 77, filled=True)
            for x in range(0, WIDTH, 18):
                draw_line(x, 58, x + 7, 68, 127, 185, 94)
            platform_color = (96, 123, 112)
            accent = (245, 204, 100)
        else:
            draw_rectangle(0, 0, WIDTH, HEIGHT, 30, 34, 64, filled=True)
            draw_rectangle(0, 0, WIDTH, GROUND_Y, 65, 53, 105, filled=True)
            draw_rectangle(0, GROUND_Y - 10, WIDTH, GROUND_Y, 77, 67, 126, filled=True)
            platform_color = (145, 105, 207)
            accent = (165, 226, 255)

        for left, right, top in self.platforms:
            draw_rectangle(left, top - 18, right, top, *platform_color, filled=True)
            draw_rectangle(left, top - 4, right, top + 1, *accent, filled=True)

        switch_x = self.stage["switch_x"]
        plate_color = (92, 238, 170) if self.switch_on else (231, 125, 88)
        draw_rectangle(switch_x - 26, GROUND_Y, switch_x + 26, GROUND_Y + 8, *plate_color, filled=True)

        door_x = self.stage["door_x"]
        door_y = self.stage["door_y"]
        door_color = (92, 238, 170) if self.door_open else (90, 83, 106)
        draw_rectangle(door_x - 26, door_y, door_x + 26, min(HEIGHT, door_y + 76), *door_color, filled=True)
        draw_rectangle(
            door_x - 16,
            door_y + 10,
            door_x + 16,
            min(HEIGHT - 8, door_y + 66),
            38,
            42,
            63,
            filled=True,
        )

    def draw(self):
        clear_canvas()
        self.draw_world()

        draw_rectangle(
            self.box_x - 18,
            self.box_y - 18,
            self.box_x + 18,
            self.box_y + 18,
            198,
            132,
            74,
            filled=True,
        )
        draw_rectangle(
            self.box_x - 12,
            self.box_y - 12,
            self.box_x + 12,
            self.box_y + 12,
            225,
            178,
            112,
        )
        self.player.draw()

        if self.won:
            draw_rectangle(100, 160, 700, 300, 20, 24, 42, 235, filled=True)
            for index in range(len(STAGES)):
                color = (110, 238, 190) if self.finished or index == self.stage_index else (115, 125, 150)
                draw_circle(330 + index * 70, 230, 15, *color, filled=True)

        update_canvas()

    def run(self):
        while self.running:
            self.handle_events()
            self.update(1 / FPS)
            self.draw()
            delay(1 / FPS)


def main():
    open_canvas(WIDTH, HEIGHT)
    game = ShadowBoundaryDemo()
    game.run()
    close_canvas()


if __name__ == "__main__":
    main()
