import os
import sys
import random
import time
import json
import math

try:
    from colorama import init, Fore, Style

    init(autoreset=True)
except ImportError:
    print("Установите colorama: pip install colorama")
    sys.exit()

if os.name == 'nt':
    import msvcrt
    import ctypes
else:
    import tty
    import termios

WALL = 1
EMPTY = 0
ITEM_POTION = 2
ITEM_KEY = 3
EXIT = 4
ITEM_AMMO = 5
DOOR = 6
ENEMY = 7
ITEM_COIN = 8
BOSS = 9
CHEST = 10
TRADER = 11
VENDING = 12
NOTE = 13
TRAP = 14
ITEM_TORCH = 15
HINT = 16
VENDING_ENEMY = 17
MUTANT = 18
CASINO_ENTRY = 19
CASINO_MACHINE = 20
LIGHT_SWITCH = 21

MAX_LEVELS = 7
MESSAGE_DELAY = 3.5
RECORDS_FILE = "records.json"
VISION_RADIUS = 8.0

ACHIEVEMENTS_INFO = {
    "Друг не враг": "Разбудить торговый автомат.",
    "А все таки он говорит": "Уговорить бомжа отдать снайперскую винтовку.",
    "Первый ключ": "Подобрать первый ключ в забеге.",
    "Богатей": "Накопить 50 рублей.",
    "В яблочко": "Убить Королеву Телифонов.",
    "Дедушка-Рэмбо": "Убить 10 телифонов за забег.",
    "Свет в конце тоннеля": "Выключить свет в казино.",
    "Электрик-самоучка": "Включить свет обратно после отключения.",
    "Джекпот": "Сорвать джекпот в казино.",
    "Крупье-неудачник": "Проиграть 5 раз в казино подряд.",
    "Казино всегда в плюсе": "Убить Автомат Казино.",
    "Читер проклятый": "Убить Автомат Казино, используя читы.",
    "Алкоголик со стажем": "Выпить самогон.",
}

KILL_PHRASES = ["Сосать Америка!", "Я сын Симпла!", "Блять, у нас тут голод, жрать нечего, а телифоны есть!",
                "Вот тебе, тварь хвостатая!", "Иди с миром, нечисть ебаная.", "Хуяк! И нету телифона.",
                "Ебать, я как Рэмбо!", "В 1943 такого пиздеца не было..."]
MISS_PHRASES = ["Блять, бабка привиделась.", "Бля, да я как Джиган, ток не попадаю.", "Ебучий сквозняк, пулю сдуло!",
                "Твою мать, руки трясутся от похмелья.", "Хуйня какая-то, а не оружие!",
                "Блять, мышь пролетела, отвлекла.", "Да чтоб тебя черти драли, промазал!"]
NO_AMMO_PHRASES = ["Бля, пропил что ли?", "Да куда делись, ебаный в рот!", "Твою мать, патроны кончились!",
                   "Блять, опять пусто, как в кармане у бомжа.", "Да ебучий ты крот, где патроны?!"]
DAMAGE_PHRASES = ["Ах ты сука хвостатая, больно же!", "Блять, за жопу укусил, тварь!", "Да пошел ты, ебучий паук!",
                  "Ой, мама, больно-то как!", "Ссадина, хуйня, до свадьбы заживет."]
POTION_PICKUP_PHRASES = ["Наконец-то блять нашел чем похмелиться.", "Телифоны заебали, щас как нажрусь.",
                         "Оздоровительная стопочка за мое здоровье.",
                         "О, Егермейстер! Дедовский напиток, ебать его в рот.", "Щас кости разомну после рюмашки."]
POTION_USE_PHRASES = ["Ух, пошла родимая!", "За здоровье деда!", "Вот это по-нашему, по-сибирски, бля!",
                      "Крепкая зараза, аж в глазах потемнело.", "Лечит не хуже спирта в 43-м."]
SAMOGON_USE_PHRASES = ["Ух, бля, провалился!", "Вот это сивуха, аж глаза свело.", "За здоровье деда пошел!",
                       "Горит всё внутри, но легче стало."]
DRUNK_PHRASES = ["Ух, блять, пол поехал...", "А че телифоны такие размытые?",
                 "Да я ж щас всех перестреляю... наверное.", "Бля, а патронов-то скок? Одни размытые круги...",
                 "Твою мать, аж зашатало."]
SOBER_PHRASES = ["Ух, отпустило. Уголек - сила!", "Голова ясная, руки не трясутся.",
                 "Вот теперь можно и пострелять точно.", "Фух, протрезвел. Спасибо, уголь.",
                 "Ну все, телифоны, держитесь."]
COIN_PICKUP_PHRASES = ["Пенсию дали, живем!", "О, рубли! На хлебушек сойдет.",
                       "Вот бы щас в магазин за сигаретами, блять...", "Денюжка! А телифонам я не плачу.",
                       "Рубли! Наконец-то хоть что-то дельное в этом ебучем лабиринте."]
CHEST_NO_MONEY_PHRASES = ["Блять, сундук закрыт. Даже тут взятки берут!",
                          "Твою мать, три рубля за сундук? Охуели совсем!", "Да где мне взять три рубля, ебаный в рот!",
                          "Блять, пенсию ещё не дали, а уже платить надо.",
                          "Да чтоб вас черти драли, опять за рубль удавлюсь!"]
CHEST_OPEN_PHRASES = ["Бля, и за это 3 рубля, вот суки!",
                      "Сам сюда поставил, сам заплатил. Что за казино у меня в бункере?",
                      "Твою мать, лучше бы в ларьке пива купил...", "Ебать, а ассортимент-то скудный за такие деньги.",
                      "3 рубля коту под хвост, блять."]
CHEST_DECLINED_PHRASES = ["Да пошел ты, жаба душит столько платить.", "Не, брат, я лучше мимо пройду.",
                          "Сам себе цену набил, а я плати? Ага, щас.", "Обойдусь как-нибудь без этого сундука, блять."]
VENDING_PHRASES = ["Бля, автомат как в 90-х, только деньги сожрал и ничего не дал.", "Ебать, а че так мало-то выдал?",
                   "Твою мать, аппарат, ты че, на меня работаешь?", "Ахах, гляньте, он работает! Чудо техники!",
                   "Спасибо, блять, железный друг.", "Ебаный рот, сколько можно рубли в него пихать..."]
TRADER_VISIT_PHRASES = ["Здарова, бомжара! Че даешь?", "Ну че, Василий, товар у тебя конечно...",
                        "Опять ты тут, вонючий. Ну давай, показывай.", "Вот тебе рубли, давай дробовик.",
                        "А ты неплохо устроился, бомжара."]
TRAP_PHRASES = ["Блять, глаза залепило!", "Твою мать, телифоны в глаза пыль пустили?", "Ебать, ниче не вижу, как крот!",
                "Ах ты сука, ослепило!", "Да ебучий в рот, куда я иду-то?"]
TORCH_PICKUP_PHRASES = ["О, светло! Теперь не как крот в жопе.", "Факел! Щас хоть видно будет, куда эта тварь прыгает.",
                        "Света добавили. Дед вооружился как шахтер.", "Огонь! Будто снова в 43-м, в окопах.",
                        "Ну вот, другое дело. Телифоны, я вас вижу!"]
VENDING_SHOOT_PHRASES = ["Получай, железная тварь!", "Бах! Щас ты у меня заговоришь!",
                         "А че ты мне дашь за простреленную башку?", "Ебучий ящик, отдавай товар!",
                         "Стреляю в аппарат, может, выпадет больше."]
VENDING_REBOUND_PHRASES = ["Ах ты бля! Рикошет в харю!", "Сука, отскочила, глаза целы?", "Вот же ебаный отскок!",
                           "Твою мать, чуть глаз не выбило!"]
VENDING_ALIVE_PHRASES = ["БЛЯ! Он живой!", "Ебать, терминатор сраный!", "Ах ты ж сука, ожил!",
                         "Ну все, щас будет мясо! Навались!", "Твою мать, это че за Скайнет ебаный?!"]
TRADER_SNIPER_PHRASES = ["Ах ты ж бля, да он говорящий! Обманул деда!", "Бомж, сука, а снайперку дал! Уважаю!",
                         "Надо же, а не брехло оказался. Снайперка у меня!",
                         "Бля, ну ты и жук! Ладно, прощаю за винтовку.",
                         "Дед был прав, есть в тебе что-то человеческое."]
NOTE_READ_PHRASES = ["Так-так, че тут написано?", "Читаем, дед еще не совсем ослеп.",
                     "Записка! Может, клад или еще че.", "О, бумажка. Щас разберем."]

TUTORIAL_PHRASES = {
    "start": "Дед: \"Бля-я-я-я! Что за шум на улице? Апокалипсис, ебать его в рот!\"",
    "chest_hint": "Дед: \"Так, надо срочно похватать вещи из сундуков и валить в укрытие!\" (Подойди и нажми E)",
    "chest_looted": "Дед: \"О, старый добрый ТТ! И патроны. И фляжка.\" (Нажми I, чтобы открыть инвентарь)",
    "door_hint": "Дед: \"Дверь заперта, сука! Придется выбить.\" (Нажми ПРОБЕЛ, чтобы выстрелить)",
    "door_broken": "Дед: \"БАХ! Получай, фанера! Пошли в огород.\"",
    "enemies_hint": "Дед: \"Ах ты ж, ироды хвостатые! В огороде уже! Надо пристрелить гадов!\" (Нажми ПРОБЕЛ)",
    "enemies_alive": "Дед: \"Куда собрался?! Сначала пристрели этих тварей в огороде!\"",
    "enemies_killed": "Дед: \"Ну вот, зачистил. Пора в сарай, там у меня схрон.\"",
    "shed_hint": "Дед: \"Вот и сарай. Лестница вниз, в мой бункер.\""
}


def clear_input_buffer():
    if os.name == 'nt':
        while msvcrt.kbhit():
            msvcrt.getch()


def is_interactable_nearby(maze, player):
    for r in range(len(maze)):
        for c in range(len(maze[r])):
            if maze[r][c] in (TRADER, VENDING, CASINO_MACHINE, CASINO_ENTRY):
                dist = abs(r - player.x) + abs(c - player.y)
                if dist <= 2:
                    return maze[r][c], (r, c)
    return None, None


class Player:
    def __init__(self, start_x, start_y):
        self.x = start_x
        self.y = start_y
        self.level = 1
        self.hp = 100
        self.max_hp = 100
        self.ammo = 0
        self.keys = 0
        self.potions = 0
        self.samogon = 0
        self.coins = 0
        self.hints = 0
        self.has_pistol = False
        self.pistol_upgraded = False
        self.pistol_range_upgraded = False
        self.has_shotgun = False
        self.has_sniper = False
        self.has_dev_weapon = False
        self.has_note = False
        self.has_torch = False
        self.left_hand = "empty"
        self.god_mode = False
        self.current_weapon = "none"
        self.used_cheats = False
        self.blind_timer = 0
        self.hint_timer = 0
        self.hint_target = None
        self.is_sneaking = False  # СТЕЛС
        self.berserk_timer = 0  # БЕРСЕРК
        self.achievements = []
        self.trader_talk_count = 0
        self.drunk_stacks = 0
        self.stats_kills = 0
        self.stats_damage_taken = 0
        self.stats_shots_fired = 0
        self.stats_potions_used = 0
        self.stats_misses = 0
        self.casino_losses = 0
        self.casino_wins = 0
        self.light_off_count = 0
        self.light_on_count = 0
        self.casino_visited = False

    def get_miss_chance(self):
        base_chance = 0.10
        drunk_penalty = self.drunk_stacks * 0.01
        final_chance = base_chance + drunk_penalty
        return max(0.10, min(0.50, final_chance))

    def get_vision_radius(self, maze=None, lights_on=True):
        if maze is not None and not lights_on:
            return 2.0
        radius = VISION_RADIUS
        if self.left_hand == "torch":
            radius += 2.0
        if self.blind_timer > 0:
            radius = 2.5
            if self.left_hand == "torch":
                radius += 1.0
        return radius

    def unlock_achievement(self, name, active_messages):
        if name not in self.achievements:
            self.achievements.append(name)
            desc = ACHIEVEMENTS_INFO.get(name, "")
            msg = f"\n{Fore.MAGENTA}========================================{Style.RESET_ALL}\n"
            msg += f"{Fore.YELLOW}🏆 ПОЛУЧЕНО ДОСТИЖЕНИЕ: {name}{Style.RESET_ALL}\n"
            msg += f"{Fore.LIGHTBLACK_EX}{desc}{Style.RESET_ALL}\n"
            msg += f"{Fore.MAGENTA}========================================{Style.RESET_ALL}\n"
            print(msg)
            active_messages.append((msg, time.time() + MESSAGE_DELAY + 2))
            time.sleep(1.5)


class Enemy:
    def __init__(self, x, y, is_mutant=False):
        self.x = x
        self.y = y
        self.is_mutant = is_mutant
        self.hp = 20 if is_mutant else 1


class VendingBoss:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.hp = 30
        self.move_cooldown = 0


class CasinoBoss:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.hp = 5000
        self.move_cooldown = 0
        self.is_angry = False


class Boss:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.hp = 150


vending_stocks = {}
level_states = {}


def clear_screen():
    sys.stdout.flush()
    if os.name == 'nt':
        os.system('cls')
    else:
        sys.stdout.write("\033[H\033[J")
        sys.stdout.flush()


def hide_cursor():
    if os.name == 'nt':
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()


def show_cursor():
    if os.name == 'nt':
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()


def generate_tutorial():
    size_h, size_w = 7, 15
    maze = [[WALL for _ in range(size_w)] for _ in range(size_h)]
    for r in range(1, 6):
        for c in range(1, 6):
            maze[r][c] = EMPTY
    for r in range(1, 6):
        for c in range(7, 14):
            maze[r][c] = EMPTY
    maze[3][6] = DOOR
    for r in range(3, 6):
        for c in range(11, 14):
            if r == 3 or r == 5 or c == 11 or c == 13:
                maze[r][c] = WALL
            else:
                maze[r][c] = EMPTY
    maze[4][11] = EMPTY
    maze[4][12] = EXIT
    maze[1][2] = CHEST
    maze[5][2] = CHEST
    maze[3][4] = CHEST
    enemies = [Enemy(2, 9), Enemy(4, 9, is_mutant=True)]
    start_pos = (3, 2)
    return maze, start_pos, enemies, None, size_w, size_h


def run_tutorial():
    clear_screen()
    print(f"{Fore.YELLOW}=== ОБУЧЕНИЕ | АПОКАЛИПСИС НАЧАЛСЯ ==={Style.RESET_ALL}")
    print(f"\n{Fore.CYAN}1. Пройти обучение{Style.RESET_ALL}")
    print(f"{Fore.CYAN}2. Пропустить обучение{Style.RESET_ALL}")
    while True:
        k = get_key()
        if k in ('1', '2'):
            choice = k
            break
        time.sleep(0.05)
    if choice == '2':
        player = Player(1, 1)
        player.has_pistol = True
        player.current_weapon = "pistol"
        player.ammo = 7
        player.potions = 3
        player.samogon = 2
        player.coins = 15
        return False, player
    player = Player(3, 2)
    player.has_pistol = False
    player.current_weapon = "none"
    player.ammo = 0
    player.coins = 0
    player.potions = 0
    player.samogon = 0
    maze, start_pos, enemies, boss, size_w, size_h = generate_tutorial()
    active_messages = []

    def add_msg(text, delay=99):
        active_messages.append((text, time.time() + delay))

    add_msg(f"{Fore.MAGENTA}{TUTORIAL_PHRASES['start']}{Style.RESET_ALL}")
    add_msg(f"{Fore.MAGENTA}{TUTORIAL_PHRASES['chest_hint']}{Style.RESET_ALL}")
    looted_chests = 0
    last_move_time = time.time()
    move_delay = 0.15
    needs_redraw = True
    tutorial_stage = 0
    while True:
        if needs_redraw:
            clear_screen()
            print(f"{Fore.YELLOW}=== ДОМ И ОГОРОД ==={Style.RESET_ALL}")
            print(
                f"HP: {Fore.GREEN}{player.hp}{Style.RESET_ALL} | Патроны: {Fore.WHITE}{player.ammo}{Style.RESET_ALL} | Рубли: {Fore.YELLOW}{player.coins}{Style.RESET_ALL} | Егер: {Fore.GREEN}{player.potions}{Style.RESET_ALL} | Самогон: {Fore.YELLOW}{player.samogon}{Style.RESET_ALL}\n")
            current_vision = player.get_vision_radius()
            for r in range(size_h):
                row_str = ""
                for c in range(size_w):
                    is_mutant = any(e.x == r and e.y == c and e.is_mutant for e in enemies)
                    is_enemy = any(e.x == r and e.y == c and not e.is_mutant for e in enemies)
                    if r == player.x and c == player.y:
                        row_str += f"{Fore.BLUE}☺ {Style.RESET_ALL}"
                    elif not (math.hypot(r - player.x, c - player.y) <= current_vision):
                        row_str += f"{Fore.BLACK}▓ {Style.RESET_ALL}"
                    elif is_mutant:
                        row_str += f"{Fore.MAGENTA}🕷️ {Style.RESET_ALL}"
                    elif is_enemy:
                        row_str += f"{Fore.RED}👾{Style.RESET_ALL}"
                    elif maze[r][c] == WALL:
                        row_str += f"{Fore.RED}▓ {Style.RESET_ALL}"
                    elif maze[r][c] == EMPTY:
                        row_str += f"{Fore.LIGHTBLACK_EX}· {Style.RESET_ALL}"
                    elif maze[r][c] == DOOR:
                        row_str += f"{Fore.YELLOW}▩ {Style.RESET_ALL}"
                    elif maze[r][c] == EXIT:
                        row_str += f"{Fore.MAGENTA}▰ {Style.RESET_ALL}"
                    elif maze[r][c] == CHEST:
                        row_str += f"{Fore.YELLOW}☒ {Style.RESET_ALL}"
                print(row_str)
            print()
            for m in active_messages: print(m[0])
            sys.stdout.flush()
            needs_redraw = False
        key = get_key()
        if key:
            if key == 'q':
                active_messages.append(
                    (f"{Fore.RED}Выход через Q отключен.{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                active_messages = active_messages[-3:]
                needs_redraw = True
                continue
            if key == 'i':
                show_cursor()
                open_inventory(player, enemies, maze)
                hide_cursor()
                if tutorial_stage == 3:
                    tutorial_stage = 4
                    active_messages.clear()
                    add_msg(f"{Fore.MAGENTA}Дед: \"Вот теперь я готов! Идем к выходу (▰).\"{Style.RESET_ALL}")
                needs_redraw = True
                continue
            if key == 'e':
                nearby_chest = None
                for r in range(len(maze)):
                    for c in range(len(maze[r])):
                        if maze[r][c] == CHEST and abs(r - player.x) + abs(c - player.y) <= 1:
                            nearby_chest = (r, c)
                            break
                if nearby_chest:
                    r, c = nearby_chest
                    maze[r][c] = EMPTY
                    looted_chests += 1
                    needs_redraw = True
                    active_messages.clear()
                    if looted_chests == 1:
                        player.has_pistol = True
                        player.current_weapon = "pistol"
                        player.ammo += 4
                        player.potions += 1
                        player.coins += 5
                        add_msg(f"{Fore.GREEN}{TUTORIAL_PHRASES['chest_looted']}{Style.RESET_ALL}")
                    elif looted_chests == 2:
                        player.coins += 5
                        player.ammo += 3
                        add_msg(f"{Fore.GREEN}Дед: \"О, рубли! И еще патроны. Мелочь, а приятно.\"{Style.RESET_ALL}")
                    elif looted_chests == 3:
                        player.coins += 3
                        player.potions += 2
                        player.samogon += 1
                        add_msg(
                            f"{Fore.GREEN}Дед: \"Спирт, самогон и трешка. Ну, на первое время хватит.\"{Style.RESET_ALL}")
                    if looted_chests == 3:
                        tutorial_stage = 1
                        add_msg(f"{Fore.MAGENTA}{TUTORIAL_PHRASES['door_hint']}{Style.RESET_ALL}")
                    continue
            if key == 'space':
                if not player.has_pistol:
                    active_messages.clear()
                    add_msg(f"{Fore.RED}Дед: \"У меня даже пушки нет, чем стрелять-то?\"{Style.RESET_ALL}")
                    needs_redraw = True
                    continue
                if player.ammo >= 1:
                    hit_something = False
                    for r in range(len(maze)):
                        for c in range(len(maze[r])):
                            if maze[r][c] == DOOR and abs(r - player.x) + abs(c - player.y) <= 2 and has_line_of_sight(
                                    maze, player.x, player.y, r, c):
                                maze[r][c] = EMPTY
                                player.ammo -= 1
                                hit_something = True
                                needs_redraw = True
                                active_messages.clear()
                                if tutorial_stage == 1: tutorial_stage = 2
                                add_msg(f"{Fore.MAGENTA}{TUTORIAL_PHRASES['door_broken']}{Style.RESET_ALL}")
                                add_msg(f"{Fore.MAGENTA}{TUTORIAL_PHRASES['enemies_hint']}{Style.RESET_ALL}")
                                break
                        if hit_something: break
                    if not hit_something:
                        for e in list(enemies):
                            if abs(e.x - player.x) + abs(e.y - player.y) <= 2 and has_line_of_sight(maze, player.x,
                                                                                                    player.y, e.x, e.y):
                                enemies.remove(e)
                                player.ammo -= 1
                                hit_something = True
                                needs_redraw = True
                                active_messages.clear()
                                if len(enemies) == 0:
                                    tutorial_stage = 3
                                    add_msg(f"{Fore.MAGENTA}{TUTORIAL_PHRASES['enemies_killed']}{Style.RESET_ALL}")
                                    add_msg(
                                        f"{Fore.CYAN}Дед: \"Фух, зачистил. Теперь иди в инвентарь (I), там есть Стелс (F) и Берсерк (R).\"{Style.RESET_ALL}")
                                else:
                                    add_msg(
                                        f"{Fore.MAGENTA}Дед: \"Получай, тварь! Осталось еще {len(enemies)}\"{Style.RESET_ALL}")
                                break
                    if not hit_something:
                        player.ammo -= 1
                        needs_redraw = True
                        active_messages.clear()
                        add_msg(f"{Fore.YELLOW}Дед: \"Блять, мимо!\"{Style.RESET_ALL}")
                else:
                    active_messages.clear()
                    add_msg(f"{Fore.RED}Дед: \"Патроны кончились!\"{Style.RESET_ALL}")
                    needs_redraw = True
                continue
            dx, dy = 0, 0
            if key in ('w', 'ц'):
                dx, dy = -1, 0
            elif key in ('s', 'ы'):
                dx, dy = 1, 0
            elif key in ('a', 'ф'):
                dx, dy = 0, -1
            elif key in ('d', 'в'):
                dx, dy = 0, 1
            if (dx != 0 or dy != 0) and (time.time() - last_move_time > move_delay):
                new_x, new_y = player.x + dx, player.y + dy
                cell = maze[new_x][new_y]
                if cell != WALL and cell != DOOR:
                    if cell == EXIT and len(enemies) > 0:
                        active_messages.clear()
                        add_msg(f"{Fore.RED}{TUTORIAL_PHRASES['enemies_alive']}{Style.RESET_ALL}")
                        needs_redraw = True
                        continue
                    player.x, player.y = new_x, new_y
                    last_move_time = time.time()
                    needs_redraw = True
                    if cell == EXIT:
                        return True, player
        time.sleep(0.01)


def show_intro():
    clear_screen()
    print(f"{Fore.YELLOW}======================================================================{Style.RESET_ALL}")
    print(f"{Fore.RED}                         ИРКУТСК • 2026{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}======================================================================{Style.RESET_ALL}\n")
    print("Старый дед из Иркутска, страдающий маразмом и деменцией, ")
    print("давно забыл, что 20 лет назад выкопал огромный 6-уровневый ")
    print("лабиринт под своим сараем...\n")
    print("В городе произошла вспышка неизвестной болезни — ")
    print("молодая студентка разбила колбу с микстурой, созданной ")
    print("советскими учеными в 1943 году.\n")
    print("Вспомнив про подвал, дед решает спрятаться там от заразы. ")
    print(f"Но он еще не знает, что его подземелье уже кишит {Fore.RED}МУТИРОВАВШИМИ ТЕЛИФОНАМИ{Style.RESET_ALL}")
    print("(жуткими паукообразными, выведенными в секретных лабораториях).\n")
    print(f"{Fore.GREEN}Твоя цель:{Style.RESET_ALL} Спуститься на 6-й уровень, убить ")
    print("Королеву Телифонов и выбраться живым. ")
    print("Найди дробовик, иначе тебе не выжить!\n")
    print(f"{Fore.YELLOW}======================================================================{Style.RESET_ALL}")
    input(f"{Fore.CYAN}Нажмите Enter, чтобы начать игру...{Style.RESET_ALL}")


def save_record(name, time_sec, is_victory, player):
    records = []
    if os.path.exists(RECORDS_FILE):
        try:
            with open(RECORDS_FILE, 'r', encoding='utf-8') as f:
                records = json.load(f)
        except:
            records = []
    records.append({
        "name": name, "time": round(time_sec, 2), "victory": True,
        "date": time.strftime("%d.%m.%Y %H:%M"), "cheated": player.used_cheats,
        "achievements": player.achievements, "kills": player.stats_kills,
        "shots": player.stats_shots_fired, "misses": player.stats_misses,
        "potions": player.stats_potions_used, "damage": player.stats_damage_taken,
        "level": player.level
    })
    records.sort(key=lambda x: x["time"])
    with open(RECORDS_FILE, 'w', encoding='utf-8') as f:
        json.dump(records[:10], f, ensure_ascii=False, indent=2)


def show_records():
    clear_screen()
    print(f"{Fore.YELLOW}========================================{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}           ТАБЛИЦА РЕКОРДОВ            {Style.RESET_ALL}")
    print(f"{Fore.YELLOW}========================================{Style.RESET_ALL}")
    records = []
    if not os.path.exists(RECORDS_FILE):
        print(f"{Fore.LIGHTBLACK_EX}Пока нет записей...{Style.RESET_ALL}")
    else:
        try:
            with open(RECORDS_FILE, 'r', encoding='utf-8') as f:
                records = json.load(f)
        except:
            print(f"{Fore.RED}Ошибка чтения таблицы рекордов.{Style.RESET_ALL}")
            records = []
    if records:
        print(f"{'#':<3} | {'Время':<8} | {'Дата':<16} | Имя")
        print("-" * 50)
        for i, rec in enumerate(records):
            t = f"{rec['time']} сек"
            name_color = Fore.MAGENTA if rec.get("cheated", False) else Fore.WHITE
            print(f"{i + 1:<3} | {t:<8} | {rec['date']:<16} | {name_color}{rec['name']}{Style.RESET_ALL}")
    else:
        print(f"{Fore.LIGHTBLACK_EX}Пока нет записей...{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}========================================{Style.RESET_ALL}")
    print(f"{Fore.WHITE}Введите номер записи (1-9) для просмотра. D - удалить, Q - выход.{Style.RESET_ALL}")
    if records:
        while True:
            key = get_key()
            if not key: time.sleep(0.05); continue
            if key in ('\r', '\n', 'enter', 'q', 'escape', 'й'):
                return
            elif key in ('d', 'в'):
                clear_screen()
                print(f"{Fore.RED}=== УДАЛЕНИЕ ЗАПИСИ ==={Style.RESET_ALL}")
                print("Введите номер записи для удаления (или 0 для отмены):")
                try:
                    num_str = input(f"{Fore.YELLOW}> {Style.RESET_ALL}").strip()
                    if not num_str: continue
                    num = int(num_str)
                    if num == 0: return show_records()
                    if 1 <= num <= len(records):
                        del records[num - 1]
                        with open(RECORDS_FILE, 'w', encoding='utf-8') as f:
                            json.dump(records, f, ensure_ascii=False, indent=2)
                        print(f"{Fore.GREEN}Запись {num} удалена.{Style.RESET_ALL}")
                        time.sleep(1)
                        return show_records()
                    else:
                        print(f"{Fore.RED}Неверный номер.{Style.RESET_ALL}")
                        time.sleep(1)
                        return show_records()
                except ValueError:
                    print(f"{Fore.RED}Введите число.{Style.RESET_ALL}")
                    time.sleep(1)
                    return show_records()
            elif key in [str(i) for i in range(1, 10)]:
                num = int(key)
                if 1 <= num <= len(records):
                    rec = records[num - 1]
                    clear_screen()
                    print(f"{Fore.CYAN}========================================{Style.RESET_ALL}")
                    print(f"{Fore.CYAN}       СТАТИСТИКА ЗАБЕГА #{num}         {Style.RESET_ALL}")
                    print(f"{Fore.CYAN}========================================{Style.RESET_ALL}")
                    print(f"Игрок: {Fore.YELLOW}{rec['name']}{Style.RESET_ALL}")
                    print(f"Дата: {rec['date']}")
                    if rec.get("cheated"): print(f"{Fore.MAGENTA}[Использованы читы]{Style.RESET_ALL}")
                    print(f"\n{Fore.YELLOW}--- ИТОГОВАЯ СТАТИСТИКА ---{Style.RESET_ALL}")
                    print(
                        f"{Fore.WHITE}Время прохождения: {Style.RESET_ALL}{int(rec['time'])} сек ({round(rec['time'] / 60, 1)} мин)")
                    print(f"{Fore.RED}Убито телифонов:  {Style.RESET_ALL}{rec.get('kills', 0)}")
                    print(f"{Fore.WHITE}Выстрелов сделано:{Style.RESET_ALL} {rec.get('shots', 0)}")
                    print(f"{Fore.RED}Промахов:         {Style.RESET_ALL}{rec.get('misses', 0)}")
                    print(f"{Fore.GREEN}Егермейстера выпито:{Style.RESET_ALL}{rec.get('potions', 0)}")
                    print(f"{Fore.RED}Получено урона:   {Style.RESET_ALL}{rec.get('damage', 0)}")
                    achs = rec.get("achievements", [])
                    if achs:
                        print(f"\n{Fore.YELLOW}--- ДОСТИЖЕНИЯ ---{Style.RESET_ALL}")
                        for ach in achs:
                            desc = ACHIEVEMENTS_INFO.get(ach, "")
                            print(f"🏆 {Fore.MAGENTA}{ach}{Style.RESET_ALL} - {desc}")
                    else:
                        print(f"\n{Fore.LIGHTBLACK_EX}Достижений за забег нет.{Style.RESET_ALL}")
                    print(f"\n{Fore.YELLOW}Нажмите любую клавишу для возврата...{Style.RESET_ALL}")
                    clear_input_buffer()
                    msvcrt.getch() if os.name == 'nt' else sys.stdin.read(1)
                    return show_records()
            time.sleep(0.05)
    else:
        input(f"{Fore.CYAN}Нажмите Enter, чтобы вернуться...{Style.RESET_ALL}")


def has_line_of_sight(maze, x1, y1, x2, y2):
    size_h = len(maze);
    size_w = len(maze[0])
    if not (0 <= x1 < size_h and 0 <= y1 < size_w and 0 <= x2 < size_h and 0 <= y2 < size_w): return False
    dx = abs(x2 - x1);
    dy = abs(y2 - y1);
    x, y = x1, y1;
    n = 1 + dx + dy
    x_inc = 1 if x2 > x1 else -1;
    y_inc = 1 if y2 > y1 else -1
    error = dx - dy;
    dx *= 2;
    dy *= 2
    for _ in range(n - 1):
        if error > 0:
            x += x_inc; error -= dy
        elif error < 0:
            y += y_inc; error += dx
        else:
            x += x_inc; y += y_inc; error += dx - dy
        if not (0 <= x < size_h and 0 <= y < size_w): return False
        if (x, y) != (x2, y2) and maze[x][y] == WALL: return False
    return True


def is_dead_end(maze, r, c):
    walls = 0
    if maze[r - 1][c] == WALL: walls += 1
    if maze[r + 1][c] == WALL: walls += 1
    if maze[r][c - 1] == WALL: walls += 1
    if maze[r][c + 1] == WALL: walls += 1
    return walls >= 3


def generate_maze(size_w, size_h, num_potions, num_ammo, num_keys, num_enemies, num_mutants, num_doors, num_coins,
                  num_chests, level_type="normal"):
    global vending_stocks
    vending_stocks = {}
    if size_w % 2 == 0: size_w += 1
    if size_h % 2 == 0: size_h += 1

    if level_type == "boss":
        maze = [[WALL for _ in range(size_w)] for _ in range(size_h)]
        for r in range(2, size_h - 2):
            for c in range(2, size_w - 2):
                maze[r][c] = EMPTY
        boss_obj = Boss(size_h // 2, size_w // 2)
        return maze, (2, 2), [], boss_obj

    maze = [[WALL for _ in range(size_w)] for _ in range(size_h)]
    start_x, start_y = 1, 1
    maze[start_x][start_y] = EMPTY
    walls = []

    def add_walls(r, c):
        for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            nr, nc = r + dr, c + dc
            if 0 < nr < size_h - 1 and 0 < nc < size_w - 1 and maze[nr][nc] == WALL:
                walls.append((r, c, nr, nc))

    add_walls(start_x, start_y)

    while walls:
        idx = random.randint(0, len(walls) - 1)
        r, c, nr, nc = walls.pop(idx)
        if maze[nr][nc] == WALL:
            maze[(r + nr) // 2][(c + nc) // 2] = EMPTY
            maze[nr][nc] = EMPTY
            add_walls(nr, nc)

    boss_obj = None
    boss_x, boss_y = size_h // 2, size_w // 2
    if level_type == "casino":
        room_r, room_c = size_h // 2, size_w // 2
        for r in range(room_r - 3, room_r + 4):
            for c in range(room_c - 3, room_c + 4):
                if 0 < r < size_h - 1 and 0 < c < size_w - 1: maze[r][c] = EMPTY
        for c in range(1, room_c - 3):
            if maze[room_r][c] == WALL: maze[room_r][c] = EMPTY
        for r in range(1, room_r - 3):
            if maze[r][room_c] == WALL: maze[r][room_c] = EMPTY
        for c in range(room_c + 4, size_w - 1):
            if maze[room_r][c] == WALL: maze[room_r][c] = EMPTY
        for r in range(room_r + 4, size_h - 1):
            if maze[r][room_c] == WALL: maze[r][room_c] = EMPTY
        maze[room_r][room_c] = CASINO_MACHINE
        maze[1][1] = CASINO_ENTRY
        dead_ends_temp = [(r, c) for r in range(1, size_h - 1) for c in range(1, size_w - 1) if
                          maze[r][c] == EMPTY and is_dead_end(maze, r, c) and (r, c) != (1, 1) and (r, c) != (
                          room_r, room_c)]
        if dead_ends_temp:
            switch_pos = random.choice(dead_ends_temp)
            maze[switch_pos[0]][switch_pos[1]] = LIGHT_SWITCH

    empty_cells = [(r, c) for r in range(1, size_h - 1) for c in range(1, size_w - 1) if maze[r][c] == EMPTY]

    if level_type == "trader":
        t_x, t_y = size_h // 2, size_w // 2
        for r in range(t_x - 2, t_x + 3):
            for c in range(t_y - 2, t_y + 3):
                if 0 < r < size_h - 1 and 0 < c < size_w - 1: maze[r][c] = EMPTY
        maze[t_x][t_y] = TRADER
        if (t_x, t_y) in empty_cells: empty_cells.remove((t_x, t_y))
        exit_pos = (t_x, t_y + 3)
        if 0 < exit_pos[0] < size_h - 1 and 0 < exit_pos[1] < size_w - 1:
            maze[exit_pos[0]][exit_pos[1]] = EXIT
            if exit_pos in empty_cells: empty_cells.remove(exit_pos)

    if level_type == "normal" and 2 <= num_keys <= 5 and num_keys != 4:
        room_x, room_y = 0, 0;
        found_room = False
        for _ in range(100):
            side = random.choice([0, 1, 2, 3])
            if side == 0:
                rx, ry = random.randint(2, 4), random.randint(4, size_w - 6)
            elif side == 1:
                rx, ry = random.randint(size_h - 6, size_h - 4), random.randint(4, size_w - 6)
            elif side == 2:
                rx, ry = random.randint(4, size_h - 6), random.randint(2, 4)
            else:
                rx, ry = random.randint(4, size_h - 6), random.randint(size_w - 6, size_w - 4)
            is_clear = True
            for r in range(rx - 1, rx + 6):
                for c in range(ry - 1, ry + 6):
                    if r <= 0 or r >= size_h - 1 or c <= 0 or c >= size_w - 1:
                        is_clear = False;
                        break
                if not is_clear: break
            if is_clear: room_x, room_y = rx, ry; found_room = True; break
        if found_room:
            for r in range(room_x, room_x + 5):
                for c in range(room_y, room_y + 5):
                    maze[r][c] = EMPTY
                    if (r, c) in empty_cells: empty_cells.remove((r, c))
            vx, vy = room_x + 2, room_y + 2
            maze[vx][vy] = VENDING
            vending_stocks[(vx, vy)] = random.randint(3, 5)
            enemies_inside = random.randint(2, 3)
            for _ in range(enemies_inside):
                ex, ey = random.randint(room_x, room_x + 4), random.randint(room_y, room_y + 4)
                if (ex, ey) != (vx, vy): maze[ex][ey] = ENEMY
            doors_placed = 0
            for r in range(room_x - 1, room_x + 6):
                for c in range(room_y - 1, room_y + 6):
                    if (r == room_x - 1 or r == room_x + 5 or c == room_y - 1 or c == room_y + 5):
                        if 0 < r < size_h - 1 and 0 < c < size_w - 1 and maze[r][c] == EMPTY:
                            if (r < room_x or r >= room_x + 5 or c < room_y or c >= room_y + 5):
                                maze[r][c] = DOOR
                                if (r, c) in empty_cells: empty_cells.remove((r, c))
                                doors_placed += 1
                                if doors_placed >= 1: break
                if doors_placed >= 1: break

    if level_type == "normal" and num_keys == 4 and empty_cells:
        corners = [(1, 1), (1, size_w - 2), (size_h - 2, 1), (size_h - 2, size_w - 2)]
        random.shuffle(corners);
        placed = False
        for cr, cc in corners:
            nearby = []
            for r in range(max(1, cr - 2), min(size_h - 1, cr + 3)):
                for c in range(max(1, cc - 2), min(size_w - 1, cc + 3)):
                    if maze[r][c] == EMPTY: nearby.append((r, c))
            if nearby:
                target = random.choice(nearby)
                maze[target[0]][target[1]] = NOTE
                if target in empty_cells: empty_cells.remove(target)
                placed = True;
                break
        if not placed and empty_cells:
            dead_ends_note = [cell for cell in empty_cells if is_dead_end(maze, cell[0], cell[1])]
            if dead_ends_note:
                dead_ends_note.sort(key=lambda pos: abs(pos[0] - start_x) + abs(pos[1] - start_y), reverse=True)
                target = dead_ends_note[0]
            else:
                far_cells = sorted(empty_cells, key=lambda pos: abs(pos[0] - start_x) + abs(pos[1] - start_y),
                                   reverse=True)
                target = far_cells[0]
            maze[target[0]][target[1]] = NOTE
            if target in empty_cells: empty_cells.remove(target)

    dead_ends = [cell for cell in empty_cells if is_dead_end(maze, cell[0], cell[1])]
    random.shuffle(dead_ends)
    chest_positions = []
    if num_chests > 0 and level_type != "trader" and level_type != "casino":
        for _ in range(min(num_chests, len(dead_ends))):
            dr, dc = dead_ends.pop()
            chest_positions.append((dr, dc))
            for nr, nc in [(dr - 1, dc), (dr + 1, dc), (dr, dc - 1), (dr, dc + 1)]:
                if 0 < nr < size_h - 1 and 0 < nc < size_w - 1 and maze[nr][nc] == EMPTY and not is_dead_end(maze, nr,
                                                                                                             nc):
                    maze[nr][nc] = DOOR
                    if (nr, nc) in empty_cells: empty_cells.remove((nr, nc))
                    break

    possible_doors = []
    for r, c in empty_cells:
        is_h_corridor = maze[r - 1][c] == WALL and maze[r + 1][c] == WALL
        is_v_corridor = maze[r][c - 1] == WALL and maze[r][c + 1] == WALL
        if is_h_corridor or is_v_corridor:
            if is_h_corridor:
                if maze[r][c - 1] != WALL and maze[r][c + 1] != WALL:
                    if abs(r - start_x) + abs(c - start_y) > 3: possible_doors.append((r, c))
            if is_v_corridor:
                if maze[r - 1][c] != WALL and maze[r + 1][c] != WALL:
                    if abs(r - start_x) + abs(c - start_y) > 3: possible_doors.append((r, c))
    random.shuffle(possible_doors)
    possible_doors = list(set(possible_doors))
    doors_to_place = max(0, num_doors - len(chest_positions))
    for _ in range(min(doors_to_place, len(possible_doors))):
        dr, dc = possible_doors.pop()
        maze[dr][dc] = DOOR
        if (dr, dc) in empty_cells: empty_cells.remove((dr, dc))

    empty_cells.sort(key=lambda pos: abs(pos[0] - start_x) + abs(pos[1] - start_y), reverse=True)
    if level_type == "normal" and empty_cells:
        exit_cells = [c for c in empty_cells if
                      not any(abs(c[0] - cr) <= 3 and abs(c[1] - cc) <= 3 for cr, cc in chest_positions)]
        if not exit_cells: exit_cells = [c for c in empty_cells if c not in chest_positions]
        if not exit_cells: exit_cells = list(empty_cells)
        if exit_cells:
            exit_pos = exit_cells.pop(0)
            maze[exit_pos[0]][exit_pos[1]] = EXIT
            if exit_pos in empty_cells: empty_cells.remove(exit_pos)

    for cr, cc in chest_positions:
        maze[cr][cc] = CHEST
        if (cr, cc) in empty_cells: empty_cells.remove((cr, cc))

    available_for_keys = [cell for cell in empty_cells if abs(cell[0] - start_x) + abs(cell[1] - start_y) > 2]
    if not available_for_keys: available_for_keys = list(empty_cells)
    for _ in range(min(num_keys, len(available_for_keys))):
        key_pos = random.choice(available_for_keys)
        maze[key_pos[0]][key_pos[1]] = ITEM_KEY
        available_for_keys.remove(key_pos)
        if key_pos in empty_cells: empty_cells.remove(key_pos)

    for _ in range(min(num_potions, len(empty_cells))):
        if not empty_cells: break
        p = random.choice(empty_cells);
        maze[p[0]][p[1]] = ITEM_POTION;
        empty_cells.remove(p)
    for _ in range(min(num_ammo, len(empty_cells))):
        if not empty_cells: break
        p = random.choice(empty_cells);
        maze[p[0]][p[1]] = ITEM_AMMO;
        empty_cells.remove(p)
    for _ in range(min(num_coins, len(empty_cells))):
        if not empty_cells: break
        p = random.choice(empty_cells);
        maze[p[0]][p[1]] = ITEM_COIN;
        empty_cells.remove(p)

    if level_type == "normal" and num_keys == 3 and empty_cells:
        t_pos = random.choice(empty_cells);
        maze[t_pos[0]][t_pos[1]] = ITEM_TORCH;
        empty_cells.remove(t_pos)

    if level_type == "normal" and empty_cells:
        num_traps = random.randint(3, 6)
        for _ in range(min(num_traps, len(empty_cells))):
            if not empty_cells: break
            t_pos = random.choice(empty_cells);
            maze[t_pos[0]][t_pos[1]] = TRAP;
            empty_cells.remove(t_pos)

    enemies = []
    for r in range(size_h):
        for c in range(size_w):
            if maze[r][c] == ENEMY: enemies.append(Enemy(r, c, is_mutant=False)); maze[r][c] = EMPTY
    available_for_enemies = [cell for cell in empty_cells if abs(cell[0] - start_x) + abs(cell[1] - start_y) > 4]
    if not available_for_enemies: available_for_enemies = list(empty_cells)
    if level_type != "trader" and level_type != "casino":
        random.shuffle(available_for_enemies)
        for _ in range(min(num_enemies, len(available_for_enemies))):
            e_pos = available_for_enemies.pop();
            enemies.append(Enemy(e_pos[0], e_pos[1], is_mutant=False))
        for _ in range(min(num_mutants, len(available_for_enemies))):
            e_pos = available_for_enemies.pop();
            enemies.append(Enemy(e_pos[0], e_pos[1], is_mutant=True))
    return maze, (start_x, start_y), enemies, boss_obj


def draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, messages, elapsed_time, lights_on):
    out = []
    keys_needed = player.level if player.level < 5 else ("4" if player.level == 5 else "BOSS")
    hp_bar = "█" * (player.hp // 10) + "░" * (10 - player.hp // 10)
    hp_color = Fore.GREEN if player.hp > 50 else (Fore.YELLOW if player.hp > 20 else Fore.RED)
    if player.current_weapon == "none":
        weapon_name = "Кулаки"
    elif player.current_weapon == "pistol":
        weapon_name = "Пистолет (Улучшенный)" if player.pistol_upgraded else "Пистолет"
    elif player.current_weapon == "shotgun":
        weapon_name = "Дробовик"
    elif player.current_weapon == "sniper":
        weapon_name = f"{Fore.CYAN}Снайперская винтовка{Style.RESET_ALL}"
    elif player.current_weapon == "dev":
        weapon_name = f"{Fore.MAGENTA}DEV BLASTER{Style.RESET_ALL}"
    level_names = {1: "УРОВЕНЬ 1", 2: "УРОВЕНЬ 2", 3: "УРОВЕНЬ 3", 4: "УРОВЕНЬ 4", 5: "УРОВЕНЬ 5", 6: "ТОРГОВЫЙ ЭТАЖ",
                   7: "УРОВЕНЬ 6 (БОСС)", 8: "КАЗИНО"}
    current_level_name = level_names.get(player.level, f"УРОВЕНЬ {player.level}")
    out.append(f"{Fore.YELLOW}=== ЛАБИРИНТ | {current_level_name} ==={Style.RESET_ALL}")
    out.append(
        f"HP: {hp_color}{hp_bar} {player.hp}/{player.max_hp}{Style.RESET_ALL} | Ключей: {Fore.CYAN}{player.keys}/{keys_needed}{Style.RESET_ALL} | Патроны: {Fore.WHITE}{player.ammo}{Style.RESET_ALL} | Егер (H): {Fore.GREEN}{player.potions}{Style.RESET_ALL} | Самогон: {Fore.YELLOW}{player.samogon}{Style.RESET_ALL} | Рубли: {Fore.YELLOW}{player.coins}{Style.RESET_ALL} | Подсказки (P): {Fore.CYAN}{player.hints}{Style.RESET_ALL} | {Fore.WHITE}Время: {int(elapsed_time)}с{Style.RESET_ALL}")
    if boss:
        boss_hp_bar = "█" * (boss.hp // 15) + "░" * (10 - boss.hp // 15)
        out.append(f"{Fore.RED}КОРОЛЕВА ТЕЛИФОНОВ HP: {boss_hp_bar} {boss.hp}/150{Style.RESET_ALL}")
    if vending_boss:
        vb_hp_bar = "█" * (vending_boss.hp // 3) + "░" * (10 - vending_boss.hp // 3)
        out.append(f"{Fore.RED}ЗЛОЙ АВТОМАТ HP: {vb_hp_bar} {vending_boss.hp}/30{Style.RESET_ALL}")
    if casino_boss:
        if casino_boss.is_angry:
            if lights_on:
                cb_hp_bar = "█" * (casino_boss.hp // 500) + "░" * (10 - casino_boss.hp // 500)
                out.append(f"{Fore.RED}АВТОМАТ КАЗИНО HP: {cb_hp_bar} {casino_boss.hp}/5000{Style.RESET_ALL}")
            else:
                out.append(f"{Fore.LIGHTBLACK_EX}АВТОМАТ КАЗИНО: ОБЕСТОЧЕН (СВЕТ ВЫКЛЮЧЕН){Style.RESET_ALL}")
    status_str = ""
    if player.drunk_stacks > 0: status_str += f"{Fore.MAGENTA}[ОПЬЯНЕНИЕ: +{player.drunk_stacks}% к промаху]{Style.RESET_ALL} "
    if player.has_dev_weapon: status_str += f"{Fore.MAGENTA}[РЕЖИМ РАЗРАБОТЧИКА: Z - ТЕЛЕПОРТ]{Style.RESET_ALL} "
    if player.god_mode: status_str += f"{Fore.RED}[БЕСКОНЕЧНЫЕ РЕСУРСЫ]{Style.RESET_ALL} "
    if player.blind_timer > 0: status_str += f"{Fore.RED}[СЛЕПОТА: Радиус обзора снижен]{Style.RESET_ALL} "
    if player.left_hand == "torch": status_str += f"{Fore.YELLOW}[В ЛЕВОЙ РУКЕ: Факел]{Style.RESET_ALL} "
    if player.hint_timer > 0: status_str += f"{Fore.CYAN}[ПОДСКАЗКА: Ключ подсвечен]{Style.RESET_ALL} "
    if player.berserk_timer > 0: status_str += f"{Fore.RED}[БЕРСЕРК: Урон x2, {player.berserk_timer} выстр.]{Style.RESET_ALL} "
    if not lights_on: status_str += f"{Fore.RED}[СВЕТ ВЫКЛЮЧЕН]{Style.RESET_ALL} "
    if status_str: out.append(status_str)
    current_miss = int(player.get_miss_chance() * 100)
    out.append(f"Оружие: {Fore.CYAN}{weapon_name}{Style.RESET_ALL} (Сменить: E) | Шанс промаха: {current_miss}%")
    interactable, pos = is_interactable_nearby(maze, player)
    if interactable == TRADER:
        out.append(f"{Fore.MAGENTA}Бомж рядом! Нажмите E, чтобы открыть магазин.{Style.RESET_ALL}")
    elif interactable == VENDING:
        stock = vending_stocks.get(pos, 0)
        out.append(
            f"{Fore.BLUE}Торговый автомат рядом! (Осталось запасов: {stock}) Нажмите E, чтобы купить.{Style.RESET_ALL}")
    elif interactable == CASINO_MACHINE:
        if lights_on:
            out.append(f"{Fore.GREEN}Автомат Казино рядом! Нажмите E, чтобы сыграть.{Style.RESET_ALL}")
        else:
            out.append(f"{Fore.LIGHTBLACK_EX}Автомат Казино обесточен... Нажмите E (бесполезно).{Style.RESET_ALL}")
    elif interactable == CASINO_ENTRY:
        out.append(f"{Fore.GREEN}Вход в казино рядом! Нажмите E, чтобы войти.{Style.RESET_ALL}")
    out.append(
        f"{Fore.WHITE}W/A/S/D - шаг | ПРОБЕЛ - выстрел | E - действие | H - выпить | P - подсказка | I - инвентарь | F - рывок | R - берсерк{Style.RESET_ALL}\n")
    current_vision = player.get_vision_radius(maze, lights_on)
    size_h = len(maze);
    size_w = len(maze[0])
    casino_room = None
    if player.level == 8:
        room_r, room_c = size_h // 2, size_w // 2
        casino_room = (room_r - 3, room_c - 3, room_r + 3, room_c + 3)
    for r in range(size_h):
        row_str = ""
        for c in range(size_w):
            is_mutant = any(e.x == r and e.y == c and e.is_mutant for e in enemies)
            is_enemy = any(e.x == r and e.y == c and not e.is_mutant for e in enemies)
            is_boss = (boss and boss.x == r and boss.y == c)
            is_vboss = (vending_boss and vending_boss.x == r and vending_boss.y == c)
            is_cboss = (casino_boss and casino_boss.x == r and casino_boss.y == c)
            in_casino_room = (
                        casino_room is not None and casino_room[0] <= r <= casino_room[2] and casino_room[1] <= c <=
                        casino_room[3])
            if player.current_weapon == "dev":
                is_visible = True
            elif in_casino_room and lights_on:
                is_visible = True
            else:
                dist = math.hypot(r - player.x, c - player.y)
                is_visible = dist <= current_vision and has_line_of_sight(maze, player.x, player.y, r, c)
            is_hint_target = False
            if player.hint_timer > 0 and player.hint_target == (r, c): is_hint_target = True
            if r == player.x and c == player.y:
                row_str += f"{Fore.BLUE}☺ {Style.RESET_ALL}"
            elif is_hint_target:
                row_str += f"{Fore.YELLOW}¤ {Style.RESET_ALL}"
            elif not is_visible:
                row_str += f"{Fore.BLACK}▓ {Style.RESET_ALL}"
            elif is_boss:
                row_str += f"{Fore.RED}☠ {Style.RESET_ALL}"
            elif is_vboss:
                row_str += f"{Fore.RED}⌨ {Style.RESET_ALL}"
            elif is_cboss:
                if casino_boss.is_angry:
                    if lights_on:
                        row_str += f"{Fore.RED}🎰{Style.RESET_ALL}"
                    else:
                        row_str += f"{Fore.LIGHTBLACK_EX}🎰{Style.RESET_ALL}"
                else:
                    row_str += f"{Fore.BLUE}⌨ {Style.RESET_ALL}"
            elif is_mutant:
                row_str += f"{Fore.MAGENTA}🕷️ {Style.RESET_ALL}"
            elif is_enemy:
                row_str += f"{Fore.RED}👾{Style.RESET_ALL}"
            elif maze[r][c] == WALL:
                row_str += f"{Fore.RED}▓ {Style.RESET_ALL}"
            elif maze[r][c] == EMPTY:
                row_str += f"{Fore.LIGHTBLACK_EX}· {Style.RESET_ALL}"
            elif maze[r][c] == ITEM_POTION:
                row_str += f"{Fore.GREEN}♥ {Style.RESET_ALL}"
            elif maze[r][c] == ITEM_KEY:
                row_str += f"{Fore.CYAN}⚿ {Style.RESET_ALL}"
            elif maze[r][c] == ITEM_AMMO:
                row_str += f"{Fore.WHITE}⁍ {Style.RESET_ALL}"
            elif maze[r][c] == ITEM_COIN:
                row_str += f"{Fore.YELLOW}₽ {Style.RESET_ALL}"
            elif maze[r][c] == DOOR:
                row_str += f"{Fore.YELLOW}▩ {Style.RESET_ALL}"
            elif maze[r][c] == EXIT:
                row_str += f"{Fore.MAGENTA}▰ {Style.RESET_ALL}"
            elif maze[r][c] == CHEST:
                row_str += f"{Fore.YELLOW}☒ {Style.RESET_ALL}"
            elif maze[r][c] == TRADER:
                row_str += f"{Fore.MAGENTA}☻ {Style.RESET_ALL}"
            elif maze[r][c] == VENDING:
                row_str += f"{Fore.BLUE}⌨ {Style.RESET_ALL}"
            elif maze[r][c] == NOTE:
                row_str += f"{Fore.LIGHTYELLOW_EX}✉ {Style.RESET_ALL}"
            elif maze[r][c] == TRAP:
                row_str += f"{Fore.LIGHTBLACK_EX}^ {Style.RESET_ALL}"
            elif maze[r][c] == ITEM_TORCH:
                row_str += f"{Fore.YELLOW}† {Style.RESET_ALL}"
            elif maze[r][c] == CASINO_ENTRY:
                row_str += f"{Fore.GREEN}▣ {Style.RESET_ALL}"
            elif maze[r][c] == LIGHT_SWITCH:
                row_str += f"{Fore.YELLOW}☼ {Style.RESET_ALL}"
        out.append(row_str)
    out.append("")
    for msg in messages: out.append(msg)
    clear_screen()
    print("\n".join(out))
    sys.stdout.flush()


def get_key():
    if os.name == 'nt':
        try:
            if msvcrt.kbhit():
                ch = msvcrt.getch()
                if ch in (b'\x00', b'\xe0'): msvcrt.getch(); return None
                if ch == b' ': return 'space'
                if ch in (b'\r', b'\n'): return 'enter'
                return ch.decode('utf-8').lower()
            return None
        except Exception:
            val = input(f"{Fore.YELLOW}Введите ход: {Style.RESET_ALL}").lower()
            if val == ' ': return 'space'
            if val == '': return 'enter'
            return val
    else:
        fd = sys.stdin.fileno();
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno());
            ch = sys.stdin.read(1)
            if ch == ' ': return 'space'
            if ch in ('\r', '\n'): return 'enter'
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch.lower() if ch else None


def move_enemies(maze, player, enemies, boss, vending_boss, casino_boss, lights_on):
    for e in enemies:
        dist = abs(e.x - player.x) + abs(e.y - player.y)
        alert_radius = 6

        if dist <= alert_radius:
            if dist == 1: continue
            dx = 0 if e.x == player.x else (1 if player.x > e.x else -1)
            dy = 0 if e.y == player.y else (1 if player.y > e.y else -1)
            moves = [(dx, 0), (0, dy)] if abs(e.x - player.x) > abs(e.y - player.y) else [(0, dy), (dx, 0)]
            for mx, my in moves:
                nx, ny = e.x + mx, e.y + my
                if nx == player.x and ny == player.y: continue
                if maze[nx][ny] != WALL and maze[nx][ny] != DOOR and not any(
                        other.x == nx and other.y == ny for other in enemies):
                    e.x, e.y = nx, ny;
                    break
    if boss:
        for _ in range(2):
            dist = abs(boss.x - player.x) + abs(boss.y - player.y)
            alert_radius = 12
            if dist <= alert_radius:
                if dist == 1: return
                dx = 0 if boss.x == player.x else (1 if player.x > boss.x else -1)
                dy = 0 if boss.y == player.y else (1 if player.y > boss.y else -1)
                moves = [(dx, 0), (0, dy)] if abs(boss.x - player.x) > abs(boss.y - player.y) else [(0, dy), (dx, 0)]
                for mx, my in moves:
                    nx, ny = boss.x + mx, boss.y + my
                    if nx == player.x and ny == player.y: continue
                    if maze[nx][ny] != WALL and maze[nx][ny] != DOOR and not any(
                            other.x == nx and other.y == ny for other in enemies):
                        boss.x, boss.y = nx, ny;
                        break
    if vending_boss:
        dist = abs(vending_boss.x - player.x) + abs(vending_boss.y - player.y)
        alert_radius = 10
        if dist <= alert_radius:
            if dist == 1: return
            dx = 0 if vending_boss.x == player.x else (1 if player.x > vending_boss.x else -1)
            dy = 0 if vending_boss.y == player.y else (1 if player.y > vending_boss.y else -1)
            moves = [(dx, 0), (0, dy)] if abs(vending_boss.x - player.x) > abs(vending_boss.y - player.y) else [(0, dy),
                                                                                                                (dx, 0)]
            for mx, my in moves:
                nx, ny = vending_boss.x + mx, vending_boss.y + my
                if nx == player.x and ny == player.y: continue
                if maze[nx][ny] != WALL and maze[nx][ny] != DOOR and not any(
                        other.x == nx and other.y == ny for other in enemies):
                    vending_boss.x, vending_boss.y = nx, ny;
                    break
    if casino_boss and lights_on and casino_boss.is_angry:
        casino_boss.move_cooldown += 1
        alert_radius = 8
        if casino_boss.move_cooldown >= 2:
            dist = abs(casino_boss.x - player.x) + abs(casino_boss.y - player.y)
            if dist <= alert_radius:
                if dist != 1:
                    dx = 0 if casino_boss.x == player.x else (1 if player.x > casino_boss.x else -1)
                    dy = 0 if casino_boss.y == player.y else (1 if player.y > casino_boss.y else -1)
                    moves = [(dx, 0), (0, dy)] if abs(casino_boss.x - player.x) > abs(casino_boss.y - player.y) else [
                        (0, dy), (dx, 0)]
                    for mx, my in moves:
                        nx, ny = casino_boss.x + mx, casino_boss.y + my
                        if nx == player.x and ny == player.y: continue
                        if maze[nx][ny] != WALL and maze[nx][ny] != DOOR:
                            casino_boss.x, casino_boss.y = nx, ny;
                            break
            casino_boss.move_cooldown = 0


def check_collision(maze, player, enemies, boss, vending_boss, casino_boss, prev_x, prev_y, tutorial=False,
                    lights_on=True):
    if tutorial: return None
    for e in enemies:
        if abs(e.x - player.x) + abs(e.y - player.y) == 1:
            dmg = 20 if e.is_mutant else 10
            player.hp -= dmg;
            player.stats_damage_taken += dmg
            if e.is_mutant:
                return f"{Fore.RED}Мутант ударил вас! -{dmg} HP. Дед: \"{random.choice(DAMAGE_PHRASES)}\"{Style.RESET_ALL}"
            else:
                return f"{Fore.RED}Телифон укусил вас! -{dmg} HP. Дед: \"{random.choice(DAMAGE_PHRASES)}\"{Style.RESET_ALL}"
    if boss:
        if abs(boss.x - player.x) + abs(boss.y - player.y) == 1:
            player.hp -= 20;
            player.stats_damage_taken += 20
            return f"{Fore.RED}КОРОЛЕВА ТЕЛИФОНОВ ударила вас! -20 HP{Style.RESET_ALL}"
    if vending_boss:
        if abs(vending_boss.x - player.x) + abs(vending_boss.y - player.y) == 1:
            player.hp -= 20;
            player.stats_damage_taken += 20
            return f"{Fore.RED}ЗЛОЙ АВТОМАТ ударил вас током! -20 HP{Style.RESET_ALL}"
    if casino_boss and lights_on and casino_boss.is_angry:
        if abs(casino_boss.x - player.x) + abs(casino_boss.y - player.y) == 1:
            player.hp -= 20;
            player.stats_damage_taken += 20
            return f"{Fore.RED}АВТОМАТ КАЗИНО ударил вас! -20 HP{Style.RESET_ALL}"
    return None


def open_chest(player):
    if player.coins < 3 and not player.god_mode:
        return f"{Fore.RED}Недостаточно рублей! (Нужно 3). Дед: \"{random.choice(CHEST_NO_MONEY_PHRASES)}\"{Style.RESET_ALL}", False
    clear_screen()
    print(f"{Fore.YELLOW}Вы нашли сундук. Открыть его за 3 рубля? (Y/N): {Style.RESET_ALL}", end="");
    sys.stdout.flush()
    while True:
        key = get_key()
        if key in ('y', 'н'):
            choice = 'y'; break
        elif key in ('n', 'т'):
            choice = 'n'; break
        time.sleep(0.05)
    if choice == 'n': return f"{Fore.YELLOW}Вы отказались. Дед: \"{random.choice(CHEST_DECLINED_PHRASES)}\"{Style.RESET_ALL}", False
    if not player.god_mode: player.coins -= 3
    clear_screen();
    print(f"{Fore.YELLOW}Вы заплатили 3 рубля и открываете сундук...{Style.RESET_ALL}\n");
    time.sleep(0.5)
    total_loot = random.randint(5, 8)
    for _ in range(15):
        print(f"\r{Fore.CYAN}Содержимое сундука: {random.randint(0, total_loot)} предметов...{Style.RESET_ALL}", end="",
              flush=True);
        time.sleep(0.1)
    loot_ammo = random.randint(0, total_loot)
    remaining = total_loot - loot_ammo
    loot_potion = random.randint(0, remaining)
    loot_coin = remaining - loot_potion
    player.ammo += loot_ammo;
    player.potions += loot_potion;
    player.coins += loot_coin
    print(f"\r{' ' * 50}\r{Fore.GREEN}В сундуке оказалось:{Style.RESET_ALL}")
    if loot_ammo > 0: print(f"  {Fore.WHITE}Патроны: +{loot_ammo}{Style.RESET_ALL}")
    if loot_potion > 0: print(f"  {Fore.GREEN}Егермейстер: +{loot_potion}{Style.RESET_ALL}")
    if loot_coin > 0: print(f"  {Fore.YELLOW}Рубли: +{loot_coin}{Style.RESET_ALL}")
    if total_loot == 0: print(f"{Fore.RED}Увы, сундук пуст...{Style.RESET_ALL}")
    print(f"\n{Fore.MAGENTA}Дед: \"{random.choice(CHEST_OPEN_PHRASES)}\"{Style.RESET_ALL}")
    input("\nНажмите Enter, чтобы продолжить...")
    return f"{Fore.GREEN}Сундук успешно открыт!{Style.RESET_ALL}", True


def talk_to_trader(player, active_messages):
    clear_input_buffer();
    time.sleep(0.2)
    need_redraw = True;
    msg = "";
    selected_option = 0;
    mode = "buy"
    print(f"{Fore.MAGENTA}Дед: \"{random.choice(TRADER_VISIT_PHRASES)}\"{Style.RESET_ALL}");
    time.sleep(1.5)
    buy_items = [
        ("Дробовик", 10, 1, 0, 1),
        ("Улучшение пистолета (Урон 25)", 10, 0, 0, 6),
        ("Дальность пистолета (4 кл.)", 10, 0, 0, 8),
        ("Самогон (+50 HP)", 12, 0, 0, 7),
        ("Егермейстер", 3, 0, 2, 2),
        ("2 патрона", 2, 1, 0, 3),
        ("+30 к макс. HP", 10, 0, 0, 4),
        ("Поговорить с бомжом", 0, 0, 0, 5),
        ("Выйти", 0, 0, 0, 0)
    ]
    sell_items = [("2 патрона", 1, 2), ("Егермейстер", 2, 1), ("Выйти", 0, 0)]
    while True:
        if need_redraw:
            clear_screen()
            print(f"{Fore.MAGENTA}========================================{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}          ЛАВКА БОМЖА ВАСИЛИЯ          {Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}========================================{Style.RESET_ALL}")
            print(
                f"Ваши ресурсы: {Fore.YELLOW}{player.coins}₽{Style.RESET_ALL} | {Fore.GREEN}{player.potions}Егер.{Style.RESET_ALL} | {Fore.WHITE}{player.ammo}патр.{Style.RESET_ALL}")
            print(f"Режим: {Fore.CYAN}{'ПОКУПКА' if mode == 'buy' else 'ПРОДАЖА'}{Style.RESET_ALL} (Переключить: R)")
            print(f"{Fore.MAGENTA}----------------------------------------{Style.RESET_ALL}")
            if mode == "buy":
                for i, item in enumerate(buy_items):
                    name, c_rub, c_eg, c_amm, _ = item
                    can_afford = (
                                             player.coins >= c_rub and player.potions >= c_eg and player.ammo >= c_amm) or player.god_mode
                    price_parts = []
                    if c_rub > 0: price_parts.append(f"{c_rub}₽")
                    if c_eg > 0: price_parts.append(f"{c_eg}Егер.")
                    if c_amm > 0: price_parts.append(f"{c_amm}патр.")
                    price_str = " + ".join(price_parts) if price_parts else "БЕСПЛАТНО"
                    color = Fore.WHITE if can_afford else Fore.LIGHTBLACK_EX
                    prefix = f"{Fore.CYAN}> {i + 1}. " if i == selected_option else f"  {i + 1}. "

                    if name == "Дробовик" and player.has_shotgun:
                        print(f"  {i + 1}. {Fore.LIGHTBLACK_EX}Дробовик (Уже куплен){Style.RESET_ALL}")
                    elif "Улучшение пистолета" in name and player.pistol_upgraded:
                        print(f"  {i + 1}. {Fore.LIGHTBLACK_EX}Улучшение пистолета (Уже куплено){Style.RESET_ALL}")
                    elif "Дальность пистолета" in name and player.pistol_range_upgraded:
                        print(f"  {i + 1}. {Fore.LIGHTBLACK_EX}Дальность пистолета (Уже куплено){Style.RESET_ALL}")
                    elif name == "Поговорить с бомжом":
                        print(f"{prefix}{Fore.MAGENTA}{name}{Style.RESET_ALL}")
                    else:
                        print(f"{prefix}{color}{name:<30}{Style.RESET_ALL} - {Fore.YELLOW}{price_str}{Style.RESET_ALL}")
            else:
                for i, item in enumerate(sell_items):
                    name, price, amount = item
                    prefix = f"{Fore.CYAN}> {i + 1}. " if i == selected_option else f"  {i + 1}. "
                    if name == "Выйти":
                        print(f"{prefix}{Fore.WHITE}Выйти{Style.RESET_ALL}")
                    else:
                        print(
                            f"{prefix}{Fore.WHITE}Продать {name:<20}{Style.RESET_ALL} - {Fore.YELLOW}+{price}₽{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}========================================{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}W/S - выбор | ENTER - купить | R - режим | Q - уйти{Style.RESET_ALL}")
            if msg: print(f"\n{msg}"); msg = ""
            sys.stdout.flush();
            need_redraw = False
        key = get_key()
        if not key: time.sleep(0.05); continue
        current_list = buy_items if mode == "buy" else sell_items
        if key in ('w', 'ц'):
            selected_option = (selected_option - 1) % len(current_list); need_redraw = True
        elif key in ('s', 'ы'):
            selected_option = (selected_option + 1) % len(current_list); need_redraw = True
        elif key in ('r', 'к'):
            mode = "sell" if mode == "buy" else "buy"
            selected_option = 0;
            need_redraw = True
        elif key in ('q', 'escape', 'й') or (key == 'enter' and (
                current_list[selected_option][0] == "Выйти" or current_list[selected_option][-1] == 0 and
                current_list[selected_option][0] != "Поговорить с бомжом")):
            break
        elif key == 'enter':
            need_redraw = True
            if mode == "buy":
                name, c_rub, c_eg, c_amm, action_id = buy_items[selected_option]
                if action_id == 0: break
                if action_id == 5:
                    while True:
                        clear_screen()
                        print(f"{Fore.MAGENTA}Вы подходите к бомжу и пытаетесь завязать беседу...{Style.RESET_ALL}")
                        print(
                            f"{Fore.LIGHTBLACK_EX}(Чтобы выйти из диалога, оставьте строку пустой или напишите 'q'){Style.RESET_ALL}")
                        phrase = input(f"{Fore.YELLOW}Что сказать бомжу? {Style.RESET_ALL}").strip().lower()
                        if phrase == "" or phrase == "q": break
                        if phrase == "я знаю что ты умеешь говорить":
                            player.trader_talk_count += 1
                            if player.trader_talk_count >= 3 and not player.has_sniper:
                                print(f"\n{Fore.RED}Бомж: БЛЯТЬ! Ты меня раскус...{Style.RESET_ALL}")
                                print(
                                    f"{Fore.MAGENTA}Бомж достает из-за пазухи Снайперскую винтовку и отдает ее тебе.{Style.RESET_ALL}")
                                print(
                                    f"{Fore.GREEN}ВЫ ПОЛУЧИЛИ СНАЙПЕРСКУЮ ВИНТОВКУ! (Урон 50, 3 патр.){Style.RESET_ALL}")
                                player.has_sniper = True;
                                player.current_weapon = "sniper";
                                player.trader_talk_count = 0
                                player.unlock_achievement("А все таки он говорит", active_messages)
                                print(f"{Fore.MAGENTA}Дед: \"{random.choice(TRADER_SNIPER_PHRASES)}\"{Style.RESET_ALL}")
                            elif player.has_sniper:
                                print(
                                    f"\n{Fore.MAGENTA}Бомж: ... (Он уже отдал тебе оружие, чего тебе еще надо?){Style.RESET_ALL}")
                            else:
                                print(
                                    f"\n{Fore.MAGENTA}Бомж: ... (Он молчит, но ты видишь, как у него дергается глаз){Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.MAGENTA}Бомж: ...{Style.RESET_ALL}")
                        input(f"\n{Fore.CYAN}Нажмите Enter, чтобы сказать следующую фразу...{Style.RESET_ALL}")
                    need_redraw = True;
                    continue
                if action_id == 1 and player.has_shotgun: msg = f"{Fore.YELLOW}У тебя уже есть дробовик, дед!{Style.RESET_ALL}"; continue
                if action_id == 6 and player.pistol_upgraded: msg = f"{Fore.YELLOW}Пистолет уже улучшен!{Style.RESET_ALL}"; continue
                if action_id == 8 and player.pistol_range_upgraded: msg = f"{Fore.YELLOW}Дальность пистолета уже улучшена!{Style.RESET_ALL}"; continue
                if player.coins >= c_rub and player.potions >= c_eg and player.ammo >= c_amm or player.god_mode:
                    if not player.god_mode: player.coins -= c_rub; player.potions -= c_eg; player.ammo -= c_amm
                    if action_id == 1:
                        player.has_shotgun = True; player.current_weapon = "shotgun"; msg = f"{Fore.GREEN}Сделка состоялась! Василий отдал тебе дробовик.{Style.RESET_ALL}"
                    elif action_id == 2:
                        player.potions += 1; msg = f"{Fore.GREEN}Куплен 1 Егермейстер.{Style.RESET_ALL}"
                    elif action_id == 3:
                        player.ammo += 2; msg = f"{Fore.GREEN}Куплено 2 патрона.{Style.RESET_ALL}"
                    elif action_id == 4:
                        player.max_hp += 30; player.hp = min(player.max_hp,
                                                             player.hp + 30); msg = f"{Fore.GREEN}Вы увеличили макс. HP на 30 и вылечились!{Style.RESET_ALL}"
                    elif action_id == 6:
                        player.pistol_upgraded = True; player.has_pistol = True; msg = f"{Fore.GREEN}Пистолет улучшен! Теперь урон 25.{Style.RESET_ALL}"
                    elif action_id == 7:
                        player.samogon += 1; msg = f"{Fore.GREEN}Куплен 1 Самогон (+50 HP).{Style.RESET_ALL}"
                    elif action_id == 8:
                        player.pistol_range_upgraded = True; player.has_pistol = True; msg = f"{Fore.GREEN}Дальность пистолета улучшена до 4 клеток!{Style.RESET_ALL}"
                else:
                    msg = f"{Fore.RED}Не хватает ресурсов для покупки!{Style.RESET_ALL}"
            else:
                name, price, amount = sell_items[selected_option]
                if name == "Выйти": break
                if name == "2 патрона" and player.ammo >= amount:
                    player.ammo -= amount;
                    player.coins += int(price);
                    msg = f"{Fore.GREEN}Вы продали 2 патрона за {int(price)}₽.{Style.RESET_ALL}"
                elif name == "Егермейстер" and player.potions >= amount:
                    player.potions -= amount;
                    player.coins += int(price);
                    msg = f"{Fore.GREEN}Вы продали Егермейстер за {int(price)}₽.{Style.RESET_ALL}"
                else:
                    msg = f"{Fore.RED}У вас нет этого ресурса!{Style.RESET_ALL}"
        time.sleep(0.05)
    clear_input_buffer();
    time.sleep(0.2)


def use_vending_machine(player, pos, maze, active_messages):
    global vending_stocks
    if pos not in vending_stocks or vending_stocks[pos] <= 0:
        clear_screen();
        print(f"{Fore.RED}Этот автомат пуст. Запасы кончились.{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}Дед: \"Бля, пусто. Даже тут наебали.\"{Style.RESET_ALL}");
        time.sleep(2);
        return None
    clear_input_buffer();
    time.sleep(0.2)
    need_redraw = True;
    msg = "";
    selected_option = 0
    print(f"{Fore.MAGENTA}Дед: \"{random.choice(VENDING_PHRASES)}\"{Style.RESET_ALL}");
    time.sleep(1.5)
    loot_types = [("Егермейстер", "potion", 1), ("Патроны", "ammo", 1), ("Подсказка", "hint", 12)]
    random.shuffle(loot_types)
    vending_items = []
    for name, key, price_per_item in loot_types:
        amount = random.randint(1, 5) if key != "hint" else 1;
        cost = amount * price_per_item
        vending_items.append((name, amount, cost, key))
    vending_items.append(("Выйти", 0, 0, "exit"));
    vending_items.append(("ВЫСТРЕЛИТЬ В АВТОМАТ (1 патрон)", 0, 0, "shoot"))
    while True:
        if need_redraw:
            clear_screen()
            print(f"{Fore.BLUE}========================================{Style.RESET_ALL}")
            print(f"{Fore.BLUE}          ТОРГОВЫЙ АВТОМАТ             {Style.RESET_ALL}")
            print(f"{Fore.BLUE}========================================{Style.RESET_ALL}")
            print(
                f"Ваши рубли: {Fore.YELLOW}{player.coins}₽{Style.RESET_ALL} | Патроны: {Fore.WHITE}{player.ammo}{Style.RESET_ALL}")
            print(f"Осталось запасов в автомате: {Fore.RED}{vending_stocks[pos]}{Style.RESET_ALL}")
            print(f"{Fore.BLUE}----------------------------------------{Style.RESET_ALL}")
            for i, item in enumerate(vending_items):
                name, amount, cost, key = item
                if key == "exit":
                    prefix = f"{Fore.CYAN}> {i + 1}. " if i == selected_option else f"  {i + 1}. "
                    print(f"{prefix}{Fore.WHITE}{name}{Style.RESET_ALL}")
                elif key == "shoot":
                    prefix = f"{Fore.CYAN}> {i + 1}. " if i == selected_option else f"  {i + 1}. "
                    print(f"{prefix}{Fore.RED}{name}{Style.RESET_ALL}")
                else:
                    can_afford = player.coins >= cost or player.god_mode
                    color = Fore.WHITE if can_afford else Fore.LIGHTBLACK_EX
                    prefix = f"{Fore.CYAN}> {i + 1}. " if i == selected_option else f"  {i + 1}. "
                    print(f"{prefix}{color}{amount} {name}{Style.RESET_ALL} - {Fore.YELLOW}{cost}₽{Style.RESET_ALL}")
            print(f"{Fore.BLUE}========================================{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}W/S - выбор | ENTER - купить/выстрелить | Q - уйти{Style.RESET_ALL}")
            if msg: print(f"\n{msg}"); msg = ""
            sys.stdout.flush();
            need_redraw = False
        key = get_key()
        if not key: time.sleep(0.05); continue
        if key in ('w', 'ц'):
            selected_option = (selected_option - 1) % len(vending_items); need_redraw = True
        elif key in ('s', 'ы'):
            selected_option = (selected_option + 1) % len(vending_items); need_redraw = True
        elif key in ('q', 'escape', 'й'):
            break
        elif key == 'enter':
            need_redraw = True
            name, amount, cost, action_id = vending_items[selected_option]
            if action_id == "exit":
                break
            elif action_id == "shoot":
                if player.ammo > 0:
                    player.ammo -= 1;
                    roll = random.random()
                    if roll < 0.40:
                        msg = f"{Fore.GREEN}БАХ! Автомат сбоит и выдает случайный товар...{Style.RESET_ALL}\n{Fore.MAGENTA}Дед: \"{random.choice(VENDING_SHOOT_PHRASES)}\"{Style.RESET_ALL}"
                        item = random.choice(["potion", "ammo", "hint"])
                        if item == "potion":
                            player.potions += 3; msg += f"\n{Fore.GREEN}Вам выпало 3 Егермейстера!{Style.RESET_ALL}"
                        elif item == "ammo":
                            player.ammo += 10; msg += f"\n{Fore.WHITE}Вам выпало 10 патронов!{Style.RESET_ALL}"
                        else:
                            player.hints += 1; msg += f"\n{Fore.CYAN}Вам выпала Подсказка!{Style.RESET_ALL}"
                    elif roll < 0.70:
                        player.hp -= 50;
                        msg = f"{Fore.RED}РИКОШЕТ! Пуля отскочила и попала деду в лицо! -50 HP!{Style.RESET_ALL}\n{Fore.MAGENTA}Дед: \"{random.choice(VENDING_REBOUND_PHRASES)}\"{Style.RESET_ALL}"
                    else:
                        msg = f"{Fore.RED}АВТОМАТ ОЖИЛ И ВЗБЕСИЛСЯ! (Он стал враждебным){Style.RESET_ALL}\n{Fore.MAGENTA}Дед: \"{random.choice(VENDING_ALIVE_PHRASES)}\"{Style.RESET_ALL}"
                        time.sleep(1.5);
                        return VendingBoss(pos[0], pos[1])
                else:
                    msg = f"{Fore.RED}У вас нет патронов!{Style.RESET_ALL}"
            else:
                if vending_stocks[pos] <= 0: msg = f"{Fore.RED}Запасы автомата исчерпаны!{Style.RESET_ALL}"; continue
                if player.coins >= cost or player.god_mode:
                    if not player.god_mode: player.coins -= cost
                    vending_stocks[pos] -= 1
                    if action_id == "potion":
                        player.potions += amount; msg = f"{Fore.GREEN}Автомат выдал {amount} Егермейстер(а).{Style.RESET_ALL}"
                    elif action_id == "ammo":
                        player.ammo += amount; msg = f"{Fore.GREEN}Автомат выдал {amount} патронов.{Style.RESET_ALL}"
                    elif action_id == "hint":
                        player.hints += 1; msg = f"{Fore.CYAN}Автомат выдал Подсказку (в инвентарь).{Style.RESET_ALL}"
                    random.shuffle(loot_types)
                    vending_items = []
                    for n, k, p in loot_types:
                        a = random.randint(1, 5) if k != "hint" else 1;
                        c = a * p
                        vending_items.append((n, a, c, k))
                    vending_items.append(("Выйти", 0, 0, "exit"));
                    vending_items.append(("ВЫСТРЕЛИТЬ В АВТОМАТ (1 патрон)", 0, 0, "shoot"))
                else:
                    msg = f"{Fore.RED}Не хватает рублей!{Style.RESET_ALL}"
        time.sleep(0.05)
    clear_input_buffer();
    time.sleep(0.2);
    return None


def open_inventory(player, enemies, maze):
    clear_input_buffer();
    time.sleep(0.2)
    action_taken = False;
    msg = "";
    need_redraw = True
    while True:
        if need_redraw:
            clear_screen()
            hp_bar = "█" * (player.hp // 10) + "░" * (10 - player.hp // 10)
            hp_color = Fore.GREEN if player.hp > 50 else (Fore.YELLOW if player.hp > 20 else Fore.RED)
            print(f"{Fore.CYAN}========================================{Style.RESET_ALL}")
            print(f"{Fore.CYAN}              ИНВЕНТАРЬ ДЕДА            {Style.RESET_ALL}")
            print(f"{Fore.CYAN}========================================{Style.RESET_ALL}")
            print(f"HP: {hp_color}{hp_bar} {player.hp}/{player.max_hp}{Style.RESET_ALL}")
            print(
                f"Патроны: {Fore.WHITE}{player.ammo}{Style.RESET_ALL} | Ключи: {Fore.CYAN}{player.keys}{Style.RESET_ALL} | Рубли: {Fore.YELLOW}{player.coins}{Style.RESET_ALL}")
            print(f"Егермейстер в сумке: {Fore.GREEN}{player.potions}{Style.RESET_ALL}")
            print(f"Самогон в сумке: {Fore.YELLOW}{player.samogon}{Style.RESET_ALL}")
            print(f"Подсказки в сумке: {Fore.CYAN}{player.hints}{Style.RESET_ALL} (Используются кнопкой P в игре)")
            if player.has_note:
                print(f"{Fore.LIGHTYELLOW_EX}Записка: \"я знаю что ты умеешь говорить\"{Style.RESET_ALL}")
                print(
                    f"  {Fore.MAGENTA}Комментарий деда: \"Здесь не единой души нет. Если увижу — допрошу.\"{Style.RESET_ALL}")
            if player.god_mode: print(f"{Fore.RED}[БЕСКОНЕЧНЫЕ РЕСУРСЫ АКТИВИРОВАНЫ]{Style.RESET_ALL}")
            print(f"{Fore.CYAN}----------------------------------------{Style.RESET_ALL}")
            print(f"{Fore.WHITE}СМЕНА ОРУЖИЯ (нажмите цифру):{Style.RESET_ALL}")
            if player.has_pistol:
                if player.current_weapon == "pistol":
                    print(
                        f"  1. {Fore.GREEN}[В РУКАХ] Пистолет{Style.RESET_ALL} (Урон: {25 if player.pistol_upgraded else 15}, Дальн: {4 if player.pistol_range_upgraded else 3})")
                else:
                    print(
                        f"  1. {Fore.WHITE}Пистолет{Style.RESET_ALL} (Урон: {25 if player.pistol_upgraded else 15}, Дальн: {4 if player.pistol_range_upgraded else 3})")
            else:
                print(f"  1. {Fore.LIGHTBLACK_EX}Пистолет (не найден){Style.RESET_ALL}")
            if player.has_shotgun:
                if player.current_weapon == "shotgun":
                    print(f"  2. {Fore.GREEN}[В РУКАХ] Дробовик{Style.RESET_ALL} (Урон: 20, по площади)")
                else:
                    print(f"  2. {Fore.WHITE}Дробовик{Style.RESET_ALL} (Урон: 20, по площади)")
            else:
                print(f"  2. {Fore.LIGHTBLACK_EX}Дробовик (не куплен){Style.RESET_ALL}")
            if player.has_sniper:
                if player.current_weapon == "sniper":
                    print(
                        f"  3. {Fore.CYAN}[В РУКАХ] Снайперская винтовка{Style.RESET_ALL} (дальн. 3x3, урон 50, 3 патр.)")
                else:
                    print(f"  3. {Fore.CYAN}Снайперская винтовка{Style.RESET_ALL} (дальн. 3x3, урон 50, 3 патр.)")
            print(f"{Fore.CYAN}----------------------------------------{Style.RESET_ALL}")
            print(f"{Fore.WHITE}ДЕЙСТВИЯ:{Style.RESET_ALL}")
            print(f"4. Выпить Егермейстер (+10 HP)   - БЕСПЛАТНО (У вас: {player.potions})")
            print(f"5. Выпить Самогон (+50 HP)       - БЕСПЛАТНО (У вас: {player.samogon})")
            print(f"6. Купить Активированный уголь   - {Fore.YELLOW}6 рублей{Style.RESET_ALL} (Снять опьянение)")
            if player.has_torch:
                if player.left_hand == "torch":
                    print(f"7. {Fore.YELLOW}[В ЛЕВОЙ РУКЕ] Факел{Style.RESET_ALL} (Убрать в сумку)")
                else:
                    print(f"7. {Fore.YELLOW}Факел{Style.RESET_ALL} (Взять в левую руку)")
            print(f"{Fore.RED}0. Ввести пароль на Оружие Разработчика{Style.RESET_ALL}")
            if player.has_dev_weapon: print(f"{Fore.MAGENTA}9. [DEV] Читерское меню (выдать предметы){Style.RESET_ALL}")
            print(f"{Fore.CYAN}----------------------------------------{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Нажмите цифру, Q или I для выхода.{Style.RESET_ALL}")
            if msg: print(f"\n{msg}"); msg = ""
            print(f"{Fore.CYAN}========================================{Style.RESET_ALL}")
            sys.stdout.flush();
            need_redraw = False
        key = get_key()
        if not key: time.sleep(0.05); continue
        if key in ('i', 'q', 'escape'): clear_input_buffer(); time.sleep(0.1); return action_taken
        if key == '1':
            need_redraw = True
            if player.has_pistol:
                if player.current_weapon != "pistol":
                    player.current_weapon = "pistol"; msg = f"{Fore.GREEN}Вы взяли пистолет.{Style.RESET_ALL}"
                else:
                    msg = f"{Fore.YELLOW}У вас уже в руках пистолет.{Style.RESET_ALL}"
            else:
                msg = f"{Fore.RED}У вас нет пистолета!{Style.RESET_ALL}"
        elif key == '2':
            need_redraw = True
            if player.has_shotgun:
                if player.current_weapon != "shotgun":
                    player.current_weapon = "shotgun"; msg = f"{Fore.GREEN}Вы взяли дробовик.{Style.RESET_ALL}"
                else:
                    msg = f"{Fore.YELLOW}У вас уже в руках дробовик.{Style.RESET_ALL}"
            else:
                msg = f"{Fore.RED}У вас нет дробовика!{Style.RESET_ALL}"
        elif key == '3':
            need_redraw = True
            if player.has_sniper:
                if player.current_weapon != "sniper":
                    player.current_weapon = "sniper"; msg = f"{Fore.CYAN}Вы взяли снайперскую винтовку!{Style.RESET_ALL}"
                else:
                    msg = f"{Fore.YELLOW}У вас уже в руках снайперка.{Style.RESET_ALL}"
            else:
                msg = f"{Fore.RED}У вас нет снайперки!{Style.RESET_ALL}"
        elif key == '4':
            need_redraw = True
            if player.potions > 0 or player.god_mode:
                if player.hp >= player.max_hp:
                    msg = f"{Fore.YELLOW}У вас полное здоровье!{Style.RESET_ALL}"
                else:
                    if not player.god_mode: player.potions -= 1
                    player.hp = min(player.max_hp, player.hp + 10);
                    player.stats_potions_used += 1;
                    action_taken = True
                    msg = f"{Fore.GREEN}Вы выпили Егермейстер! +10 HP{Style.RESET_ALL}"
            else:
                msg = f"{Fore.RED}У вас нет Егермейстера!{Style.RESET_ALL}"
        elif key == '5':
            need_redraw = True
            if player.samogon > 0:
                if player.hp >= player.max_hp:
                    msg = f"{Fore.YELLOW}У вас полное здоровье!{Style.RESET_ALL}"
                else:
                    player.samogon -= 1;
                    player.hp = min(player.max_hp, player.hp + 50);
                    action_taken = True
                    msg = f"{Fore.YELLOW}Вы выпили Самогон! +50 HP. Дед: \"{random.choice(SAMOGON_USE_PHRASES)}\"{Style.RESET_ALL}"
                    player.unlock_achievement("Алкоголик со стажем", [])
            else:
                msg = f"{Fore.RED}У вас нет Самогона!{Style.RESET_ALL}"
        elif key == '6':
            need_redraw = True
            if player.coins >= 6 or player.god_mode:
                if not player.god_mode: player.coins -= 6
                player.drunk_stacks = 0;
                action_taken = True
                msg = f"{Fore.CYAN}Вы приняли активированный уголь! Опьянение снято. Дед: \"{random.choice(SOBER_PHRASES)}\"{Style.RESET_ALL}"
            else:
                msg = f"{Fore.RED}Недостаточно рублей! (Нужно 6){Style.RESET_ALL}"
        elif key == '7':
            need_redraw = True
            if player.has_torch:
                if player.left_hand == "torch":
                    player.left_hand = "empty"; msg = f"{Fore.YELLOW}Вы убрали факел в сумку. Обзор уменьшился.{Style.RESET_ALL}"
                else:
                    player.left_hand = "torch"; msg = f"{Fore.YELLOW}Вы взяли факел в левую руку! Обзор увеличен.{Style.RESET_ALL}"
            else:
                msg = f"{Fore.RED}У вас нет факела!{Style.RESET_ALL}"
        elif key == '0':
            need_redraw = True
            if player.has_dev_weapon:
                msg = f"{Fore.YELLOW}У вас уже есть оружие разработчика.{Style.RESET_ALL}"
            else:
                clear_screen();
                print(f"{Fore.RED}ВНИМАНИЕ! ТРЕБУЕТСЯ ПАРОЛЬ РАЗРАБОТЧИКА!{Style.RESET_ALL}")
                password = input(f"{Fore.YELLOW}Введите пароль: {Style.RESET_ALL}").strip()
                if password == "148867":
                    player.has_dev_weapon = True;
                    player.god_mode = True;
                    player.current_weapon = "dev"
                    player.used_cheats = True;
                    action_taken = True
                    msg = f"{Fore.MAGENTA}ДОСТУП РАЗРЕШЕН! DEV BLASTER ДОБАВЛЕН. РЕСУРСЫ БЕСКОНЕЧНЫ!{Style.RESET_ALL}"
                else:
                    msg = f"{Fore.RED}ДОСТУП ЗАПРЕЩЕН. ПАРОЛЬ НЕВЕРНЫЙ.{Style.RESET_ALL}"
        elif key == '9' and player.has_dev_weapon:
            need_redraw = True;
            clear_input_buffer();
            time.sleep(0.1)
            cheat_redraw = True;
            cheat_msg = "";
            cheat_sel = 0
            cheat_items = [
                ("Пистолет", "weapon_pistol"), ("Дробовик", "weapon_shotgun"),
                ("Снайперская винтовка", "weapon_sniper"),
                ("DEV BLASTER", "weapon_dev"), ("Собрать все ключи на уровне", "collect_keys"),
                ("Егермейстер x5", "item_potion"), ("Самогон x5", "item_samogon"),
                ("Патроны x50", "item_ammo"), ("Рубли x100", "item_coins"), ("Ключи x10", "item_keys"),
                ("Подсказка x1", "item_hint"), ("Записка", "item_note"), ("Факел", "item_torch"),
                ("+50 макс HP", "stat_hp"), ("Выйти в инвентарь", "exit")
            ]
            while True:
                if cheat_redraw:
                    clear_screen()
                    print(f"{Fore.MAGENTA}========================================{Style.RESET_ALL}")
                    print(f"{Fore.MAGENTA}      [DEV] ЧИТЕРСКОЕ МЕНЮ ДЕДА        {Style.RESET_ALL}")
                    print(f"{Fore.MAGENTA}========================================{Style.RESET_ALL}")
                    for i, (name, _) in enumerate(cheat_items):
                        prefix = f"{Fore.CYAN}> {i + 1}. " if i == cheat_sel else f"  {i + 1}. "
                        color = Fore.WHITE if i != len(cheat_items) - 1 else Fore.YELLOW
                        print(f"{prefix}{color}{name}{Style.RESET_ALL}")
                    print(f"{Fore.MAGENTA}========================================{Style.RESET_ALL}")
                    print(f"{Fore.YELLOW}W/S - выбор | ENTER - выдать | Q - назад{Style.RESET_ALL}")
                    if cheat_msg: print(f"\n{cheat_msg}"); cheat_msg = ""
                    sys.stdout.flush();
                    cheat_redraw = False
                ckey = get_key()
                if not ckey: time.sleep(0.05); continue
                if ckey in ('w', 'ц'):
                    cheat_sel = (cheat_sel - 1) % len(cheat_items); cheat_redraw = True
                elif ckey in ('s', 'ы'):
                    cheat_sel = (cheat_sel + 1) % len(cheat_items); cheat_redraw = True
                elif ckey in ('q', 'escape', 'й'):
                    break
                elif ckey == 'enter':
                    cheat_redraw = True;
                    action = cheat_items[cheat_sel][1]
                    if action == "exit":
                        break
                    elif action == "weapon_pistol":
                        player.has_pistol = True; player.current_weapon = "pistol"; cheat_msg = f"{Fore.GREEN}Выдан Пистолет (в руки).{Style.RESET_ALL}"
                    elif action == "weapon_shotgun":
                        player.has_shotgun = True; player.current_weapon = "shotgun"; cheat_msg = f"{Fore.GREEN}Выдан Дробовик!{Style.RESET_ALL}"
                    elif action == "weapon_sniper":
                        player.has_sniper = True; player.current_weapon = "sniper"; cheat_msg = f"{Fore.CYAN}Выдана Снайперская винтовка!{Style.RESET_ALL}"
                    elif action == "weapon_dev":
                        player.has_dev_weapon = True; player.god_mode = True; player.current_weapon = "dev"; cheat_msg = f"{Fore.MAGENTA}Выдан DEV BLASTER! Ресурсы бесконечны.{Style.RESET_ALL}"
                    elif action == "collect_keys":
                        keys_collected = 0
                        for r in range(len(maze)):
                            for c in range(len(maze[r])):
                                if maze[r][c] == ITEM_KEY: maze[r][c] = EMPTY; keys_collected += 1
                        if keys_collected > 0:
                            player.keys += keys_collected; cheat_msg = f"{Fore.CYAN}Вы успешно телепортировали к себе {keys_collected} ключ(ей)!{Style.RESET_ALL}"
                        else:
                            cheat_msg = f"{Fore.YELLOW}На этом уровне больше нет ключей.{Style.RESET_ALL}"
                    elif action == "item_potion":
                        player.potions += 5; cheat_msg = f"{Fore.GREEN}Выдано 5 Егермейстеров.{Style.RESET_ALL}"
                    elif action == "item_samogon":
                        player.samogon += 5; cheat_msg = f"{Fore.YELLOW}Выдано 5 бутылок Самогона.{Style.RESET_ALL}"
                    elif action == "item_ammo":
                        player.ammo += 50; cheat_msg = f"{Fore.WHITE}Выдано 50 патронов.{Style.RESET_ALL}"
                    elif action == "item_coins":
                        player.coins += 100; cheat_msg = f"{Fore.YELLOW}Выдано 100 рублей.{Style.RESET_ALL}"
                    elif action == "item_keys":
                        player.keys += 10; cheat_msg = f"{Fore.CYAN}Выдано 10 ключей.{Style.RESET_ALL}"
                    elif action == "item_hint":
                        player.hints += 1; cheat_msg = f"{Fore.CYAN}Выдана 1 подсказка.{Style.RESET_ALL}"
                    elif action == "item_note":
                        player.has_note = True; cheat_msg = f"{Fore.LIGHTYELLOW_EX}Записка добавлена в инвентарь.{Style.RESET_ALL}"
                    elif action == "item_torch":
                        player.has_torch = True; cheat_msg = f"{Fore.YELLOW}Факел добавлен в инвентарь. Его можно взять в левую руку.{Style.RESET_ALL}"
                    elif action == "stat_hp":
                        player.max_hp += 50; player.hp = player.max_hp; cheat_msg = f"{Fore.RED}+50 к макс. HP и полное лечение!{Style.RESET_ALL}"
                    if action != "weapon_pistol": player.used_cheats = True
        time.sleep(0.05)


def show_final_stats(player, elapsed_time, is_victory):
    clear_screen()
    if is_victory:
        print(f"{Fore.GREEN}========================================{Style.RESET_ALL}")
        print(f"{Fore.GREEN}   ПОЗДРАВЛЯЕМ! ВЫ УБИЛИ КОРОЛЕВУ И ПРОШЛИ ИГРУ!{Style.RESET_ALL}")
        print(f"{Fore.GREEN}========================================{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}========================================{Style.RESET_ALL}")
        print(f"{Fore.RED}            ВЫ ПОГИБЛИ...{Style.RESET_ALL}")
        print(f"{Fore.RED}========================================{Style.RESET_ALL}")
        print(f"Достигнут уровень: {player.level}")
        input(f"\n{Fore.CYAN}Нажмите Enter, чтобы выйти...{Style.RESET_ALL}");
        show_cursor();
        sys.exit()
    print(f"\n{Fore.YELLOW}--- ИТОГОВАЯ СТАТИСТИКА ---{Style.RESET_ALL}")
    print(
        f"{Fore.WHITE}Время прохождения: {Style.RESET_ALL}{int(elapsed_time)} сек ({round(elapsed_time / 60, 1)} мин)")
    print(f"{Fore.RED}Убито телифонов:  {Style.RESET_ALL}{player.stats_kills}")
    print(f"{Fore.WHITE}Выстрелов сделано:{Style.RESET_ALL} {player.stats_shots_fired}")
    print(f"{Fore.RED}Промахов:         {Style.RESET_ALL}{player.stats_misses}")
    print(f"{Fore.GREEN}Егермейстера выпито:{Style.RESET_ALL}{player.stats_potions_used}")
    print(f"{Fore.RED}Получено урона:   {Style.RESET_ALL}{player.stats_damage_taken}")
    if player.used_cheats: print(f"{Fore.MAGENTA}Использованы читы: ДА{Style.RESET_ALL}")
    if player.achievements:
        print(f"\n{Fore.YELLOW}--- ДОСТИЖЕНИЯ ЗА ЗАБЕГ ---{Style.RESET_ALL}")
        for ach in player.achievements: print(f"🏆 {Fore.MAGENTA}{ach}{Style.RESET_ALL}")
    print()
    name = input(f"{Fore.CYAN}Введите ваше имя для таблицы рекордов: {Style.RESET_ALL}")
    if not name.strip(): name = "Безымянный Дед"
    save_record(name, elapsed_time, is_victory, player)
    print(f"\n{Fore.GREEN}Результат сохранен в таблицу рекордов!{Style.RESET_ALL}");
    time.sleep(1);
    show_records();
    sys.exit()


def casino_menu(player, active_messages):
    clear_input_buffer();
    time.sleep(0.2);
    need_redraw = True;
    msg = "";
    selected_option = 0
    while True:
        if need_redraw:
            clear_screen()
            print(f"{Fore.GREEN}========================================{Style.RESET_ALL}")
            print(f"{Fore.GREEN}         ИГРОВОЙ АВТОМАТ КАЗИНО         {Style.RESET_ALL}")
            print(f"{Fore.GREEN}========================================{Style.RESET_ALL}")
            print(f"Ваши рубли: {Fore.YELLOW}{player.coins}₽{Style.RESET_ALL}")
            print(f"{Fore.GREEN}----------------------------------------{Style.RESET_ALL}")
            options = [("Играть честно (1 монета)", 1), ("Попробовать обмануть автомат (1 монета)", 2), ("Выйти", 0)]
            for i, (name, _) in enumerate(options):
                prefix = f"{Fore.CYAN}> {i + 1}. " if i == selected_option else f"  {i + 1}. "
                print(f"{prefix}{Fore.WHITE}{name}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}========================================{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}W/S - выбор | ENTER - подтвердить{Style.RESET_ALL}")
            if msg: print(f"\n{msg}"); msg = ""
            sys.stdout.flush();
            need_redraw = False
        key = get_key()
        if not key: time.sleep(0.05); continue
        if key in ('w', 'ц'):
            selected_option = (selected_option - 1) % 3; need_redraw = True
        elif key in ('s', 'ы'):
            selected_option = (selected_option + 1) % 3; need_redraw = True
        elif key in ('q', 'escape', 'й'):
            return False
        elif key == 'enter':
            if selected_option == 2: return False
            if player.coins < 1: msg = f"{Fore.RED}У вас нет рублей!{Style.RESET_ALL}"; need_redraw = True; continue
            if selected_option == 0:
                player.coins -= 1;
                roll = random.random()
                if roll < 0.30:
                    player.casino_wins += 1;
                    msg = f"{Fore.GREEN}Вы выиграли! Автомат выдает вам приз...{Style.RESET_ALL}"
                    prize = random.choice(["potion", "ammo", "coins"]);
                    amount = random.randint(1, 5)
                    if prize == "potion":
                        player.potions += amount; msg += f"\n{Fore.GREEN}Получено {amount} Егермейстеров!{Style.RESET_ALL}"
                    elif prize == "ammo":
                        player.ammo += amount; msg += f"\n{Fore.WHITE}Получено {amount} патронов!{Style.RESET_ALL}"
                    else:
                        player.coins += amount; msg += f"\n{Fore.YELLOW}Получено {amount} рублей!{Style.RESET_ALL}"
                else:
                    player.casino_losses += 1
                    if player.casino_losses >= 5: player.unlock_achievement("Крупье-неудачник", active_messages)
                    msg = f"{Fore.RED}Вы проиграли... Монета пропала.{Style.RESET_ALL}"
                need_redraw = True;
                continue
            elif selected_option == 1:
                player.coins -= 1;
                roll = random.random()
                if roll < 0.30:
                    player.casino_wins += 1;
                    msg = f"{Fore.GREEN}Обман удался! Автомат не заметил подвоха...{Style.RESET_ALL}"
                    prize = random.choice(["potion", "ammo", "coins"]);
                    amount = random.randint(1, 5)
                    if prize == "potion":
                        player.potions += amount; msg += f"\n{Fore.GREEN}Получено {amount} Егермейстеров!{Style.RESET_ALL}"
                    elif prize == "ammo":
                        player.ammo += amount; msg += f"\n{Fore.WHITE}Получено {amount} патронов!{Style.RESET_ALL}"
                    else:
                        player.coins += amount; msg += f"\n{Fore.YELLOW}Получено {amount} рублей!{Style.RESET_ALL}"
                    if random.random() < 0.05:
                        player.has_shotgun = True;
                        player.current_weapon = "shotgun";
                        msg += f"\n{Fore.CYAN}ДЖЕКПОТ! Вам выпал ДРОБОВИК!{Style.RESET_ALL}"
                        player.unlock_achievement("Джекпот", active_messages)
                else:
                    player.casino_losses += 1
                    if player.casino_losses >= 5: player.unlock_achievement("Крупье-неудачник", active_messages)
                    msg = f"{Fore.RED}АВТОМАТ ЗАМЕТИЛ ОБМАН! ОН ЗЛИТСЯ И ОЖИВАЕТ!{Style.RESET_ALL}";
                    time.sleep(2);
                    return True
                need_redraw = True;
                continue


def main():
    hide_cursor()
    show_intro()
    show_records()
    tutorial_passed, tut_player = run_tutorial()
    size_w = 11;
    size_h = 11;
    num_potions = 4;
    num_ammo = 4;
    num_doors = 2
    player = tut_player
    player.level = 1;
    player.x, player.y = 1, 1
    num_enemies = 2;
    num_mutants = 0;
    boss = None;
    vending_boss = None;
    casino_boss = None
    num_chests = 0;
    lights_on = True;
    return_point = None
    saved_casino_state = None
    maze, start_pos, enemies, boss = generate_maze(size_w, size_h, num_potions, num_ammo, 1, num_enemies, num_mutants,
                                                   num_doors, random.randint(3, 5), num_chests)
    player.x, player.y = start_pos
    active_messages = []
    start_time = time.time();
    total_elapsed = 0
    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [msg[0] for msg in active_messages],
              total_elapsed, lights_on)
    move_delay = 0.15;
    last_move_time = time.time()

    level_states[1] = {'maze': maze, 'enemies': enemies, 'boss': boss, 'vending_boss': vending_boss,
                       'casino_boss': casino_boss, 'lights_on': lights_on, 'pos': (player.x, player.y)}

    while True:
        if player.hp <= 0:
            show_cursor();
            total_elapsed = time.time() - start_time
            show_final_stats(player, total_elapsed, is_victory=False)
        current_time = time.time();
        total_elapsed = current_time - start_time
        if player.blind_timer > 0 and current_time > player.blind_timer:
            player.blind_timer = 0
            active_messages.append((f"{Fore.GREEN}Зрение вернулось! (Радиус обзора восстановлен).{Style.RESET_ALL}",
                                    time.time() + MESSAGE_DELAY))
        if player.hint_timer > 0 and current_time > player.hint_timer:
            player.hint_timer = 0;
            player.hint_target = None
            active_messages.append(
                (f"{Fore.CYAN}Действие подсказки закончилось.{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
        active_messages = [m for m in active_messages if m[1] > current_time]
        key = get_key()
        if key:
            if key == 'q':
                active_messages.append((f"{Fore.RED}Выход через Q отключен. Играй до конца!{Style.RESET_ALL}",
                                        time.time() + MESSAGE_DELAY))
                active_messages = active_messages[-3:]
                draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [m[0] for m in active_messages],
                          total_elapsed, lights_on)
                continue
            if key == 'p':
                if player.hints > 0:
                    min_dist = 9999;
                    target = None
                    for r in range(len(maze)):
                        for c in range(len(maze[r])):
                            if maze[r][c] == ITEM_KEY:
                                dist = abs(r - player.x) + abs(c - player.y)
                                if dist < min_dist: min_dist = dist; target = (r, c)
                    if target:
                        player.hints -= 1;
                        player.hint_timer = time.time() + 5;
                        player.hint_target = target
                        active_messages.append((
                                               f"{Fore.CYAN}Вы использовали подсказку! Ближайший ключ подсвечен на 5 секунд.{Style.RESET_ALL}",
                                               time.time() + MESSAGE_DELAY))
                    else:
                        active_messages.append((f"{Fore.YELLOW}На этом уровне больше нет ключей.{Style.RESET_ALL}",
                                                time.time() + MESSAGE_DELAY))
                else:
                    active_messages.append((f"{Fore.RED}У вас нет подсказок! Купите в автомате.{Style.RESET_ALL}",
                                            time.time() + MESSAGE_DELAY))
                active_messages = active_messages[-3:]
                draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [msg[0] for msg in active_messages],
                          total_elapsed, lights_on)
                continue
            if key == 'z':
                if not player.has_dev_weapon:
                    active_messages.append((f"{Fore.RED}ФУНКЦИЯ НЕДОСТУПНА! Нужна Пушка Админа!{Style.RESET_ALL}",
                                            time.time() + MESSAGE_DELAY))
                    active_messages = active_messages[-3:]
                    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss,
                              [msg[0] for msg in active_messages], total_elapsed, lights_on)
                    continue
                show_cursor();
                clear_screen()
                print(f"{Fore.MAGENTA}=== РЕЖИМ РАЗРАБОТЧИКА: ТЕЛЕПОРТ ==={Style.RESET_ALL}")
                print("1. Уровень 1");
                print("2. Уровень 2");
                print("3. Уровень 3");
                print("4. Уровень 4");
                print("5. Уровень 5")
                print("6. Торговый этаж");
                print("7. Уровень 6 (БОСС)");
                print("8. Казино (Секрет)");
                print("0. Отмена")
                choice = input(f"{Fore.YELLOW}Выберите уровень: {Style.RESET_ALL}").strip()

                if choice in ['1', '2', '3', '4', '5']:
                    target_level = int(choice);
                    player.level = target_level
                    if target_level == 1:
                        size_w, size_h = 11, 11; num_enemies = 2; num_mutants = 0
                    elif target_level == 2:
                        size_w, size_h = 13, 13; num_enemies = 4; num_mutants = 0
                    elif target_level == 3:
                        size_w, size_h = 17, 17; num_enemies = 9; num_mutants = 3
                    elif target_level == 4:
                        size_w, size_h = 21, 19; num_enemies = 12; num_mutants = 5
                    elif target_level == 5:
                        size_w, size_h = 25, 23; num_enemies = 15; num_mutants = 7
                    keys_for_level = 4 if target_level == 5 else target_level
                    num_chests = 2 if target_level >= 3 else 0;
                    lights_on = True

                    if target_level in level_states:
                        maze = level_states[target_level]['maze'];
                        enemies = level_states[target_level]['enemies']
                        boss = level_states[target_level]['boss'];
                        vending_boss = level_states[target_level]['vending_boss']
                        casino_boss = level_states[target_level]['casino_boss'];
                        lights_on = level_states[target_level]['lights_on']
                        player.x, player.y = level_states[target_level]['pos']
                    else:
                        maze, start_pos, enemies, boss = generate_maze(size_w, size_h, num_potions, num_ammo,
                                                                       keys_for_level, num_enemies, num_mutants,
                                                                       num_doors, random.randint(3, 5), num_chests)
                        player.x, player.y = start_pos;
                        vending_boss = None;
                        casino_boss = None

                        if target_level == 5:
                            for r in range(len(maze)):
                                for c in range(len(maze[r])):
                                    if maze[r][c] == CASINO_ENTRY: maze[r][c] = EMPTY
                            dead_ends = [(r, c) for r in range(1, size_h - 1) for c in range(1, size_w - 1) if
                                         maze[r][c] == EMPTY and is_dead_end(maze, r, c)]
                            if dead_ends:
                                casino_pos = random.choice(dead_ends)
                                maze[casino_pos[0]][casino_pos[1]] = CASINO_ENTRY

                        level_states[target_level] = {'maze': maze, 'enemies': enemies, 'boss': boss,
                                                      'vending_boss': vending_boss, 'casino_boss': casino_boss,
                                                      'lights_on': lights_on, 'pos': (player.x, player.y)}
                    active_messages.append((f"{Fore.MAGENTA}ТЕЛЕПОРТ: Вы на уровне {target_level}{Style.RESET_ALL}",
                                            time.time() + MESSAGE_DELAY))
                elif choice == '6':
                    player.level = 6;
                    size_w = 15;
                    size_h = 15
                    if 6 in level_states:
                        maze = level_states[6]['maze'];
                        enemies = level_states[6]['enemies'];
                        boss = level_states[6]['boss']
                        vending_boss = level_states[6]['vending_boss'];
                        casino_boss = level_states[6]['casino_boss'];
                        lights_on = level_states[6]['lights_on']
                        player.x, player.y = level_states[6]['pos']
                    else:
                        maze, start_pos, enemies, boss = generate_maze(size_w, size_h, 4, 4, 0, 0, 0, 0, 0, 0,
                                                                       level_type="trader")
                        player.x, player.y = start_pos;
                        vending_boss = None;
                        casino_boss = None
                        level_states[6] = {'maze': maze, 'enemies': enemies, 'boss': boss, 'vending_boss': vending_boss,
                                           'casino_boss': casino_boss, 'lights_on': lights_on,
                                           'pos': (player.x, player.y)}
                    active_messages.append(
                        (f"{Fore.MAGENTA}ТЕЛЕПОРТ: Вы на торговом этаже{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                elif choice == '7':
                    player.level = 7;
                    size_w = 21;
                    size_h = 21
                    if 7 in level_states:
                        maze = level_states[7]['maze'];
                        enemies = level_states[7]['enemies'];
                        boss = level_states[7]['boss']
                        vending_boss = level_states[7]['vending_boss'];
                        casino_boss = level_states[7]['casino_boss'];
                        lights_on = level_states[7]['lights_on']
                        player.x, player.y = level_states[7]['pos']
                    else:
                        maze, start_pos, enemies, boss = generate_maze(size_w, size_h, 10, 8, 0, 0, 0, 0, 12, 0,
                                                                       level_type="boss")
                        player.x, player.y = start_pos;
                        vending_boss = None;
                        casino_boss = None
                        level_states[7] = {'maze': maze, 'enemies': enemies, 'boss': boss, 'vending_boss': vending_boss,
                                           'casino_boss': casino_boss, 'lights_on': lights_on,
                                           'pos': (player.x, player.y)}
                    active_messages.append(
                        (f"{Fore.MAGENTA}ТЕЛЕПОРТ: Вы на арене Босса!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                elif choice == '8':
                    player.level = 8
                    if saved_casino_state is not None:
                        maze = saved_casino_state['maze'];
                        enemies = saved_casino_state['enemies'];
                        boss = saved_casino_state['boss']
                        vending_boss = saved_casino_state['vending_boss'];
                        casino_boss = saved_casino_state['casino_boss'];
                        lights_on = saved_casino_state['lights_on']
                        start_pos = (1, 1)
                        for r in range(len(maze)):
                            for c in range(len(maze[r])):
                                if maze[r][c] == CASINO_ENTRY: start_pos = (r, c); break
                        player.x, player.y = start_pos
                    else:
                        size_w, size_h = 21, 21;
                        lights_on = True
                        maze, start_pos, enemies, boss = generate_maze(size_w, size_h, 0, 0, 0, 0, 0, 0, 0, 0,
                                                                       level_type="casino")
                        player.x, player.y = start_pos;
                        vending_boss = None;
                        casino_boss = None
                        for r in range(size_h):
                            for c in range(size_w):
                                if maze[r][c] == CASINO_MACHINE: casino_boss = CasinoBoss(r, c); break
                    active_messages.append(
                        (f"{Fore.MAGENTA}ТЕЛЕПОРТ: Вы в Казино!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                active_messages = active_messages[-3:];
                hide_cursor()
                draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [msg[0] for msg in active_messages],
                          total_elapsed, lights_on)
                continue
            if key == 'e':
                interactable, pos = is_interactable_nearby(maze, player)
                if interactable == TRADER:
                    show_cursor();
                    talk_to_trader(player, active_messages);
                    hide_cursor()
                    active_messages.append(
                        (f"{Fore.MAGENTA}Вы поговорили с бомжом.{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                    active_messages = active_messages[-3:]
                    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss,
                              [msg[0] for msg in active_messages], total_elapsed, lights_on)
                    continue
                elif interactable == VENDING:
                    show_cursor();
                    new_boss = use_vending_machine(player, pos, maze, active_messages);
                    hide_cursor()
                    if new_boss:
                        vending_boss = new_boss; maze[pos[0]][pos[1]] = VENDING_ENEMY; player.unlock_achievement(
                            "Друг не враг", active_messages)
                    else:
                        active_messages.append(
                            (f"{Fore.BLUE}Вы использовали автомат.{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                    active_messages = active_messages[-3:]
                    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss,
                              [msg[0] for msg in active_messages], total_elapsed, lights_on)
                    continue
                elif interactable == CASINO_MACHINE:
                    if not lights_on:
                        active_messages.append((f"{Fore.RED}Автомат не работает. Нет света!{Style.RESET_ALL}",
                                                time.time() + MESSAGE_DELAY))
                    else:
                        show_cursor();
                        triggered_boss = casino_menu(player, active_messages);
                        hide_cursor()
                        if triggered_boss:
                            if casino_boss:
                                casino_boss.hp = 5000; casino_boss.x, casino_boss.y = pos; casino_boss.is_angry = True
                            else:
                                casino_boss = CasinoBoss(pos[0], pos[1]); casino_boss.is_angry = True
                            maze[pos[0]][pos[1]] = EMPTY
                            active_messages.append((f"{Fore.RED}АВТОМАТ ОЖИЛ! БЕГИ ИЛИ СРАЖАЙСЯ!{Style.RESET_ALL}",
                                                    time.time() + MESSAGE_DELAY))
                        else:
                            active_messages.append(
                                (f"{Fore.GREEN}Вы отошли от автомата.{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                    active_messages = active_messages[-3:]
                    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss,
                              [msg[0] for msg in active_messages], total_elapsed, lights_on)
                    continue
                elif interactable == CASINO_ENTRY:
                    if player.level == 5:
                        # ВХОД В КАЗИНО С 5 УРОВНЯ
                        level_states[5] = {'maze': maze, 'enemies': enemies, 'boss': boss, 'vending_boss': vending_boss,
                                           'casino_boss': casino_boss, 'lights_on': lights_on,
                                           'pos': (player.x, player.y)}
                        player.level = 8

                        if saved_casino_state is not None:
                            maze = saved_casino_state['maze'];
                            enemies = saved_casino_state['enemies'];
                            boss = saved_casino_state['boss']
                            vending_boss = saved_casino_state['vending_boss'];
                            casino_boss = saved_casino_state['casino_boss'];
                            lights_on = saved_casino_state['lights_on']
                            start_pos = (1, 1)
                            for r in range(len(maze)):
                                for c in range(len(maze[r])):
                                    if maze[r][c] == CASINO_ENTRY: start_pos = (r, c); break
                            player.x, player.y = start_pos
                            active_messages.append(
                                (f"{Fore.GREEN}Вы вернулись в казино.{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                        else:
                            size_w, size_h = 21, 21;
                            lights_on = True
                            maze, start_pos, enemies, boss = generate_maze(size_w, size_h, 0, 0, 0, 0, 0, 0, 0, 0,
                                                                           level_type="casino")
                            player.x, player.y = start_pos;
                            vending_boss = None;
                            casino_boss = None
                            for r in range(size_h):
                                for c in range(size_w):
                                    if maze[r][c] == CASINO_MACHINE: casino_boss = CasinoBoss(r, c); break

                            active_messages.append((
                                                   f"{Fore.MAGENTA}Дед: \"Хуя тут темно... Интересно, можно ли тут свет включить? Вроде выключатель был.\"{Style.RESET_ALL}",
                                                   time.time() + MESSAGE_DELAY + 2))
                            active_messages.append((
                                                   f"{Fore.CYAN}Дед: \"А этот автомат... Если свет вырубить, может, он обесточится? Или наоборот, жахнет током.\"{Style.RESET_ALL}",
                                                   time.time() + MESSAGE_DELAY + 4))

                        active_messages = active_messages[-4:]
                        draw_maze(maze, player, enemies, boss, vending_boss, casino_boss,
                                  [m[0] for m in active_messages], total_elapsed, lights_on)
                        continue
                    elif player.level == 8:
                        # ВЫХОД ИЗ КАЗИНО НА 5 УРОВЕНЬ
                        saved_casino_state = {'maze': maze, 'enemies': enemies, 'boss': boss,
                                              'vending_boss': vending_boss, 'casino_boss': casino_boss,
                                              'lights_on': lights_on}
                        player.level = 5
                        if 5 in level_states:
                            maze = level_states[5]['maze'];
                            enemies = level_states[5]['enemies']
                            boss = level_states[5]['boss'];
                            vending_boss = level_states[5]['vending_boss']
                            casino_boss = level_states[5]['casino_boss'];
                            lights_on = level_states[5]['lights_on']
                            player.x, player.y = level_states[5]['pos']
                            active_messages.append((f"{Fore.MAGENTA}Вы вернулись на 5 уровень.{Style.RESET_ALL}",
                                                    time.time() + MESSAGE_DELAY))
                        else:
                            player.level = 5;
                            size_w, size_h = 25, 23
                            maze, start_pos, enemies, boss = generate_maze(size_w, size_h, num_potions, num_ammo, 4, 15,
                                                                           7, num_doors, random.randint(3, 5), 2)
                            casino_pos = start_pos
                            for r in range(len(maze)):
                                for c in range(len(maze[r])):
                                    if maze[r][c] == CASINO_ENTRY: casino_pos = (r, c); break
                            player.x, player.y = casino_pos;
                            vending_boss = None;
                            casino_boss = None;
                            lights_on = True
                            active_messages.append(
                                (f"{Fore.MAGENTA}Вы вышли из казино.{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                        active_messages = active_messages[-3:]
                        draw_maze(maze, player, enemies, boss, vending_boss, casino_boss,
                                  [msg[0] for msg in active_messages], total_elapsed, lights_on)
                        continue
                    continue
                weapons = []
                if player.has_pistol: weapons.append("pistol")
                if player.has_shotgun: weapons.append("shotgun")
                if player.has_sniper: weapons.append("sniper")
                if player.has_dev_weapon: weapons.append("dev")
                if len(weapons) > 1:
                    current_idx = weapons.index(player.current_weapon);
                    next_idx = (current_idx + 1) % len(weapons)
                    player.current_weapon = weapons[next_idx]
                    w_name = "Пистолет" if player.current_weapon == "pistol" else (
                        "Дробовик" if player.current_weapon == "shotgun" else (
                            "Снайперку" if player.current_weapon == "sniper" else "DEV BLASTER"))
                    active_messages.append(
                        (f"{Fore.GREEN}Вы взяли {w_name}.{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                else:
                    active_messages.append(
                        (f"{Fore.YELLOW}У вас нет другого оружия!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                active_messages = active_messages[-3:]
                draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [msg[0] for msg in active_messages],
                          total_elapsed, lights_on)
                continue
            if key == 'f':
                # ТАКТИЧЕСКИЙ РЫВОК (ДЭШ) НА 3 КЛЕТКИ ВПЕРЕД
                dx, dy = 0, 0
                if last_move_dir == 'w':
                    dx = -1
                elif last_move_dir == 's':
                    dx = 1
                elif last_move_dir == 'a':
                    dy = -1
                elif last_move_dir == 'd':
                    dy = 1
                if dx == 0 and dy == 0: dx = -1  # По умолчанию вверх

                dash_x, dash_y = player.x, player.y
                for _ in range(3):
                    nx, ny = dash_x + dx, dash_y + dy
                    if 0 <= nx < len(maze) and 0 <= ny < len(maze[0]) and maze[nx][ny] != WALL and maze[nx][ny] != DOOR:
                        dash_x, dash_y = nx, ny
                    else:
                        break

                if dash_x != player.x or dash_y != player.y:
                    player.x, player.y = dash_x, dash_y
                    active_messages.append(
                        (f"{Fore.CYAN}Вы совершили тактический рывок!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                else:
                    active_messages.append(
                        (f"{Fore.RED}Некуда прыгать, стена!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))

                active_messages = active_messages[-3:]
                draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [msg[0] for msg in active_messages],
                          total_elapsed, lights_on)
                continue
            if key == 'r':
                if player.berserk_timer > 0:
                    active_messages.append(
                        (f"{Fore.YELLOW}Берсерк уже активен!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                elif player.potions >= 3 or player.samogon >= 1:
                    if player.potions >= 3:
                        player.potions -= 3
                    else:
                        player.samogon -= 1
                    player.berserk_timer = 3  # На 3 выстрела
                    active_messages.append((
                                           f"{Fore.RED}БЕРСЕРК! Вы потратили 3 Егеря (или Самогон). Следующие 3 выстрела нанесут х2 урон и не промахнутся!{Style.RESET_ALL}",
                                           time.time() + MESSAGE_DELAY))
                else:
                    active_messages.append((
                                           f"{Fore.RED}Недостаточно ресурсов для берсерка (нужно 3 Егеря или 1 Самогон)!{Style.RESET_ALL}",
                                           time.time() + MESSAGE_DELAY))
                active_messages = active_messages[-3:]
                draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [msg[0] for msg in active_messages],
                          total_elapsed, lights_on)
                continue
            if key == 'h':
                if player.potions > 0 or player.god_mode:
                    if player.hp < player.max_hp:
                        if not player.god_mode: player.potions -= 1
                        player.hp = min(player.max_hp, player.hp + 10);
                        player.stats_potions_used += 1
                        extra_msg = ""
                        if random.random() < 0.50:
                            player.drunk_stacks += 1
                            extra_msg = f"\n{Fore.MAGENTA}ОПЬЯНЕНИЕ УВЕЛИЧИЛОСЬ! (Теперь +{player.drunk_stacks}% к промаху). Дед: \"{random.choice(DRUNK_PHRASES)}\"{Style.RESET_ALL}"
                        prev_x, prev_y = player.x, player.y
                        move_enemies(maze, player, enemies, boss, vending_boss, casino_boss, lights_on)
                        collision_msg = check_collision(maze, player, enemies, boss, vending_boss, casino_boss, prev_x,
                                                        prev_y, lights_on=lights_on)
                        msg = f"{Fore.GREEN}Вы выпили Егермейстер! +10 HP. Дед: \"{random.choice(POTION_USE_PHRASES)}\"{Style.RESET_ALL}{extra_msg}"
                        if collision_msg: msg += f" {collision_msg}"
                        active_messages.append((msg, time.time() + MESSAGE_DELAY))
                    else:
                        active_messages.append(
                            (f"{Fore.YELLOW}У вас полное здоровье!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                elif player.samogon > 0:
                    if player.hp < player.max_hp:
                        player.samogon -= 1;
                        player.hp = min(player.max_hp, player.hp + 50);
                        player.stats_potions_used += 1
                        prev_x, prev_y = player.x, player.y
                        move_enemies(maze, player, enemies, boss, vending_boss, casino_boss, lights_on)
                        collision_msg = check_collision(maze, player, enemies, boss, vending_boss, casino_boss, prev_x,
                                                        prev_y, lights_on=lights_on)
                        msg = f"{Fore.YELLOW}Вы выпили Самогон! +50 HP. Дед: \"{random.choice(SAMOGON_USE_PHRASES)}\"{Style.RESET_ALL}"
                        if collision_msg: msg += f" {collision_msg}"
                        active_messages.append((msg, time.time() + MESSAGE_DELAY))
                        player.unlock_achievement("Алкоголик со стажем", active_messages)
                    else:
                        active_messages.append(
                            (f"{Fore.YELLOW}У вас полное здоровье!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                else:
                    active_messages.append((f"{Fore.RED}У вас нет ни Егермейстера, ни Самогона!{Style.RESET_ALL}",
                                            time.time() + MESSAGE_DELAY))
                active_messages = active_messages[-3:]
                draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [msg[0] for msg in active_messages],
                          total_elapsed, lights_on)
                continue
            if key == 'i':
                show_cursor();
                action_taken = open_inventory(player, enemies, maze);
                hide_cursor()
                if action_taken:
                    prev_x, prev_y = player.x, player.y
                    move_enemies(maze, player, enemies, boss, vending_boss, casino_boss, lights_on)
                    collision_msg = check_collision(maze, player, enemies, boss, vending_boss, casino_boss, prev_x,
                                                    prev_y, lights_on=lights_on)
                    if collision_msg: active_messages.append((collision_msg, time.time() + MESSAGE_DELAY))
                active_messages = active_messages[-3:]
                draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [msg[0] for msg in active_messages],
                          total_elapsed, lights_on)
                continue
            if key == 'space':
                if player.current_weapon == "none":
                    active_messages.append(
                        (f"{Fore.RED}У вас нет оружия в руках!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                    active_messages = active_messages[-3:]
                    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss,
                              [msg[0] for msg in active_messages], total_elapsed, lights_on)
                    continue
                is_shotgun = (player.current_weapon == "shotgun");
                is_sniper = (player.current_weapon == "sniper");
                is_dev = (player.current_weapon == "dev")
                if is_dev:
                    needed_ammo = 0; weapon_name = "DEV BLASTER"; attack_range = 999; miss_chance = 0.0; damage = 1000000
                elif is_sniper:
                    needed_ammo = 3; weapon_name = "Снайперка"; miss_chance = player.get_miss_chance(); damage = 50
                elif is_shotgun:
                    needed_ammo = 2; weapon_name = "Дробовик"; attack_range = 3; miss_chance = player.get_miss_chance(); damage = 20
                else:
                    needed_ammo = 1;
                    weapon_name = "Пистолет";
                    attack_range = 4 if player.pistol_range_upgraded else 3;
                    miss_chance = player.get_miss_chance();
                    damage = 25 if player.pistol_upgraded else 15

                if player.berserk_timer > 0:
                    damage *= 2
                    player.berserk_timer -= 1

                if player.ammo >= needed_ammo:
                    if not player.god_mode: player.ammo -= needed_ammo
                    player.stats_shots_fired += 1
                    is_crit = False
                    if player.current_weapon == "pistol" and random.random() < 0.20: damage *= 2; is_crit = True
                    enemies_in_range = []
                    for e in enemies:
                        if is_sniper:
                            if abs(e.x - player.x) <= 2 and abs(e.y - player.y) <= 2:
                                if has_line_of_sight(maze, player.x, player.y, e.x, e.y): enemies_in_range.append(e)
                        elif is_dev:
                            enemies_in_range.append(e)
                        else:
                            dist = abs(e.x - player.x) + abs(e.y - player.y)
                            if dist <= attack_range and has_line_of_sight(maze, player.x, player.y, e.x,
                                                                          e.y): enemies_in_range.append(e)
                    doors_in_range = []
                    for r in range(len(maze)):
                        for c in range(len(maze[r])):
                            if maze[r][c] == DOOR:
                                if is_sniper:
                                    if abs(r - player.x) <= 2 and abs(c - player.y) <= 2:
                                        if has_line_of_sight(maze, player.x, player.y, r, c): doors_in_range.append(
                                            (r, c))
                                elif is_dev:
                                    doors_in_range.append((r, c))
                                else:
                                    dist = abs(r - player.x) + abs(c - player.y)
                                    if dist <= attack_range and has_line_of_sight(maze, player.x, player.y, r,
                                                                                  c): doors_in_range.append((r, c))
                    boss_in_range = False
                    if boss:
                        if is_sniper:
                            if abs(boss.x - player.x) <= 2 and abs(boss.y - player.y) <= 2:
                                if has_line_of_sight(maze, player.x, player.y, boss.x, boss.y): boss_in_range = True
                        elif is_dev:
                            boss_in_range = True
                        else:
                            if abs(boss.x - player.x) + abs(boss.y - player.y) <= attack_range and has_line_of_sight(
                                maze, player.x, player.y, boss.x, boss.y): boss_in_range = True
                    vboss_in_range = False
                    if vending_boss:
                        if is_sniper:
                            if abs(vending_boss.x - player.x) <= 2 and abs(vending_boss.y - player.y) <= 2:
                                if has_line_of_sight(maze, player.x, player.y, vending_boss.x,
                                                     vending_boss.y): vboss_in_range = True
                        elif is_dev:
                            vboss_in_range = True
                        else:
                            if abs(vending_boss.x - player.x) + abs(
                                vending_boss.y - player.y) <= attack_range and has_line_of_sight(maze, player.x,
                                                                                                 player.y,
                                                                                                 vending_boss.x,
                                                                                                 vending_boss.y): vboss_in_range = True
                    cboss_in_range = False
                    if casino_boss and lights_on and casino_boss.is_angry:
                        if is_sniper:
                            if abs(casino_boss.x - player.x) <= 2 and abs(casino_boss.y - player.y) <= 2:
                                if has_line_of_sight(maze, player.x, player.y, casino_boss.x,
                                                     casino_boss.y): cboss_in_range = True
                        elif is_dev:
                            cboss_in_range = True
                        else:
                            if abs(casino_boss.x - player.x) + abs(
                                casino_boss.y - player.y) <= attack_range and has_line_of_sight(maze, player.x,
                                                                                                player.y, casino_boss.x,
                                                                                                casino_boss.y): cboss_in_range = True
                    msg = ""
                    if random.random() < miss_chance:
                        player.stats_misses += 1
                        if enemies_in_range or doors_in_range or boss_in_range or vboss_in_range or cboss_in_range:
                            msg = f"{Fore.RED}ПРОМАХ! {weapon_name} дал осечку. Дед: \"{random.choice(MISS_PHRASES)}\" (Патронов: {player.ammo}){Style.RESET_ALL}"
                        else:
                            msg = f"{Fore.RED}ПРОМАХ! Выстрел {weapon_name} в пустоту. Дед: \"{random.choice(MISS_PHRASES)}\" (Патронов: {player.ammo}){Style.RESET_ALL}"
                    else:
                        msg_parts = []
                        if is_crit: msg_parts.append(f"{Fore.YELLOW}КРИТ!{Style.RESET_ALL}")
                        if boss_in_range:
                            boss.hp -= damage
                            if boss.hp <= 0:
                                player.stats_kills += 1;
                                player.unlock_achievement("В яблочко", active_messages)
                                show_cursor();
                                total_elapsed = time.time() - start_time;
                                show_final_stats(player, total_elapsed, is_victory=True)
                            else:
                                msg_parts.append(
                                    f"{Fore.RED}Вы попали в БОССА на {damage} урона! (Осталось {boss.hp} HP){Style.RESET_ALL}")
                        if vboss_in_range:
                            vending_boss.hp -= damage
                            if vending_boss.hp <= 0:
                                player.stats_kills += 1; vending_boss = None; msg_parts.append(
                                    f"{Fore.GREEN}Вы уничтожили ЗЛОГО АВТОМАТА!{Style.RESET_ALL}")
                            else:
                                msg_parts.append(
                                    f"{Fore.RED}Вы попали в ЗЛОГО АВТОМАТА на {damage} урона! (Осталось {vending_boss.hp} HP){Style.RESET_ALL}")
                        if cboss_in_range:
                            casino_boss.hp -= damage
                            if casino_boss.hp <= 0:
                                player.stats_kills += 1;
                                casino_boss = None;
                                msg_parts.append(f"{Fore.GREEN}Вы уничтожили АВТОМАТ КАЗИНО!{Style.RESET_ALL}")
                                if player.used_cheats:
                                    player.unlock_achievement("Читер проклятый", active_messages)
                                else:
                                    player.unlock_achievement("Казино всегда в плюсе", active_messages)
                            else:
                                msg_parts.append(
                                    f"{Fore.RED}Вы попали в АВТОМАТ КАЗИНО на {damage} урона! (Осталось {casino_boss.hp} HP){Style.RESET_ALL}")
                        if enemies_in_range:
                            for e in list(enemies_in_range):
                                e.hp -= damage
                                if is_shotgun:
                                    for other in enemies:
                                        if other != e and abs(other.x - e.x) <= 1 and abs(other.y - e.y) <= 1:
                                            other.hp -= damage
                                            if other.hp <= 0: enemies.remove(other); player.stats_kills += 1
                                if e.hp <= 0:
                                    enemies.remove(e);
                                    player.stats_kills += 1
                                    if player.stats_kills >= 10: player.unlock_achievement("Дедушка-Рэмбо",
                                                                                           active_messages)
                                    if e.is_mutant:
                                        msg_parts.append(
                                            f"{Fore.GREEN}Мутант уничтожен ({weapon_name})!{Style.RESET_ALL}")
                                    else:
                                        msg_parts.append(
                                            f"{Fore.GREEN}Враг уничтожен ({weapon_name})!{Style.RESET_ALL}")
                            msg_parts.append(f"{Fore.MAGENTA}Дед: \"{random.choice(KILL_PHRASES)}\"{Style.RESET_ALL}")
                        if doors_in_range:
                            for dr, dc in doors_in_range: maze[dr][dc] = EMPTY
                            msg_parts.append(f"{Fore.YELLOW}Дверь выбита!{Style.RESET_ALL}")
                        if msg_parts:
                            msg = " ".join(msg_parts) + f" ({player.ammo} патр.)"
                        else:
                            msg = f"{Fore.YELLOW}Пуля ушла в стену... Дед: \"{random.choice(MISS_PHRASES)}\" ({player.ammo} патр.){Style.RESET_ALL}"
                    prev_x, prev_y = player.x, player.y
                    move_enemies(maze, player, enemies, boss, vending_boss, casino_boss, lights_on)
                    collision_msg = check_collision(maze, player, enemies, boss, vending_boss, casino_boss, prev_x,
                                                    prev_y, lights_on=lights_on)
                    if collision_msg: msg += f" {collision_msg}"
                else:
                    msg = f"{Fore.RED}НЕ ХВАТАЕТ ПАТРОНОВ! (Нужно: {needed_ammo}). Дед: \"{random.choice(NO_AMMO_PHRASES)}\"{Style.RESET_ALL}"
                active_messages.append((msg, time.time() + MESSAGE_DELAY))
                active_messages = active_messages[-3:]
                draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [m[0] for m in active_messages],
                          total_elapsed, lights_on)
                continue
            dx, dy = 0, 0
            if key in ('w', 'ц'):
                dx, dy = -1, 0; last_move_dir = 'w'
            elif key in ('s', 'ы'):
                dx, dy = 1, 0; last_move_dir = 's'
            elif key in ('a', 'ф'):
                dx, dy = 0, -1; last_move_dir = 'a'
            elif key in ('d', 'в'):
                dx, dy = 0, 1; last_move_dir = 'd'
            if (dx != 0 or dy != 0) and (time.time() - last_move_time > move_delay):
                new_x, new_y = player.x + dx, player.y + dy
                cell = maze[new_x][new_y]
                if casino_boss and casino_boss.is_angry and lights_on and new_x == casino_boss.x and new_y == casino_boss.y:
                    active_messages.append(
                        (f"{Fore.RED}Туда нельзя, там автомат!{Style.RESET_ALL}", time.time() + MESSAGE_DELAY))
                    active_messages = active_messages[-3:]
                    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [m[0] for m in active_messages],
                              total_elapsed, lights_on)
                    continue
                if cell != WALL and cell != DOOR and cell != CASINO_ENTRY:
                    prev_x, prev_y = player.x, player.y
                    player.x, player.y = new_x, new_y
                    msg = ""
                    if cell == ITEM_POTION:
                        player.potions += 1; maze[new_x][
                            new_y] = EMPTY; msg = f"{Fore.GREEN}Подобран Егермейстер! Дед: \"{random.choice(POTION_PICKUP_PHRASES)}\"{Style.RESET_ALL}"
                    elif cell == ITEM_KEY:
                        player.keys += 1; maze[new_x][
                            new_y] = EMPTY; msg = f"{Fore.GREEN}Подобрано: Ключ!{Style.RESET_ALL}"; player.unlock_achievement(
                            "Первый ключ", active_messages)
                    elif cell == ITEM_AMMO:
                        found_ammo = random.randint(2, 5); player.ammo += found_ammo; maze[new_x][
                            new_y] = EMPTY; msg = f"{Fore.WHITE}Найдено: Патроны (+{found_ammo})!{Style.RESET_ALL}"
                    elif cell == ITEM_COIN:
                        found_coins = random.randint(4, 8);
                        player.coins += found_coins;
                        maze[new_x][new_y] = EMPTY
                        msg = f"{Fore.YELLOW}Подобраны Рубли (+{found_coins})! Дед: \"{random.choice(COIN_PICKUP_PHRASES)}\"{Style.RESET_ALL}"
                        if player.coins >= 50: player.unlock_achievement("Богатей", active_messages)
                    elif cell == CHEST:
                        show_cursor();
                        chest_msg, success = open_chest(player);
                        hide_cursor()
                        if success: maze[new_x][new_y] = EMPTY; draw_maze(maze, player, enemies, boss, vending_boss,
                                                                          casino_boss, [], total_elapsed, lights_on)
                        msg = chest_msg
                    elif cell == NOTE:
                        show_cursor();
                        clear_screen()
                        print(f"{Fore.LIGHTYELLOW_EX}Вы нашли какую-то светящуюся записку...{Style.RESET_ALL}")
                        print(f"{Fore.YELLOW}Текст на записке:{Style.RESET_ALL}")
                        print(f"{Fore.WHITE}\"я знаю что ты умеешь говорить\"{Style.RESET_ALL}\n")
                        print(
                            f"{Fore.MAGENTA}Дед: \"Здесь не единой души нет. Если увижу — допрошу.\"{Style.RESET_ALL}")
                        print(f"{Fore.MAGENTA}Дед: \"{random.choice(NOTE_READ_PHRASES)}\"{Style.RESET_ALL}")
                        player.has_note = True;
                        maze[new_x][new_y] = EMPTY
                        input("\nНажмите Enter, чтобы убрать записку в инвентарь...");
                        hide_cursor()
                        msg = f"{Fore.LIGHTYELLOW_EX}Записка убрана в инвентарь!{Style.RESET_ALL}"
                    elif cell == ITEM_TORCH:
                        player.has_torch = True
                        if player.left_hand == "empty":
                            player.left_hand = "torch"; msg = f"{Fore.YELLOW}Вы подобрали Факел и взяли его в левую руку! Дед: \"{random.choice(TORCH_PICKUP_PHRASES)}\"{Style.RESET_ALL}"
                        else:
                            msg = f"{Fore.YELLOW}Вы подобрали Факел (в сумку).{Style.RESET_ALL}"
                        maze[new_x][new_y] = EMPTY
                    elif cell == TRAP:
                        maze[new_x][new_y] = EMPTY
                        if player.current_weapon != "dev":
                            player.blind_timer = time.time() + 10; msg = f"{Fore.RED}ВЫ НАСТУПИЛИ НА ЛОВУШКУ! Радиус обзора снижен на 10 секунд. Дед: \"{random.choice(TRAP_PHRASES)}\"{Style.RESET_ALL}"
                        else:
                            msg = f"{Fore.YELLOW}Ловушка не подействовала из-за DEV BLASTER!{Style.RESET_ALL}"
                    elif cell == LIGHT_SWITCH:
                        lights_on = not lights_on
                        if lights_on:
                            player.light_on_count += 1
                            if player.light_on_count >= 1: player.unlock_achievement("Электрик-самоучка",
                                                                                     active_messages)
                            msg = f"{Fore.YELLOW}Вы включили свет!{Style.RESET_ALL}"
                            if casino_boss and casino_boss.hp > 0: msg += f"\n{Fore.RED}АВТОМАТ КАЗИНО СНОВА ОЖИЛ!{Style.RESET_ALL}"
                        else:
                            player.light_off_count += 1
                            if player.light_off_count >= 1: player.unlock_achievement("Свет в конце тоннеля",
                                                                                      active_messages)
                            msg = f"{Fore.RED}Вы выключили свет! В казино стало темно...{Style.RESET_ALL}"
                            if casino_boss: msg += f"\n{Fore.GREEN}АВТОМАТ КАЗИНО ОБЕСТОЧЕН!{Style.RESET_ALL}"
                    elif cell == EXIT:
                        if player.level == 6:
                            player.level = 7;
                            size_w = 21;
                            size_h = 21
                            if 7 in level_states:
                                maze = level_states[7]['maze'];
                                enemies = level_states[7]['enemies'];
                                boss = level_states[7]['boss']
                                vending_boss = level_states[7]['vending_boss'];
                                casino_boss = level_states[7]['casino_boss'];
                                lights_on = level_states[7]['lights_on']
                                player.x, player.y = level_states[7]['pos']
                            else:
                                maze, start_pos, enemies, boss = generate_maze(size_w, size_h, 10, 8, 0, 0, 0, 0, 12, 0,
                                                                               level_type="boss")
                                player.x, player.y = start_pos;
                                vending_boss = None;
                                casino_boss = None;
                                lights_on = True
                                level_states[7] = {'maze': maze, 'enemies': enemies, 'boss': boss,
                                                   'vending_boss': vending_boss, 'casino_boss': casino_boss,
                                                   'lights_on': lights_on, 'pos': (player.x, player.y)}
                            msg = f"{Fore.RED}ВНИМАНИЕ! ВЫ ВОШЛИ В ГНЕЗДО КОРОЛЕВЫ ТЕЛИФОНОВ!{Style.RESET_ALL}"
                        elif player.keys >= (4 if player.level == 5 else player.level) and player.level < 6:
                            player.level += 1;
                            player.keys = 0

                            if player.level == 6:
                                if 6 in level_states:
                                    maze = level_states[6]['maze'];
                                    enemies = level_states[6]['enemies'];
                                    boss = level_states[6]['boss']
                                    vending_boss = level_states[6]['vending_boss'];
                                    casino_boss = level_states[6]['casino_boss'];
                                    lights_on = level_states[6]['lights_on']
                                    player.x, player.y = level_states[6]['pos']
                                else:
                                    maze, start_pos, enemies, boss = generate_maze(15, 15, 0, 0, 0, 0, 0, 0, 0, 0,
                                                                                   level_type="trader")
                                    player.x, player.y = start_pos;
                                    vending_boss = None;
                                    casino_boss = None;
                                    lights_on = True
                                    level_states[6] = {'maze': maze, 'enemies': enemies, 'boss': boss,
                                                       'vending_boss': vending_boss, 'casino_boss': casino_boss,
                                                       'lights_on': lights_on, 'pos': (player.x, player.y)}
                                msg = f"{Fore.MAGENTA}ВЫ СПУСТИЛИСЬ НА ТОРГОВЫЙ ЭТАЖ.{Style.RESET_ALL}"
                            else:
                                if player.level in level_states:
                                    maze = level_states[player.level]['maze'];
                                    enemies = level_states[player.level]['enemies'];
                                    boss = level_states[player.level]['boss']
                                    vending_boss = level_states[player.level]['vending_boss'];
                                    casino_boss = level_states[player.level]['casino_boss'];
                                    lights_on = level_states[player.level]['lights_on']
                                    player.x, player.y = level_states[player.level]['pos']
                                else:
                                    if player.level == 2:
                                        size_w, size_h = 13, 13; num_enemies = 4; num_mutants = 0
                                    elif player.level == 3:
                                        size_w, size_h = 17, 17; num_enemies = 9; num_mutants = 3
                                    elif player.level == 4:
                                        size_w, size_h = 21, 19; num_enemies = 12; num_mutants = 5
                                    elif player.level == 5:
                                        size_w, size_h = 25, 23; num_enemies = 15; num_mutants = 7
                                    num_doors += 1
                                    num_chests = 2 if player.level >= 3 and player.level < 6 else 0
                                    keys_for_level = 4 if player.level == 5 else player.level
                                    lights_on = True

                                    maze, start_pos, enemies, boss = generate_maze(size_w, size_h, num_potions,
                                                                                   num_ammo, keys_for_level,
                                                                                   num_enemies, num_mutants, num_doors,
                                                                                   random.randint(3, 5), num_chests)
                                    if player.level == 5:
                                        for r in range(len(maze)):
                                            for c in range(len(maze[r])):
                                                if maze[r][c] == CASINO_ENTRY: maze[r][c] = EMPTY
                                        dead_ends = [(r, c) for r in range(1, size_h - 1) for c in range(1, size_w - 1)
                                                     if maze[r][c] == EMPTY and is_dead_end(maze, r, c)]
                                        if dead_ends:
                                            casino_pos = random.choice(dead_ends)
                                            maze[casino_pos[0]][casino_pos[1]] = CASINO_ENTRY

                                    player.x, player.y = start_pos;
                                    vending_boss = None;
                                    casino_boss = None
                                    level_states[player.level] = {'maze': maze, 'enemies': enemies, 'boss': boss,
                                                                  'vending_boss': vending_boss,
                                                                  'casino_boss': casino_boss, 'lights_on': lights_on,
                                                                  'pos': (player.x, player.y)}
                                msg = f"{Fore.GREEN}УРОВЕНЬ ПРОЙДЕН!{Style.RESET_ALL}"
                        else:
                            msg = f"{Fore.RED}Заперто! Нужно ключей: {4 if player.level == 5 else player.level}{Style.RESET_ALL}"
                    move_enemies(maze, player, enemies, boss, vending_boss, casino_boss, lights_on)
                    collision_msg = check_collision(maze, player, enemies, boss, vending_boss, casino_boss, prev_x,
                                                    prev_y, lights_on=lights_on)
                    if collision_msg: msg = collision_msg
                    last_move_time = time.time()
                    if msg: active_messages.append(
                        (msg, time.time() + MESSAGE_DELAY)); active_messages = active_messages[-3:]
                    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [m[0] for m in active_messages],
                              total_elapsed, lights_on)
                elif cell == DOOR:
                    msg = f"{Fore.YELLOW}Дверь заперта! Выстрелите (Пробел).{Style.RESET_ALL}"
                    active_messages.append((msg, time.time() + MESSAGE_DELAY));
                    active_messages = active_messages[-3:]
                    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [m[0] for m in active_messages],
                              total_elapsed, lights_on)
                elif cell == CASINO_ENTRY:
                    msg = f"{Fore.GREEN}Нажмите E, чтобы войти в казино.{Style.RESET_ALL}"
                    active_messages.append((msg, time.time() + MESSAGE_DELAY));
                    active_messages = active_messages[-3:]
                    draw_maze(maze, player, enemies, boss, vending_boss, casino_boss, [m[0] for m in active_messages],
                              total_elapsed, lights_on)
        time.sleep(0.01)


if __name__ == "__main__":
    main()