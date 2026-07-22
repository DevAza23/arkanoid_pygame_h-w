"""The playable Arkanoid screen, including falling power-ups."""

import pygame

import settings as cfg
from game.entities import Ball, Bonus, Brick, Paddle
from game.level import load_level


def _new_ball(paddle: Paddle) -> Ball:
    return Ball(paddle.rect.centerx, paddle.rect.top - cfg.BALL_RADIUS)


def _bounce_off_rect(ball: Ball, rect: pygame.Rect) -> None:
    """Bounce a ball away from the closest side of a rectangle."""
    overlaps = (
        ball.rect.right - rect.left,
        rect.right - ball.rect.left,
        ball.rect.bottom - rect.top,
        rect.bottom - ball.rect.top,
    )
    smallest = min(overlaps)
    if smallest == overlaps[0] and ball.vx > 0:
        ball.rect.right = rect.left
        ball.vx *= -1
    elif smallest == overlaps[1] and ball.vx < 0:
        ball.rect.left = rect.right
        ball.vx *= -1
    elif smallest == overlaps[2] and ball.vy > 0:
        ball.rect.bottom = rect.top
        ball.vy *= -1
    elif smallest == overlaps[3] and ball.vy < 0:
        ball.rect.top = rect.bottom
        ball.vy *= -1


def ApplyBonus(bonus_type: str, paddle: Paddle, balls: list[Ball], lives: int) -> int:
    """Apply the effect for a collected power-up and return the lives count."""
    if bonus_type == "extend":
        paddle.extend()
    elif bonus_type == "shrink":
        paddle.shrink()
    elif bonus_type == "multiball":
        balls.append(_new_ball(paddle))
    elif bonus_type == "laser":
        paddle.laser = True
    elif bonus_type == "extra_life":
        lives += 1
    elif bonus_type == "speed_up":
        for ball in balls:
            ball.change_speed(cfg.BALL_SPEED_UP_FACTOR)
    elif bonus_type == "speed_down":
        for ball in balls:
            ball.change_speed(cfg.BALL_SPEED_DOWN_FACTOR)
    return lives


def _update_bonuses(
    bonuses: list[Bonus], paddle: Paddle, balls: list[Ball], lives: int
) -> int:
    for bonus in bonuses[:]:
        bonus.update()
        if bonus.rect.colliderect(paddle.rect):
            bonuses.remove(bonus)
            lives = ApplyBonus(bonus.type, paddle, balls, lives)
        elif bonus.rect.top > cfg.HEIGHT:
            bonuses.remove(bonus)
    return lives


def run(screen: pygame.Surface, clock: pygame.time.Clock, level: int) -> None:
    """Run one playable level."""
    paddle = Paddle()
    balls = [_new_ball(paddle)]
    bricks, _rows, _cols = load_level(level)
    bonuses: list[Bonus] = []
    lives = 3
    font = pygame.font.Font(None, 28)
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return

        paddle.move(pygame.key.get_pressed())
        for ball in balls[:]:
            ball.update()
            if ball.rect.colliderect(paddle.rect) and ball.vy > 0:
                _bounce_off_rect(ball, paddle.rect)
            for brick in bricks[:]:
                if not ball.rect.colliderect(brick.rect):
                    continue
                _bounce_off_rect(ball, brick.rect)
                if brick.hp <= 0:
                    break
                bonus_type = brick.hit()
                if brick.hp == 0:
                    bricks.remove(brick)
                    if bonus_type:
                        bonuses.append(Bonus(brick.rect.center, bonus_type))
                break
            if ball.rect.top > cfg.HEIGHT:
                balls.remove(ball)

        if not balls:
            lives -= 1
            if lives <= 0:
                running = False
            else:
                balls.append(_new_ball(paddle))
        lives = _update_bonuses(bonuses, paddle, balls, lives)

        screen.fill(cfg.BLACK)
        for brick in bricks:
            brick.draw(screen)
        for bonus in bonuses:
            bonus.draw(screen)
        paddle.draw(screen)
        for ball in balls:
            ball.draw(screen)
        hud = font.render(f"Lives: {lives}", True, cfg.WHITE)
        screen.blit(hud, (10, 12))
        pygame.display.flip()
        clock.tick(cfg.FPS)
