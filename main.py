from kivy.app import App
from kivy.uix.widget import Widget
from kivy.properties import NumericProperty, ReferenceListProperty, ObjectProperty
from kivy.vector import Vector
from kivy.clock import Clock
from random import randint
from kivy.core.window import Window

class paddle(Widget):
    pass

class ball(Widget):
    velocity_x = NumericProperty(0)
    velocity_y = NumericProperty(0)
    velocity = ReferenceListProperty(velocity_x,velocity_y)

    def move(self):
        self.pos = Vector(*self.velocity) + self.pos

class Main_widget(Widget):
    _ball = ObjectProperty(None)
    left_paddle =  ObjectProperty(None)
    right_paddle = ObjectProperty(None)
    angle = NumericProperty(randint(-25,25))
    left_score = NumericProperty(0)
    right_score = NumericProperty(0)

    score_left = ObjectProperty(None)
    score_right = ObjectProperty(None)
    winner_label = ObjectProperty(None)

    key_pressed = set()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._keyboard = Window.request_keyboard(self._keyboard_close, self)
        self._keyboard.bind(on_key_down = self._on_key_down)
        self._keyboard.bind(on_key_up = self._on_key_up)

    def _keyboard_close(self):
        self._keyboard.unbind(on_key_down = self._on_key_down)
        self._keyboard.unbind(on_key_up = self._on_key_up)
        self._keyboard = None

    def _on_key_down(self,keyboard,keycode,text,modifiers):
        key = keycode[1]
        self.key_pressed.add(key)  
        return True

    def _on_key_up(self,keyboard,keycode):
        key = keycode[1]
        self.key_pressed.discard(key)
        return True        

    def move_paddle_left(self, dt ,up = True):
        step = 400 * dt
        if up:
            self.left_paddle.y += step
            if self.left_paddle.top > self.height:
                self.left_paddle.top = self.height

        else:
            self.left_paddle.y -= step
            if self.left_paddle.y < 0:
                self.left_paddle.y = 0

    def move_paddle_right(self, dt,up = True):
        step = 400 * dt
        if up:
            self.right_paddle.y += step
            if self.right_paddle.top > self.height:
                self.right_paddle.top = self.height

        else:
            self.right_paddle.y -= step
            if self.right_paddle.y < 0:
                self.right_paddle.y = 0

    def paddle_collisions(self):
        if self._ball.collide_widget(self.left_paddle):
            self._ball.velocity_x *= -1
        if self._ball.collide_widget(self.right_paddle):
            self._ball.velocity_x *= -1

    def serve_ball(self):
        self._ball.velocity = Vector(6.5,0).rotate(self.angle)

    def reset_ball(self):
        self._ball.center = self.center
        self._ball.velocity = [0, 0]

    def boundary(self):
        if self._ball.y <= 0:
            self._ball.y = 0
            self._ball.velocity_y *= -1

        if self._ball.top >= self.height:
            self._ball.top = self.height
            self._ball.velocity_y *= -1

        if self._ball.x <= 0:                  
            self.right_score += 1
            self.reset_ball()
            Clock.schedule_once(lambda dt: self.serve_ball(), 1.2)  
            self._check_win()
            return

        if self._ball.right >= self.width:     
            self.left_score += 1
            self.reset_ball()
            Clock.schedule_once(lambda dt: self.serve_ball(), 1.2)
            self._check_win()
            return

    def _check_win(self):
        if self.left_score >= 15:
            self.ids.winner_label.text = "Left Wins!"
            self._stop_game()
        elif self.right_score >= 15:
            self.ids.winner_label.text = "Right Wins!"
            self._stop_game()

    def _stop_game(self):
        if hasattr(self, 'update_event') and self.update_event:
            self.update_event.cancel()
            self.update_event = None    

    def update(self,dt):
        self._ball.move()
        self.boundary()
        self.paddle_collisions()

        if 'w' in self.key_pressed:
            self.move_paddle_left(dt, up=True)
        if 's' in self.key_pressed:
            self.move_paddle_left(dt, up=False)

        if 'up' in self.key_pressed:
            self.move_paddle_right(dt, up=True)
        if 'down' in self.key_pressed:
            self.move_paddle_right(dt, up=False)

    def on_touch_down(self, touch):
        self.on_touch_move(touch)
        return True

    def on_touch_move(self, touch):
        if touch.x < self.width/2:
            self.left_paddle.center_y = touch.y

            if self.left_paddle.y < 0:
                self.left_paddle.y = 0

            if self.left_paddle.top > self.height:
                self.left_paddle.top = self.height

        else:
            self.right_paddle.center_y = touch.y

            if self.right_paddle.y < 0:
                self.right_paddle.y = 0

            if self.right_paddle.top > self.height:
                self.right_paddle.top = self.height

        return True                     

class app(App):
    def build(self):
        game = Main_widget()
        game.serve_ball()
        game.update_event = Clock.schedule_interval(game.update,1.0/1000.0)
        return game
    
if __name__ == "__main__":
    app().run() 