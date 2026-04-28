import pygame as py
import random
import sys
import time

class puyo:
    def types(self):
        self.images = {
            'あまおう': py.image.load('あまおう.png').convert_alpha(),
            'とちおとめ': py.image.load('とちおとめ.png').convert_alpha(),
            '紅ほっぺ': py.image.load('紅ほっぺ.png').convert_alpha(),
            'ミルキーベリー': py.image.load('ミルキーベリー.png').convert_alpha(),
            'green': py.image.load('green.png').convert_alpha()
        }

        return self.images


# ぷよペアクラスの定義
class PuyoPair:
    def __init__(self, screen, shape=None):
        self.screen = screen
        self.grid_width = screen.get_grid_width()
        self.grid_height = screen.get_grid_height()
        self.cell_size = screen.get_cell_size()

        if shape is None:
            self.shapes = random.choices(['あまおう', 'とちおとめ', '紅ほっぺ', 'ミルキーベリー'], k=2)
        else:
            self.shapes = shape
        
        self.images = [screen.instruction_controllingPuyo(shape) for shape in self.shapes]
        self.x = self.grid_width // 2
        self.y = 0
        self.orientation = 0  # 0: vertical, 1: horizontal, 2: vertical flipped, 3: horizontal flipped
        
        self.turns_until_green = [11, 12]  # Initialize turns until green for both Puyos

    def draw(self):
        for i in range(2):
            if self.images[i]:
                if self.orientation == 0:
                    offset_x, offset_y = self.x, self.y + i
                elif self.orientation == 1:
                    offset_x, offset_y = self.x + i, self.y
                elif self.orientation == 2:
                    offset_x, offset_y = self.x, self.y - i
                else:  # self.orientation == 3
                    offset_x, offset_y = self.x - i, self.y
                self.screen.get_screen().blit(self.images[i], (offset_x * self.cell_size, offset_y * self.cell_size))
    
    def move_left(self):
        if self.is_valid_position(self.x - 1, self.y):
            self.x -= 1
    
    def move_right(self):
        if self.is_valid_position(self.x + 1, self.y):
            self.x += 1
    
    def rotate(self):
        new_orientation = (self.orientation + 1) % 4
        if self.is_valid_position_after_rotation(new_orientation):
            self.orientation = new_orientation
    
    def move_down(self):
        if self.is_valid_position(self.x, self.y + 1):
            self.y += 1
        else:
            self.lock_to_grid()
            control = puyo_Control() 
            control.clear_puyos(self.screen)
            return False
        return True
    
    def is_valid_position(self, x, y):
        for i in range(2):
            if self.orientation == 0:
                offset_x, offset_y = x, y + i
            elif self.orientation == 1:
                offset_x, offset_y = x + i, y
            elif self.orientation == 2:
                offset_x, offset_y = x, y - i
            else:  # self.orientation == 3
                offset_x, offset_y = x - i, self.y
            if offset_y >= self.grid_height or offset_x < 0 or offset_x >= self.grid_width:
                return False
            if self.screen.get_grid()[offset_y][offset_x] is not None:
                return False
        return True
    
    
    def is_valid_position_after_rotation(self, new_orientation):
        for i in range(2):
            if new_orientation == 0:
                offset_x, offset_y = self.x, self.y + i
            elif new_orientation == 1:
                offset_x, offset_y = self.x + i, self.y
            elif new_orientation == 2:
                offset_x, offset_y = self.x, self.y - i
            else:  # new_orientation == 3
                offset_x, offset_y = self.x - i, self.y
            if offset_y >= self.grid_height or offset_x < 0 or offset_x >= self.grid_width:
                return False
            if self.screen.get_grid()[offset_y][offset_x] is not None:
                return False
        return True
    
    def lock_to_grid(self):
        for i in range(2):
            if self.orientation == 0:
                offset_x, offset_y = self.x, self.y + i
            elif self.orientation == 1:
                offset_x, offset_y = self.x + i, self.y
            elif self.orientation == 2:
                offset_x, offset_y = self.x, self.y - i
            else:  # self.orientation == 3
                offset_x, offset_y = self.x - i, self.y
            self.screen.get_grid()[offset_y][offset_x] = self.shapes[i]

    def decrement_turns_until_green(self):
        for i in range(2):
            self.turns_until_green[i] -= 1
            if self.turns_until_green[i] == 0:
                self.shapes[i] = 'green'
                self.images[i] = self.screen.instruction_controllingPuyo('green')


class puyo_Control:
    def __init__(self) -> None:
        self.fall_count = 0
    def dis_puyos(self,screen, cleared_positions):
        for x, y in cleared_positions:
            for row in range(y - 1, -1, -1):
                if screen.get_grid()[row][x] is not None:
                    screen.get_grid()[row + 1][x] = screen.get_grid()[row][x]
                    screen.get_grid()[row][x] = None

    def clear_puyos(self, screen):
        while True:
            moved = False
            for x in range(screen.get_grid_width()):
                for y in range(screen.get_grid_height() - 2, -1, -1):
                    if screen.get_grid()[y][x] is not None and screen.get_grid()[y + 1][x] is None:
                        screen.get_grid()[y + 1][x] = screen.get_grid()[y][x]
                        screen.get_grid()[y][x] = None
                        moved = True
            if not moved:
                break

        board = Board()
        while board.Deletepuyo(screen):
            moved = False
            for x in range(screen.get_grid_width()):
                for y in range(screen.get_grid_height() - 2, -1, -1):
                    if screen.get_grid()[y][x] is not None and screen.get_grid()[y + 1][x] is None:
                        screen.get_grid()[y + 1][x] = screen.get_grid()[y][x]
                        screen.get_grid()[y][x] = None
                        moved = True
            if not moved:
                break

    def confirm_level(self,selected_level):
        return selected_level

    def increment_fall_count(self):
        self.fall_count += 1

    def get_fall_count(self):
        return self.fall_count




class Board():
    def Deletepuyo(self, screen):
        to_clear = set()
        visited = [[False for _ in range(screen.get_grid_width())] for _ in range(screen.get_grid_height())]

        def dfs(x, y, shape):
            stack = [(x, y)]
            cluster = set()
            while stack:
                cx, cy = stack.pop()
                if not (0 <= cx < screen.get_grid_width() and 0 <= cy < screen.get_grid_height()):
                    continue
                if visited[cy][cx] or screen.get_grid()[cy][cx] != shape:
                    continue
                visited[cy][cx] = True
                cluster.add((cx, cy))
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    stack.append((cx + dx, cy + dy))
            return cluster

        for y in range(screen.get_grid_height()):
            for x in range(screen.get_grid_width()):
                if screen.get_grid()[y][x] is not None and not visited[y][x]:
                    shape = screen.get_grid()[y][x]
                    if shape == 'green':
                        continue  # green puyos are not cleared
                    cluster = dfs(x, y, shape)
                    if len(cluster) >= 4:
                        to_clear.update(cluster)

        if to_clear:
            for x, y in to_clear:
                screen.get_grid()[y][x] = None

            screen.update_score(len(to_clear) * 10)
            control = puyo_Control()
            control.dis_puyos(screen, to_clear)

        return bool(to_clear)

    def ControlingPuyo(self, current_puyo):
        for event in py.event.get():
            if event.type == py.QUIT:
                py.quit()
                sys.exit()
            elif event.type == py.KEYDOWN:
                if event.key == py.K_a:
                    current_puyo.move_left()
                elif event.key == py.K_d:
                    current_puyo.move_right()
                elif event.key == py.K_s:
                    current_puyo.rotate()

    def FreezePuyo(self, num_transformations,grid_width,grid,grid_height):
        non_green_puyos = [(x, y) for x in range(grid_width) for y in range(grid_height) if grid[y][x] is not None and grid[y][x] != 'green']
        if len(non_green_puyos) < num_transformations:
            num_transformations = len(non_green_puyos)
        if num_transformations > 0:
            random_puyos = random.sample(non_green_puyos, num_transformations)
            for x, y in random_puyos:
                grid[y][x] = 'green'

    def dis_score(self,font,score,screen,screen_width):
        score_text = font.render(f'Score: {score}', True, (0, 0, 0))
        screen.blit(score_text, (screen_width - 180, 20))


class MainScreen:
    def __init__(self, selected_level="NORMAL"):
        self.current_screen = 'main'
        self.selected_level = selected_level  # 初期表示のレベルを設定

    def instruction_levelSelect(self, font, screen):
        text1 = font.render("SELECT LEVEL", True, (0, 0, 0))
        text1_rect = text1.get_rect(center=(130 + 50, 150 + 50))  # ボタンの中心に合わせて配置
        screen.blit(text1, text1_rect)

    def instoruction_GameStart(self, font, screen):
        text2 = font.render("GAME START", True, (0, 0, 0))
        text2_rect = text2.get_rect(center=(270 + 50, 150 + 50))  # ボタンの中心に合わせて配置
        screen.blit(text2, text2_rect)

    def dis_MainScreen(self):
        py.init()
        screen = py.display.set_mode((500, 400))
        py.display.set_caption("itiPUYO_MainScreen")

        self.button1 = py.Rect(130, 150, 100, 100)
        self.button2 = py.Rect(270, 150, 100, 100)

        font = py.font.SysFont(None, 20)

        running = True
        while running:
            screen.fill((0, 0, 0))
            py.draw.rect(screen, (255, 0, 0), self.button1)
            py.draw.rect(screen, (0, 255, 0), self.button2)

            # レベル表示
            control = puyo_Control()
            level = self.selected_level

            level_text = font.render(f"LEVEL: {control.confirm_level(level)}", True, (255, 255, 255))
            level_text_rect = level_text.get_rect(topright=(450, 10))
            screen.blit(level_text, level_text_rect)

            # メソッドを使用してボタンの指示を表示
            self.instruction_levelSelect(font, screen)
            self.instoruction_GameStart(font, screen)

            py.display.update()

            for event in py.event.get():
                if event.type == py.QUIT:
                    running = False
                    py.quit()
                    sys.exit()
                elif event.type == py.MOUSEBUTTONDOWN:
                    if self.button1.collidepoint(event.pos):
                        self.current_screen = 'level_select'
                      
                        return 'level_select'
                    elif self.button2.collidepoint(event.pos):
                        self.current_screen = 'game'
                     
                        return 'game'


# ゲームスクリーンクラスの定義
class GameScreen:
    def __init__(self, cell_size, grid_width, grid_height, drop_speed):
        
        self.cell_size = cell_size
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.screen_width = cell_size * grid_width + 200  # スコア表示のために横幅を追加
        self.screen_height = cell_size * grid_height
        self.drop_speed = drop_speed

        py.init()
        self.screen = py.display.set_mode((self.screen_width, self.screen_height))
        self.clock = py.time.Clock()

        # 初期の盤面（grid）の定義
        self.grid = [[None for _ in range(grid_width)] for _ in range(grid_height)]
        
        # 画像の事前ロード
        self.images = {
            'あまおう': py.image.load('あまおう.png').convert_alpha(),
            'とちおとめ': py.image.load('とちおとめ.png').convert_alpha(),
            '紅ほっぺ': py.image.load('紅ほっぺ.png').convert_alpha(),
            'ミルキーベリー': py.image.load('ミルキーベリー.png').convert_alpha(),
            'green': py.image.load('green.png').convert_alpha()
        }
        for key in self.images:
            self.images[key] = py.transform.scale(self.images[key], (self.cell_size, self.cell_size))
        
        # フォントの設定
        self.font = py.font.SysFont(None, 36)
        self.score = 0
        self.fall_count = 0
    
    def get_screen(self):
        return self.screen

    def get_clock(self):
        return self.clock

    def get_grid_width(self):
        return self.grid_width

    def get_grid_height(self):
        return self.grid_height

    def get_cell_size(self):
        return self.cell_size

    def get_grid(self):
        return self.grid


    def get_score(self):
        return self.score
  



    def is_game_over(self):
        for x in range(self.grid_width):
            if self.grid[0][x] is not None or self.grid[1][x] is not None:
                return True
        return False

    
    def update_score(self, increment):
        
        self.score += increment

    
    def instruction_controllingPuyo(self, name):
        return self.images.get(name)



    def dis_Gamescreen(self, game, drop_speed, cell_size, fall_time, current_puyo):
        while True:
                if game.is_game_over():
                    game_over_time = time.time()
                    game_over_screen = GameOverScreen()
                    game_over_screen.dis_GameOverScreen(game.get_score())
                    break

                Board().ControlingPuyo(current_puyo)
                fall_time += game.get_clock().get_time()
                control = puyo_Control()
                if fall_time > drop_speed:
                    fall_time = 0
                    if not current_puyo.move_down():
                        current_puyo = PuyoPair(game)
                        control.increment_fall_count(0)
                        current_puyo.decrement_turns_until_green()
                        if control.get_fall_count() % 10 == 0:
                            board = Board()
                            board.FreezePuyo(5,self.grid_width,self.grid,self.grid_height)


                game.get_screen().fill((255, 255, 255))
                for y in range(game.get_grid_height()):
                    for x in range(game.get_grid_width()):
                        shape = game.get_grid()[y][x]
                        if shape:
                            game.get_screen().blit(game.instruction_controllingPuyo(shape), (x * cell_size, y * cell_size))
                current_puyo.draw()
                board = Board()
                board.dis_score(self.font,self.score,self.screen,self.screen_width)
                py.display.flip()
                game.get_clock().tick(60)
    
    def set_level(self, level):
        self.selected_level = level









class LevelSelectScreen:
    def __init__(self):
        self.current_screen = 'level_select' 

    def dis_LevelSelectScreen(self):
        py.init()
        screen = py.display.set_mode((500, 400))
        py.display.set_caption("itiPUYO_LevelSelectScreen")

        self.button1 = py.Rect(50, 150, 100, 100)
        self.button2 = py.Rect(200, 150, 100, 100)
        self.button3 = py.Rect(350, 150, 100, 100)
        self.return_button = py.Rect(150, 300, 200, 50)

        font = py.font.SysFont(None, 20)
        
        text1 = font.render("EASY", True, (0, 0, 0))
        text2 = font.render("NORMAL", True, (0, 0, 0))
        text3 = font.render("HARD", True, (0, 0, 0))
        return_text = font.render("SELECT", True, (0, 0, 0))

        selected_level = "NORMAL"  # 最初の表示はNORMALに設定

        running = True
        selected_button = None
        last_blink_time = time.time()
        blink_interval = 0.5
        blink_on = False

        while running:
            screen.fill((0, 0, 0))
            py.draw.rect(screen, (255, 0, 0), self.button1)
            py.draw.rect(screen, (0, 255, 0), self.button2)
            py.draw.rect(screen, (255, 215, 0), self.button3)

            if selected_button:
                current_time = time.time()
                if current_time - last_blink_time > blink_interval:
                    blink_on = not blink_on
                    last_blink_time = current_time
                if blink_on:
                    py.draw.rect(screen, (255, 255, 255), selected_button, 5)

                py.draw.rect(screen, (255, 255, 255), self.return_button)
                return_text_rect = return_text.get_rect(center=self.return_button.center)
                screen.blit(return_text, return_text_rect)

            text1_rect = text1.get_rect(center=self.button1.center)
            text2_rect = text2.get_rect(center=self.button2.center)
            text3_rect = text3.get_rect(center=self.button3.center)

            screen.blit(text1, text1_rect)
            screen.blit(text2, text2_rect)
            screen.blit(text3, text3_rect)

            # 選択されたレベルを表示する
            level_text = font.render(f"LEVEL: {selected_level}", True, (255, 255, 255))
            level_text_rect = level_text.get_rect(topright=(450, 10))
            screen.blit(level_text, level_text_rect)

            py.display.update()

            for event in py.event.get():
                if event.type == py.QUIT:
                    running = False
                    py.quit()
                    sys.exit()
                elif event.type == py.MOUSEBUTTONDOWN:
                    if self.button1.collidepoint(event.pos):
                        selected_button = self.button1
                        selected_level = "EASY"
                       
                    elif self.button2.collidepoint(event.pos):
                        selected_button = self.button2
                        selected_level = "NORMAL"
                        
                    elif self.button3.collidepoint(event.pos):
                        selected_button = self.button3
                        selected_level = "HARD"
                        
                    elif self.return_button.collidepoint(event.pos):
                        
                        game = GameScreen(cell_size = 30, grid_width = 6, grid_height = 12, drop_speed = 1)
                        game.set_level(selected_level)
                        main = MainScreen(selected_level)               
                        main.dis_MainScreen()
                        

                        return selected_level

        return None

    def select_level(self,selected_level):
        if selected_level == 'EASY':
            return 700
        elif selected_level == 'NORMAL':
            return 500
        elif selected_level == 'HARD':
            return 300

class GameOverScreen:
    def __init__(self):
        py.init()
        self.screen = py.display.set_mode((500, 400))
        self.font = py.font.SysFont(None, 55)

    def dis_GameOverScreen(self, score):
        clock = py.time.Clock()
        start_time = py.time.get_ticks()

        while True:
            for event in py.event.get():
                if event.type == py.QUIT:
                    py.quit()
                    sys.exit()

            self.screen.fill((0, 0, 0))

            # ゲームオーバーとスコアのテキストを描画
            game_over_text = self.font.render("Game Over", True, (255, 0, 0))
            score_text = self.font.render(f"Score: {score}", True, (255, 255, 255))

            self.screen.blit(game_over_text, (self.screen.get_width() / 2 - game_over_text.get_width() / 2, self.screen.get_height() / 2 - game_over_text.get_height() / 2 - 30))
            self.screen.blit(score_text, (self.screen.get_width() / 2 - score_text.get_width() / 2, self.screen.get_height() / 2 - score_text.get_height() / 2 + 30))

            py.display.flip()

            if py.time.get_ticks() - start_time > 1000:
                return

            clock.tick(60)



def main():
    cell_size = 30
    grid_width, grid_height = 6, 12

    py.init()
    py.display.set_caption('Puyo Puyo')
    font = py.font.SysFont(None, 48)
    clock = py.time.Clock()

    current_screen = 'main'
    selected_level = None  # 初期状態ではレベルは未選択

    while True:
        if current_screen == 'main':
            main_screen = MainScreen(selected_level)  # 選択されたレベルを渡す
            result = main_screen.dis_MainScreen()
            if result == 'level_select':
                selected_level = None  # レベル選択画面に移行する際にリセット
                current_screen = 'level_select'
            elif result == 'game':
                if selected_level is None:
                    selected_level = 'NORMAL'
                current_screen = 'game'

        elif current_screen == 'level_select':
            level_select_screen = LevelSelectScreen()
            selected_level = level_select_screen.dis_LevelSelectScreen()
            
            if selected_level:
                current_screen = 'game'
            else:
                # レベルが選択されなかった場合はメイン画面に戻る
                current_screen = 'main'

        elif current_screen == 'game':
            drop_speed = LevelSelectScreen().select_level(selected_level)
            game = GameScreen(cell_size, grid_width, grid_height, drop_speed)
            fall_time = 0
            current_puyo = PuyoPair(game)
            control = puyo_Control()

            
            # ゲームのメインループ
            while True:
                if game.is_game_over():
                    final_score = game.get_score()
                    game_over_screen = GameOverScreen()
                    game_over_screen.dis_GameOverScreen(final_score)
                    current_screen = 'main'
                    break

                Board().ControlingPuyo(current_puyo)
                fall_time += game.get_clock().get_time()
                
                if fall_time > drop_speed:
                    fall_time = 0
                    if not current_puyo.move_down():
                        current_puyo = PuyoPair(game)
                        control.increment_fall_count()
                        current_puyo.decrement_turns_until_green()
                        if control.get_fall_count() % 10 == 0:
                            Board().FreezePuyo(5, game.get_grid_width(), game.get_grid(), game.get_grid_height())

                game.get_screen().fill((255, 255, 255))
                for y in range(game.get_grid_height()):
                    for x in range(game.get_grid_width()):
                        shape = game.get_grid()[y][x]
                        if shape:
                            game.get_screen().blit(game.instruction_controllingPuyo(shape), (x * cell_size, y * cell_size))
                current_puyo.draw()
                Board().dis_score(game.font, game.get_score(), game.get_screen(), game.screen_width)

                py.display.flip()
                game.get_clock().tick(60)
if __name__ == '__main__':
    main()
