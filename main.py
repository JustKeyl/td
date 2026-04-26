from pygame import *

window = display.set_mode((700, 500))
window.fill((240, 200, 130))

display.set_caption("Тд'шчка")

money = 100

player_health = 200
max_player_health = 200

font.init()
font1 = font.SysFont('Lucida Console', 25)
font2 = font.SysFont('Lucida Console', 15)
font3 = font.SysFont('Comic Sans MS', 50)

money_text = font1.render(f'{money} денег', True, (50, 50, 50))
player_health_text = font1.render(f'{player_health}/{max_player_health}', True, (250, 50, 50))
lose_text = font3.render(f'*womp womp womp*', True, (255, 50, 50))

roads = [
    Rect(0, 20, 180, 60),
    Rect(120, 80, 60, 150),
    Rect(180, 170, 200, 60),
    Rect(320, 230, 60, 100),
    Rect(350, 270, 400, 60),
]

path_points = [
    (-25, 50),
    (150, 50),
    (150, 200),
    (350, 200),
    (350, 300),
    (700, 300) 
]

class Tower(sprite.Sprite):
    def __init__(self, pos, cost, particle_type=None):
        super().__init__()
        self.image = Surface((30, 30))
        self.image.fill((255, 150, 100))
        self.rect = self.image.get_rect()
        self.pos = pos
        self.rect.center = self.pos
        self.cost = cost
        self.particles = sprite.Group()
        self.max_cd = 15
        self.cooldown = 0
        self.cd_text =  font2.render(f'{self.cooldown}', True, (50, 50, 50))
        self.range = 150
        self.range_hover_time = 50

        self.particle_type = particle_type if particle_type else Particle
    
    def place(self):
        global towers
        self.pos = mouse.get_pos()
        self.rect.center = self.pos
        if self.rect.collidelist(roads) != -1 or sprite.spritecollide(self, towers, False):
            self.kill()
            return
        
    def draw_range(self):
        if(self.rect.collidepoint(mouse.get_pos())):
            self.range_hover_time = 50
        
        if(self.rect.collidepoint(mouse.get_pos()) or self.range_hover_time > 0):
            draw.circle(window, (120, 120, 120), self.rect.center, self.range, 1)
            self.range_hover_time -= 1

    def find_target(self, enemies):
        for i in enemies:
            dist = Vector2(i.rect.center).distance_to(self.pos)
            if dist <= self.range:
                return i
        return None

    def update(self):
        global enemies, font2
        target = self.find_target(enemies)
        if target != None and self.cooldown <= 0:
                particle = self.particle_type(self.pos, target)
                self.particles.add(particle)
                self.cooldown = self.max_cd

        self.cd_text = font2.render(f'{round(self.cooldown)}', True, (50, 50, 50))
        if self.cooldown > 0:
            self.cooldown -= 0.1
        
        self.draw_range()
        self.particles.update()
        self.particles.draw(window)

class Flame_tower(Tower):
    def __init__(self, pos, cost, particle_type):
        super().__init__(pos, cost,)
        
        self.image = Surface((35, 35))
        self.image.fill((150, 125, 100))
        self.rect = self.image.get_rect()
        self.pos = pos
        self.rect.center = self.pos
        self.cost = cost
        self.particles = sprite.Group()
        self.max_cd = 0
        self.cooldown = 0
        self.cd_text =  font2.render(f'{self.cooldown}', True, (50, 50, 50))
        self.range = 80
        self.range_hover_time = 50

        self.particle_type = particle_type if particle_type else Particle
        

class Particle(sprite.Sprite):
    def __init__(self, pos, target):
        super().__init__()
        self.image = Surface((10, 10))
        self.image.fill((255, 50, 0))
        self.rect = self.image.get_rect()
        self.pos = pos
        self.rect.center = self.pos
        self.target = target
        self.speed = 15
        self.damage = 20

    def update(self):
        if sprite.collide_rect(self.target, self):
            self.kill()
            self.target.take_damage(self.damage)
            return
            
        direction = self.target.pos - self.pos
        
        direction = direction.normalize()
        self.pos += direction * self.speed
        self.rect.center = self.pos

class FireParticle(Particle):
    
    def __init__(self, pos, target):
        super().__init__(pos, target)
        self.image = Surface((14, 14), SRCALPHA) 
        
        draw.circle(self.image, (255, 80, 0), (7, 7), 7)
        self.damage = 0.25
        self.rect = self.image.get_rect()
        self.rect.center = pos
        self.speed = 15


class Enemy(sprite.Sprite):
    def __init__(self, damage, speed, health):
        super().__init__()
        self.image = Surface((30, 30))
        self.image.fill((255, 100, 100))
        self.rect = self.image.get_rect()
        self.path = path_points
        self.pos = Vector2(self.path[0])
        self.rect.center = self.pos
        self.target = 1
        self.speed = speed
        self.health = health
        self.damage = damage
        self.health_txt = font2.render(f'{self.health}', True, (50, 50, 50))

    def take_damage(self, damage):
        self.health -= damage
        self.health_txt = font2.render(f'{round(self.health)}', True, (50, 50, 50))
    
    def update(self):
        global money, money_text, player_health, player_health_text
        if self.target >= len(self.path):
            player_health -= self.damage
            player_health_text = font1.render(f'{player_health}/{max_player_health}', True, (250, 50, 50))
            self.kill()
            return
        
        if self.health <= 0:
            self.kill()
            money += 5
            money_text = font1.render(f'{money} денег', True, (50, 50, 50))
        
        target = Vector2(self.path[self.target])
        direction = target - self.pos
        
        if direction.length() < self.speed:
            self.pos = target
            self.target += 1
        else:
            direction = direction.normalize()
            self.pos += direction * self.speed
        self.rect.center = self.pos


"""
class Card(sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = Surface((120, 140))
        self.image.fill((180, 125, 80))
        self.rect = self.image.get_rect()
        self.pos = (200, 410)
        self.rect.center = self.pos
        self.title = font2.render(f'Flametower', True, (75, 50, 50))
        self.text = font2.render(f'damage: {FireParticle.damage}', True, (75, 50, 50))

    def update(self):
        window.blit(self.title, (self.rect.x + 5, self.rect.y + 15))
        window.blit(self.text, (self.rect.x + 5, self.rect.y + 35))

card = Card()
cards = sprite.Group()
cards.add(card)
"""

towers = sprite.Group()

enemies = sprite.Group()

spawn_timer = 0
finish = 0
enemy_counter = 0
wave = 0
wave_text = font1.render(f'Волна {wave}', True, (75, 50, 50))
UI = []
UI.append(wave_text.get_rect(topleft=(275, 15)))
UI.append(player_health_text.get_rect(topleft=(575, 240)))
UI.append(money_text.get_rect(topleft=(500, 15)))

FPS = 60
clock = time.Clock()
game = 1
while game:
    for e in event.get():
        if e.type == QUIT:
            game = 0

        if e.type == MOUSEBUTTONUP: 
            if e.button == 1:
                tower = Flame_tower(mouse.get_pos(), 10, FireParticle)
            else:
                tower = Tower(mouse.get_pos(), 10)
            tower.place()
            if(tower.rect.collidelist(roads) == -1 and not (sprite.spritecollide(tower, towers, False)) and tower.cost <= money) and tower.rect.collidelist(UI) == -1:
                towers.add(tower)
                money -= tower.cost
                money_text = font1.render(f'{money} денег', True, (50, 50, 50))
            else:
                print("Нет")

    if not finish:
        window.fill((240, 200, 130))
        for i in roads:
            draw.rect(window, (210, 170, 110), i)

        spawn_timer += 1
        if spawn_timer > 120 and enemy_counter < 5 + wave:
            enemy_counter += 1
            enemy = Enemy(10+wave, 3+wave/2.0, 60+wave*3)
            enemies.add(enemy)
            spawn_ticks = time.get_ticks()
            spawn_timer = 0

        if enemy_counter >= 5 + wave and len(enemies) == 0 and time.get_ticks() - spawn_ticks > 5000:
            max_player_health += 5 * wave
            player_health += 5 * wave
            player_health_text = font1.render(f'{player_health}/{max_player_health}', True, (250, 50, 50))
            wave += 1
            enemy_counter = 0
            wave_text = font1.render(f'Волна {wave}', True, (75, 50, 50))

        enemies.update()
        enemies.draw(window)

        #cards.draw(window)
        #cards.update()

        towers.update()
        towers.draw(window)
        for i in towers:
            window.blit(i.cd_text, i.rect.center)

        for i in enemies:
            window.blit(i.health_txt, (i.pos.x - 10, i.pos.y - 10))

        if player_health <= 0:
            finish = 1
            window.blit(lose_text, (125, 200))

        window.blit(money_text, (500, 15))
        window.blit(player_health_text, (575, 240))
        window.blit(wave_text, (275, 15))

    else:
        keys = key.get_pressed()
        if keys[K_r]:
            finish = 0
            player_health = 200
            max_player_health = 200
            wave = 0
            money = 100
            player_health_text = font1.render(f'{player_health}/{max_player_health}', True, (250, 50, 50))
            wave_text = font1.render(f'Волна {wave}', True, (75, 50, 50))
            money_text = font1.render(f'{money} денег', True, (50, 50, 50))
            towers.empty()
            enemies.empty()

    display.update()
    clock.tick(FPS)