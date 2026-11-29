from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.utils import get_color_from_hex
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.clock import Clock
from kivy.metrics import dp
import threading

from Connection_Funcs import connect_to_server, send_client_message

#_________________________________________________________________________________________________________

# region Rounded Button

#_________________________________________________________________________________________________________

class RoundedButton(Button):
    def __init__(self, bg_color=get_color_from_hex("#40404C"), press_color=None, radius=[12], **kwargs):
        super().__init__(**kwargs)
        self.bg_color_val = bg_color
        
        # Colore automatico più chiaro per il feedback di pressione
        if press_color is None:
            self.press_color_val = (
                min(bg_color[0] + 0.15, 1), 
                min(bg_color[1] + 0.15, 1), 
                min(bg_color[2] + 0.15, 1), 
                bg_color[3]
            )
        else:
            self.press_color_val = press_color
            
        self.radius_val = radius
        
        self.background_normal = ''
        self.background_down = ''
        self.background_color = (0, 0, 0, 0)
        
        with self.canvas.before:
            self.color_instruction = Color(*self.bg_color_val)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=self.radius_val)
            
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def on_press(self):
        self.color_instruction.rgba = self.press_color_val

    def on_release(self):
        self.color_instruction.rgba = self.bg_color_val

#_________________________________________________________________________________________________________

# Container

#_________________________________________________________________________________________________________

class RoundedInputContainer(BoxLayout):
    def __init__(self, bg_color=get_color_from_hex("#40404C"), radius=[12], **kwargs):
        super().__init__(**kwargs)
        self.bg_color_val = bg_color
        self.radius_val = radius
        
        with self.canvas.before:
            self.color_instruction = Color(*self.bg_color_val)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=self.radius_val)
            
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

#_________________________________________________________________________________________________________

# region Trackpad

#_________________________________________________________________________________________________________

class TrackpadArea(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.accum_dx = 0.0
        self.accum_dy = 0.0
        self.active_touch = None
        
        with self.canvas:
            Color(0.18, 0.18, 0.23, 1)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(18)])
        self.bind(pos=self.update_rect, size=self.update_rect)

        Clock.schedule_interval(self.flush_mouse_movements, 0.016)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.active_touch = touch
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if touch == self.active_touch:
            self.accum_dx += touch.dx * 2.0
            self.accum_dy += touch.dy * 2.0

    def on_touch_up(self, touch):
        if touch == self.active_touch:
            self.active_touch = None
            return True
        return super().on_touch_up(touch)

    def flush_mouse_movements(self, dt):
        try:
            if abs(self.accum_dx) > 0.1 or abs(self.accum_dy) > 0.1:
                dx = self.accum_dx
                dy = self.accum_dy
                
                self.accum_dx = 0.0
                self.accum_dy = 0.0
                
                dx_str = f"{dx:.2f}".replace(',', '.')
                dy_str = f"{-dy:.2f}".replace(',', '.')
                msg = f"MOVE:{dx_str},{dy_str}"
                send_client_message(msg)
        except Exception as e:
            print(f"Errore di invio: {e}")

#_________________________________________________________________________________________________________

# region Main window

#_________________________________________________________________________________________________________


class MainRemoteLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = [dp(12), dp(28), dp(12), dp(24)] 
        self.spacing = dp(10)

        with self.canvas.before:
            Color(*get_color_from_hex('#1a1a1e'))
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)


#_________________________________________________________________________________________________________

# region  Connection state area

#_________________________________________________________________________________________________________

        top_bar = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(5))
        self.status_btn = RoundedButton(
            text="Connessione...", 
            bg_color=get_color_from_hex("#40404C"),
            radius=[dp(12)],
            color=(0.85, 0.85, 0.85, 1),
            bold=True
        )
        # Collega il click del bottone alla funzione di riconnessione
        self.status_btn.bind(on_press=self.restart_connection)
        
        top_bar.add_widget(self.status_btn)
        self.add_widget(top_bar)

#_________________________________________________________________________________________________________


# endregion  Connection state area
# region  Input Box

#_________________________________________________________________________________________________________

        string_bar = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(6))
        
        input_container = RoundedInputContainer(bg_color=get_color_from_hex("#40404C"), radius=[dp(12)])
        input_container.padding = (dp(10), dp(8))
        
        self.string_input = TextInput(
            hint_text="Scrivi testo e premi invio...", 
            multiline=False,
            background_color=(0, 0, 0, 0),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.2, 0.6, 0.8, 1),
            size_hint=(1, 1),
            padding=[dp(10), dp(12), dp(10), dp(0)],  # Testo centrato verticalmente
        )
        self.string_input.bind(on_text_validate=self.send_string_action)
        input_container.add_widget(self.string_input)

#_________________________________________________________________________________________________________

# endregion  Input Box
# region  Buttons

#_________________________________________________________________________________________________________
  
        send_string_btn = RoundedButton(
            text="I>", 
            size_hint_x=None, 
            width=dp(75), 
            bg_color=(0.2, 0.5, 0.8, 1),
            press_color=(0.3, 0.6, 0.9, 1),
            radius=[dp(12)],
            bold=True
        )
        send_string_btn.bind(on_press=self.send_string_action)

        string_bar.add_widget(input_container)
        string_bar.add_widget(send_string_btn)
        self.add_widget(string_bar)

        control_grid = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(210), spacing=dp(6))
        
        row_controls = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(110))
        
        scroll_col = BoxLayout(orientation='vertical', spacing=dp(2), size_hint_x=None, width=dp(70))
        btn_scroll_up = RoundedButton(text="^", bg_color=get_color_from_hex("#40404C"), radius=[dp(10)], font_size=20)
        btn_scroll_up.bind(on_press=lambda x: send_client_message("KEY:UP"))
        
        btn_scroll_down = RoundedButton(text="v", bg_color=get_color_from_hex("#40404C"), radius=[dp(10)])
        btn_scroll_down.bind(on_press=lambda x: send_client_message("KEY:DOWN"))
        
        scroll_col.add_widget(btn_scroll_up)
        scroll_col.add_widget(btn_scroll_down)
        row_controls.add_widget(scroll_col)

        btn_middle = RoundedButton(text="[o]", bg_color=get_color_from_hex("#40404C"), radius=[dp(10)], font_size=15)
        btn_middle.bind(on_press=lambda x: send_client_message("CLICK:MIDDLE"))
        row_controls.add_widget(btn_middle)

        f_col = BoxLayout(orientation='vertical', spacing=dp(2), size_hint_x=None, width=dp(70))
        btn_f = RoundedButton(text="F", bg_color=get_color_from_hex("#40404C"), radius=[dp(10)])
        btn_f.bind(on_press=lambda x: send_client_message("KEY:F"))
        btn_f11 = RoundedButton(text="F11", bg_color=get_color_from_hex("#40404C"), radius=[dp(10)])
        btn_f11.bind(on_press=lambda x: send_client_message("KEY:F11"))
        f_col.add_widget(btn_f)
        f_col.add_widget(btn_f11)
        row_controls.add_widget(f_col)
        
        control_grid.add_widget(row_controls)

        space_row = BoxLayout(size_hint_y=None, height=dp(42))
        btn_space = RoundedButton(text="I  I", bg_color=get_color_from_hex("#40404C"), radius=[dp(10)], font_size=18)
        btn_space.bind(on_press=lambda x: send_client_message("KEY:SPACE"))
        space_row.add_widget(btn_space)
        control_grid.add_widget(space_row)

        arrow_row = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
        btn_left = RoundedButton(text="<<", bg_color=get_color_from_hex("#40404C"), radius=[dp(10)])
        btn_left.bind(on_press=lambda x: send_client_message("KEY:LEFT"))
        btn_right = RoundedButton(text=">>", bg_color=get_color_from_hex("#40404C"), radius=[dp(10)])
        btn_right.bind(on_press=lambda x: send_client_message("KEY:RIGHT"))
        
        arrow_row.add_widget(btn_left)
        arrow_row.add_widget(btn_right)
        control_grid.add_widget(arrow_row)

        self.add_widget(control_grid)

#_________________________________________________________________________________________________________

# endregion Buttons
# region  Trackpad + Right & left click

#_________________________________________________________________________________________________________

        self.trackpad = TrackpadArea(size_hint_y=1)
        self.add_widget(self.trackpad)

        click_bar = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))
        
        btn_left_click = RoundedButton(text="", bg_color=get_color_from_hex("#40404C"), radius=[dp(14)], bold=True)
        btn_left_click.bind(on_press=self.on_left_click)
        
        btn_right_click = RoundedButton(text="", bg_color=get_color_from_hex("#40404C"), radius=[dp(14)], bold=True)
        btn_right_click.bind(on_press=self.on_right_click)
        
        click_bar.add_widget(btn_left_click)
        click_bar.add_widget(btn_right_click)
        self.add_widget(click_bar)

#_________________________________________________________________________________________________________

# endregion Trackpad + Right & left click

#_________________________________________________________________________________________________________

        threading.Thread(
            target=connect_to_server,
            kwargs={
                "on_status_update": self.update_status_ui,
                "on_message_received": lambda msg: print(f"Server: {msg}")
            },
            daemon=True
        ).start()


    def _update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

#_________________________________________________________________________________________________________

# region send funcs

#_________________________________________________________________________________________________________

    def on_left_click(self, instance):
        send_client_message("CLICK:LEFT")

    def on_right_click(self, instance):
        send_client_message("CLICK:RIGHT")

    def send_string_action(self, instance):
        text = self.string_input.text
        if text:
            send_client_message(f"STRING:{text}")
            send_client_message("KEY:ENTER")
            self.string_input.text = ""

    def update_status_ui(self, text):
        Clock.schedule_once(lambda dt: setattr(self.status_btn, 'text', text))

    def restart_connection(self, instance):
        self.status_btn.text = "Riconnessione..."
        threading.Thread(
            target=connect_to_server,
            kwargs={
                "on_status_update": self.update_status_ui,
                "on_message_received": lambda msg: print(f"Server: {msg}")
            },
            daemon=True
        ).start()

class TelPad(App):
    def build(self):
        
        return MainRemoteLayout()
        
if __name__ == '__main__':
    TelPad().run()
