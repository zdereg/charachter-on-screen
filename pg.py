import tkinter as tk
import random
import math
import time

class SmartGrayBuddy(tk.Tk):
    """کاراکتر طوسی هوشمند — واکنش‌های موس افزایش یافته: نگاه دنبال‌کننده، حالات نزدیک شدن، فرار با کلیک راست، واکنش به حرکت سریع موس."""
    WIDTH = 140
    HEIGHT = 120
    GROUND_OFFSET = 10

    def __init__(self):
        super().__init__()
        self.title("Smart Gray Buddy")
        self.overrideredirect(True)
        self.wm_attributes("-topmost", True)
        self.wm_attributes("-transparentcolor", "white")
        self.config(bg='white')
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=self.WIDTH, height=self.HEIGHT, bg='white', highlightthickness=0)
        self.canvas.pack()

        self.screen_w = self.winfo_screenwidth()
        self.screen_h = self.winfo_screenheight()

        # موقعیت اولیه در پایین صفحه
        self.pos_x = random.randint(50, self.screen_w - self.WIDTH - 50)
        self.pos_y = self.screen_h - self.HEIGHT - self.GROUND_OFFSET

        # فیزیک
        self.vx = random.choice([-3, 3])
        self.vy = 0.0
        self.gravity = 1.2
        self.jump_strength = -12
        self.on_ground = True

        # حالت حرکت
        self.state = "walk"

        # حالت چهره
        self.mood = "normal"  # normal, happy, angry, surprised, sleepy, scared, curious, blush

        # تایمر هوش مصنوعی
        self.ai_counter = 0

        # دنبال‌ کردن موس
        self.mouse_x, self.mouse_y = self.pos_x, self.pos_y
        self.last_mouse_x, self.last_mouse_y = self.mouse_x, self.mouse_y
        self.last_mouse_time = time.time()
        self.mouse_speed = 0.0

        # برای حرکت چشمی (pupil offsets)
        self.pupil_dx = 0
        self.pupil_dy = 0
        self.max_pupil_offset = 5

        # حالت خجالتی/فرار
        self.scared_until = 0

        self.draw_buddy()
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}+{self.pos_x}+{self.pos_y}")
        self.animate()

        # رویدادها
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Double-1>", self.on_double_click)
        self.canvas.bind("<Button-3>", self.on_right_click)  # کلیک راست -> فرار / ترس
        self.bind_all("<Key>", self.on_key)
        self.bind_all("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Enter>", self.on_mouse_enter)
        self.canvas.bind("<Leave>", self.on_mouse_leave)

    def draw_buddy(self):
        self.canvas.delete("all")

        body_left, body_top = 10, 5
        body_right, body_bottom = self.WIDTH - 10, self.HEIGHT - 20

        # بدن
        self.canvas.create_oval(body_left, body_top, body_right, body_bottom,
                                fill="#A0A0A0", outline="#6E6E6E", width=2, tags="buddy")

        # چشم‌ها و حالات چهره — چشمان سفید و مردمک متحرک
        eye_y = body_top + 25
        left_eye_x1 = body_left + 25
        left_eye_x2 = body_left + 40
        right_eye_x1 = body_right - 40
        right_eye_x2 = body_right - 25

        if self.state == "idle":
            # چشم‌های خسته
            self.canvas.create_line(left_eye_x1, eye_y + 10, left_eye_x2, eye_y + 10, width=3)
            self.canvas.create_line(right_eye_x1, eye_y + 10, right_eye_x2, eye_y + 10, width=3)
        else:
            # چشم‌ها
            self.canvas.create_oval(left_eye_x1, eye_y, left_eye_x2, eye_y + 18, fill="white", outline="black")
            self.canvas.create_oval(right_eye_x1, eye_y, right_eye_x2, eye_y + 18, fill="white", outline="black")

            # مردمک‌ها — بر اساس offset (pupil_dx, pupil_dy)
            # محدود کردن مردمک داخل چشم
            pdx = max(min(self.pupil_dx, self.max_pupil_offset), -self.max_pupil_offset)
            pdy = max(min(self.pupil_dy, self.max_pupil_offset), -self.max_pupil_offset)

            # left pupil center
            lx = left_eye_x1 + 5 + pdx
            ly = eye_y + 7 + pdy
            self.canvas.create_oval(lx, ly, lx + 6, ly + 6, fill="black")

            # right pupil center
            rx = right_eye_x1 + 5 + pdx
            ry = eye_y + 7 + pdy
            self.canvas.create_oval(rx, ry, rx + 6, ry + 6, fill="black")

        # دهان بر اساس حالت چهره
        if self.mood == "happy":
            self.canvas.create_arc(self.WIDTH//2 - 20, body_bottom - 35, self.WIDTH//2 + 20, body_bottom - 10,
                                   start=180, extent=180, style='arc', width=3)
        elif self.mood == "angry":
            self.canvas.create_line(self.WIDTH//2 - 15, body_bottom - 20, self.WIDTH//2 + 15, body_bottom - 30, width=3)
        elif self.mood == "surprised":
            self.canvas.create_oval(self.WIDTH//2 - 10, body_bottom - 30, self.WIDTH//2 + 10, body_bottom - 10, outline="black", width=2)
        elif self.mood == "sleepy":
            self.canvas.create_line(self.WIDTH//2 - 15, body_bottom - 20, self.WIDTH//2 + 15, body_bottom - 20, width=3)
        elif self.mood == "scared":
            # دهان کوچک و لرزان
            self.canvas.create_line(self.WIDTH//2 - 6, body_bottom - 20, self.WIDTH//2 + 6, body_bottom - 22, width=2)
        elif self.mood == "curious":
            # لب کمی بالا برده
            self.canvas.create_arc(self.WIDTH//2 - 12, body_bottom - 28, self.WIDTH//2 + 12, body_bottom - 10,
                                   start=200, extent=140, style='arc', width=2)
        elif self.mood == "blush":
            self.canvas.create_arc(self.WIDTH//2 - 20, body_bottom - 30, self.WIDTH//2 + 20, body_bottom - 5,
                                   start=0, extent=180, style='arc', width=2)
            # گونه‌های قرمز
            self.canvas.create_oval(body_left + 18, body_bottom - 26, body_left + 28, body_bottom - 16, fill="#f6a6b0", outline="")
            self.canvas.create_oval(body_right - 28, body_bottom - 26, body_right - 18, body_bottom - 16, fill="#f6a6b0", outline="")
        else:
            self.canvas.create_arc(self.WIDTH//2 - 20, body_bottom - 30, self.WIDTH//2 + 20, body_bottom - 5,
                                   start=0, extent=180, style='arc', width=2)

        # دست‌ها
        hand_y = body_top + 50
        self.canvas.create_line(body_left + 10, hand_y, body_left - 10, hand_y + 15, width=6, capstyle='round')
        self.canvas.create_line(body_right - 10, hand_y, body_right + 10, hand_y + 15, width=6, capstyle='round')

        # پاها (حرکت ساده)
        leg_offset = -6 if self.state == "walk" and self.vx < 0 else (6 if self.state == "walk" and self.vx > 0 else (random.choice([-3, 3]) if self.state == "walk" else 0))
        self.canvas.create_rectangle(self.WIDTH//2 - 28 + leg_offset, body_bottom - 2,
                                     self.WIDTH//2 - 8 + leg_offset, body_bottom + 8, fill="#7a7a7a", outline="")
        self.canvas.create_rectangle(self.WIDTH//2 + 8 - leg_offset, body_bottom - 2,
                                     self.WIDTH//2 + 28 - leg_offset, body_bottom + 8, fill="#7a7a7a", outline="")

        # سایه
        shadow_w = 45 + (abs(self.vx) * 1)
        self.canvas.create_oval(self.WIDTH//2 - shadow_w, body_bottom + 4, self.WIDTH//2 + shadow_w, body_bottom + 18, fill="#6A6A6A", outline="")

    def apply_physics(self):
        # اگر در حالت ترس تا زمانی فعال باشد، به سرعت دور می‌شود
        now = time.time()
        if now < self.scared_until:
            # فرار سریع به راست یا چپ (برعکس موقعیت موس)
            self.pos_x += self.vx
            # محدودیت صفحه
            self.pos_x = max(0, min(self.pos_x, self.screen_w - self.WIDTH))
            return

        if self.state == "walk":
            self.pos_x += self.vx
            if self.pos_x <= 0 or self.pos_x + self.WIDTH >= self.screen_w:
                self.state = "climb"

        elif self.state == "climb":
            self.pos_y -= 5
            if self.pos_y <= 150:
                self.pos_y = 150
                self.state = "fall"

        elif self.state == "fall":
            self.vy += self.gravity
            self.pos_y += int(self.vy)
            if self.pos_y >= self.screen_h - self.HEIGHT - self.GROUND_OFFSET:
                self.pos_y = self.screen_h - self.HEIGHT - self.GROUND_OFFSET
                self.vy = 0
                self.state = "walk"
                self.vx = random.choice([-3, 3])

        elif self.state == "idle":
            self.pos_x += random.choice([-1, 0, 1])

        # دنبال کردن مکان‌نمای ماوس (نرمی به سمت موس)
        # اگر نزدیک باشد: نزدیک‌تر می‌شود یا رفتار کنجکاوانه
        center_x = self.pos_x + self.WIDTH / 2
        center_y = self.pos_y + self.HEIGHT / 2
        dx = self.mouse_x - center_x
        dy = self.mouse_y - center_y
        dist = math.hypot(dx, dy)

        if dist < 120 and random.random() < 0.6:
            # به آرامی به موس نزدیک شود
            step = 2
            if dx > 5:
                self.pos_x += step
            elif dx < -5:
                self.pos_x -= step

        # محدودیت صفحه
        self.pos_x = max(0, min(self.pos_x, self.screen_w - self.WIDTH))
        self.pos_y = max(0, min(self.pos_y, self.screen_h - self.HEIGHT - self.GROUND_OFFSET))

    def ai_behavior(self):
        self.ai_counter += 1

        if self.state == "walk" and self.ai_counter % 300 == 0:
            self.state = "idle"
            self.mood = "sleepy"

        if self.state == "idle" and self.ai_counter % 150 == 0:
            self.state = "walk"
            self.vx = random.choice([-3, 3])
            self.mood = "normal"

        if self.state == "walk" and random.random() < 0.01:
            self.vy = self.jump_strength
            self.state = "fall"

        # اگر سرعت موس بالا رفته باشد => تعجب
        if self.mouse_speed > 800:
            self.mood = "surprised"
            # کمی بپرد
            if self.state != "fall":
                self.vy = self.jump_strength / 2
                self.state = "fall"

    def animate(self):
        self.apply_physics()
        self.ai_behavior()
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}+{int(self.pos_x)}+{int(self.pos_y)}")
        self.draw_buddy()
        self.after(50, self.animate)

    # کلیک چپ — پرش / تعجب
    def on_click(self, event):
        if self.state == "walk":
            self.vy = self.jump_strength
            self.state = "fall"
            self.mood = "surprised"

    # دوبار کلیک — خواب
    def on_double_click(self, event):
        if self.state != "fall":
            self.state = "idle"
            self.mood = "sleepy"
            print("😴 کاراکتر برای لحظه‌ای خوابید!")

    # کلیک راست — ترس/فرار
    def on_right_click(self, event):
        # محاسبه موقعیت موس و تعیین جهت فرار
        mx, my = event.x_root, event.y_root
        center_x = self.pos_x + self.WIDTH / 2
        # اگر موس سمت راست است، فرار به چپ و برعکس
        if mx > center_x:
            self.vx = -12
        else:
            self.vx = 12
        self.scared_until = time.time() + 1.2  # 1.2 ثانیه فرار سریع
        self.mood = "scared"
        self.state = "walk"

    # کلیدها برای تغییر حالت چهره
    def on_key(self, event):
        if event.keysym.lower() == "h":
            self.mood = "happy"
        elif event.keysym.lower() == "a":
            self.mood = "angry"
        elif event.keysym.lower() == "s":
            self.mood = "surprised"
        elif event.keysym.lower() == "n":
            self.mood = "normal"

    # موس وارد شد
    def on_mouse_enter(self, event):
        self.mood = "curious"

    # موس خارج شد
    def on_mouse_leave(self, event):
        self.mood = "normal"
        # مردمک برمی‌گردد
        self.pupil_dx = 0
        self.pupil_dy = 0

    # دنبال کردن موس و محاسبه سرعت موس برای واکنش سریع
    def on_mouse_move(self, event):
        # موقعیت موس به صورت screen coords
        mx_root, my_root = event.x_root, event.y_root
        now = time.time()
        dt = max(1e-4, now - self.last_mouse_time)

        dx = mx_root - self.last_mouse_x
        dy = my_root - self.last_mouse_y
        dist = math.hypot(dx, dy)

        # px per second approx
        speed = dist / dt
        self.mouse_speed = speed

        # ذخیره برای محاسبه بعدی
        self.last_mouse_x, self.last_mouse_y = mx_root, my_root
        self.last_mouse_time = now

        # تعیین موضع موس نسبت به پنجره کاراکتر
        # توجه: mouse_x/mouse_y در apply_physics با مرکز کار می‌کند
        self.mouse_x = mx_root
        self.mouse_y = my_root

        # اگر خیلی سریع حرکت کرد -> تعجب
        if speed > 1000:
            self.mood = "surprised"
        elif speed > 400:
            # حرکت سریع ولی نه خیلی -> کنجکاوی/هشیاری
            self.mood = "curious"
        else:
            # براساس فاصله نسبت به مرکز حالات نزدیک‌شدن را تنظیم کن
            center_x = self.pos_x + self.WIDTH / 2
            center_y = self.pos_y + self.HEIGHT / 2
            mdx = mx_root - center_x
            mdy = my_root - center_y
            d = math.hypot(mdx, mdy)

            if d < 30:
                self.mood = "blush"
                # گاهی کوچک می‌پرد
                if random.random() < 0.08 and self.state != "fall":
                    self.vy = self.jump_strength / 1.5
                    self.state = "fall"
            elif d < 80:
                self.mood = "happy"
            elif d < 150:
                self.mood = "curious"
            else:
                # دور است
                if self.mood not in ("sleepy", "angry", "scared"):
                    self.mood = "normal"

        # مردمک‌ها را به سمت موس بچرخان (نرمال‌سازی و مقیاس)
        # محاسبه بر اساس مرکز داخلیِ چشم‌ها (نسبی به پنجره)
        center_x = self.pos_x + self.WIDTH / 2
        center_y = self.pos_y + self.HEIGHT / 2 - 6  # کمی بالاتر برای چشم‌ها
        vx = mx_root - center_x
        vy = my_root - center_y
        mag = math.hypot(vx, vy)
        if mag > 0:
            # مردمک را تا حداکثر offset جابجا کن (نرمی با lerp)
            target_dx = (vx / mag) * (self.max_pupil_offset - 1)
            target_dy = (vy / mag) * (self.max_pupil_offset - 1)
        else:
            target_dx = 0
            target_dy = 0

        # نرمی حرکت مردمک
        lerp = 0.35
        self.pupil_dx = self.pupil_dx * (1 - lerp) + target_dx * lerp
        self.pupil_dy = self.pupil_dy * (1 - lerp) + target_dy * lerp

if __name__ == '__main__':
    print("Smart Gray Buddy active — کاراکتر طوسی با واکنش‌های موس قوی‌تر.")
    app = SmartGrayBuddy()
    app.mainloop()
