import arcade
import random
import math

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Shooter 2D - Arcade"

PLAYER_SPEED = 5
BULLET_SPEED = 12
ENEMY_SPEED = 2

PLAYER_SCALE = 0.15
ENEMY_SCALE = 0.15
BULLET_SCALE = 0.03

PLAYER_LIVES = 3
WIN_SCORE = 100


class Bullet(arcade.Sprite):
    def __init__(self, image, scale):
        super().__init__(image, scale)
        self.change_x = 0
        self.change_y = 0

    def update(self, delta_time=0):
        self.center_x += self.change_x
        self.center_y += self.change_y
        if (
            self.right < 0
            or self.left > SCREEN_WIDTH
            or self.top < 0
            or self.bottom > SCREEN_HEIGHT
        ):
            self.remove_from_sprite_lists()


class ShooterGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.BLACK)
        self.game_started = False

    def setup(self):
        self.score = 0
        self.lives = PLAYER_LIVES
        self.player = arcade.Sprite("player.png", scale=PLAYER_SCALE)
        self.player.center_x = SCREEN_WIDTH // 2
        self.player.center_y = SCREEN_HEIGHT // 2
        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)
        self.bullet_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        for _ in range(6):
            self.spawn_enemy()
        self.move_keys = {"up": False, "down": False, "left": False, "right": False}
        self.shoot_keys = {"I": False, "J": False, "K": False, "L": False}
        self.mouse_x = SCREEN_WIDTH // 2
        self.mouse_y = SCREEN_HEIGHT // 2

    def spawn_enemy(self):
        enemy = arcade.Sprite("enemy.png", scale=ENEMY_SCALE)
        enemy.center_x = random.randint(50, SCREEN_WIDTH - 50)
        enemy.center_y = random.randint(50, SCREEN_HEIGHT - 50)
        enemy.change_x = random.choice([-ENEMY_SPEED, ENEMY_SPEED])
        enemy.change_y = random.choice([-ENEMY_SPEED, ENEMY_SPEED])
        self.enemy_list.append(enemy)

    def on_draw(self):
        self.clear()
        if not self.game_started:
            arcade.draw_text(
                "Premi SPAZIO per iniziare",
                SCREEN_WIDTH // 2 - 170,
                SCREEN_HEIGHT // 2,
                arcade.color.WHITE,
                24,
            )
            return
        self.player_list.draw()
        self.bullet_list.draw()
        self.enemy_list.draw()
        arcade.draw_text(f"Vite: {self.lives}", 10, SCREEN_HEIGHT - 30, arcade.color.WHITE, 20)
        arcade.draw_text(f"Punti: {self.score}", SCREEN_WIDTH - 140, SCREEN_HEIGHT - 30, arcade.color.WHITE, 20)
        if self.lives <= 0:
            arcade.draw_text("GAME OVER", SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2, arcade.color.RED, 40)
        if self.score >= WIN_SCORE:
            arcade.draw_text("HAI VINTO!", SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2, arcade.color.GREEN, 40)

    def on_update(self, delta_time):
        if not self.game_started:
            return
        if self.lives <= 0 or self.score >= WIN_SCORE:
            return
        self.player.change_x = 0
        self.player.change_y = 0
        if self.move_keys["left"]:
            self.player.change_x = -PLAYER_SPEED
        if self.move_keys["right"]:
            self.player.change_x = PLAYER_SPEED
        if self.move_keys["up"]:
            self.player.change_y = PLAYER_SPEED
        if self.move_keys["down"]:
            self.player.change_y = -PLAYER_SPEED
        self.player.update()
        self.player.center_x = max(0, min(self.player.center_x, SCREEN_WIDTH))
        self.player.center_y = max(0, min(self.player.center_y, SCREEN_HEIGHT))
        self.bullet_list.update()
        for enemy in self.enemy_list:
            enemy.center_x += enemy.change_x
            enemy.center_y += enemy.change_y
            if enemy.left < 0 or enemy.right > SCREEN_WIDTH:
                enemy.change_x *= -1
            if enemy.bottom < 0 or enemy.top > SCREEN_HEIGHT:
                enemy.change_y *= -1
        for bullet in self.bullet_list:
            hit_list = arcade.check_for_collision_with_list(bullet, self.enemy_list)
            if hit_list:
                bullet.remove_from_sprite_lists()
                for enemy in hit_list:
                    enemy.remove_from_sprite_lists()
                    self.spawn_enemy()
                    self.score += 1
        hit_player = arcade.check_for_collision_with_list(self.player, self.enemy_list)
        for enemy in hit_player:
            enemy.remove_from_sprite_lists()
            self.spawn_enemy()
            self.lives -= 1

    def on_key_press(self, key, modifiers):
        if not self.game_started and key == arcade.key.SPACE:
            self.game_started = True
        if key == arcade.key.W:
            self.move_keys["up"] = True
        if key == arcade.key.S:
            self.move_keys["down"] = True
        if key == arcade.key.A:
            self.move_keys["left"] = True
        if key == arcade.key.D:
            self.move_keys["right"] = True
        if key == arcade.key.I:
            self.shoot_keys["I"] = True
            self.shoot_from_keys()
        if key == arcade.key.J:
            self.shoot_keys["J"] = True
            self.shoot_from_keys()
        if key == arcade.key.K:
            self.shoot_keys["K"] = True
            self.shoot_from_keys()
        if key == arcade.key.L:
            self.shoot_keys["L"] = True
            self.shoot_from_keys()
        if key == arcade.key.SPACE:
            self.shoot_towards_mouse()

    def on_key_release(self, key, modifiers):
        if key == arcade.key.W:
            self.move_keys["up"] = False
        if key == arcade.key.S:
            self.move_keys["down"] = False
        if key == arcade.key.A:
            self.move_keys["left"] = False
        if key == arcade.key.D:
            self.move_keys["right"] = False
        if key == arcade.key.I:
            self.shoot_keys["I"] = False
        if key == arcade.key.J:
            self.shoot_keys["J"] = False
        if key == arcade.key.K:
            self.shoot_keys["K"] = False
        if key == arcade.key.L:
            self.shoot_keys["L"] = False

    def on_mouse_motion(self, x, y, dx, dy):
        self.mouse_x = x
        self.mouse_y = y

    def shoot_from_keys(self):
        dx = 0
        dy = 0
        if self.shoot_keys["I"]:
            dy += BULLET_SPEED
        if self.shoot_keys["K"]:
            dy -= BULLET_SPEED
        if self.shoot_keys["J"]:
            dx -= BULLET_SPEED
        if self.shoot_keys["L"]:
            dx += BULLET_SPEED
        if dx != 0 or dy != 0:
            bullet = Bullet("bullet.png", BULLET_SCALE)
            bullet.center_x = self.player.center_x
            bullet.center_y = self.player.center_y
            bullet.change_x = dx
            bullet.change_y = dy
            self.bullet_list.append(bullet)

    def shoot_towards_mouse(self):
        dx = self.mouse_x - self.player.center_x
        dy = self.mouse_y - self.player.center_y
        angle = math.atan2(dy, dx)
        bullet = Bullet("bullet.png", BULLET_SCALE)
        bullet.center_x = self.player.center_x
        bullet.center_y = self.player.center_y
        bullet.change_x = math.cos(angle) * BULLET_SPEED
        bullet.change_y = math.sin(angle) * BULLET_SPEED
        self.bullet_list.append(bullet)


def main():
    game = ShooterGame()
    game.setup()
    arcade.run()


main()
