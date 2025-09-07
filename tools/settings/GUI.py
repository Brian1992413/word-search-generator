from lib.helpers import *


class WindowGui:
    def __init__(self, settings):
        self.window = None
        self.settings = settings
        sg.theme(self.settings['mainTheme'])

    def launch(self):
        layout = self.generate_layout(self.settings)

        scrolling_layout = [
            [
                sg.Column(layout, scrollable=True, vertical_scroll_only=True)
            ],
            [
                sg.Button("Save", key="-save-"),
                sg.Button("Exit", key="-close-")
            ]
        ]

        self.window = sg.Window(title='Settings',
                                layout=scrolling_layout,
                                resizable=True,
                                grab_anywhere=self.settings['drag_window_anywhere'],
                                button_color=self.settings['buttons']['button_color'],
                                auto_size_buttons=True,
                                font=self.settings['font'],
                                finalize=True)

        while True:
            event, values = self.window.read()
            if event == sg.WIN_CLOSED or event == '-close-':
                break

            elif event == '-save-':
                self.save_settings(convert_dict(values))
                break


        self.window.close()

    def recursive_layout(self, data, prefix=""):
        layout = []
        for key, value in data.items():
            if isinstance(value, dict):
                layout.append([sg.Frame(key, self.recursive_layout(value, f"{prefix}.{key}"))])
            else:
                layout.append([sg.Text(key, size=(30, 1)), sg.Input(value, key=f"{prefix}.{key}")])
        return layout

    def generate_layout(self, data):
        layout = []
        for key, value in data.items():
            if isinstance(value, dict):
                layout.append([sg.Frame(key, self.recursive_layout(value, key))])
            else:
                layout.append([sg.Text(key, size=(30, 1)), sg.Input(value, key=key)])
        return layout

    def save_settings(self, settings):
        with open('src/settings.json', 'w') as f:
            json.dump(settings, f, indent=4)
        sg.popup("Settings saved")
