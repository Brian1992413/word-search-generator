from lib.helpers import *


class WindowGUI:
    def __init__(self, settings={}):
        self.settings = settings
        sg.theme(self.settings['mainTheme'])

        self.font = self.settings['font']
        self.font_normal = self.settings['font_normal']
        self.font_family = self.settings['font_family']
        self.color_options = ['Path Color']
        self.default_colors = [self.settings['colors']['all']]

        self.fonts = sg.Text.fonts_installed_list()

        self.colorpicker_base64 = convert_to_bytes(self.settings['images']['colorpicker'])
        self.width = 500
        self.height = 550

    def launch(self):
        layout = [
            [
                sg.Push(),
                sg.Text('Maze Generator', font=self.font),
                sg.Push()
            ],
            [
                sg.Frame('Color Picker Tool',
                         [
                             [
                                 sg.Button('',
                                           image_data=self.colorpicker_base64,
                                           image_subsample=2,
                                           enable_events=True,
                                           key='-color_picker_image_btn-'),
                                 sg.Text(
                                     'Use the Color Picker Tool to select the color you want to use for the font and see the result in the color Zone below.',
                                     size=(34, None), font=self.font_normal),
                                 sg.Push(),
                             ],
                             [
                                 sg.Push(),
                                 sg.Combo(self.color_options,
                                          default_value=self.color_options[0],
                                          readonly=True, enable_events=True,
                                          key='-color_option-')
                             ]
                         ], size=(self.width, 150))
            ],

            [
                sg.Frame('Grids Letters Font Features',
                         [
                             [
                                 sg.Text('Grids Title'),
                                 sg.InputText('Maze', enable_events=True, key='-title-', size=(10, None)),
                                 sg.Text('Font Size'),
                                 sg.Combo([i for i in range(10, 31)], enable_events=True, readonly=True,
                                          default_value=14,
                                          key='-font_size-'),
                                 sg.Push(),
                                 sg.Text('Color Zone'),
                                 sg.ColorChooserButton("", size=(1, 1), disabled=True, target='-set_line_color-',
                                                       button_color=('#000000', '#000000'), border_width=1,
                                                       key='-set_line_color_chooser-'),
                                 sg.In('#000000', visible=False, enable_events=True, key='-set_line_color-'),
                             ],
                             [
                                 sg.Checkbox('Bold', default=False, enable_events=True, key='-bold-'),
                                 sg.Checkbox('Italic', enable_events=True, key='-italic-'),
                                 sg.Push(),
                             ]
                         ], size=(self.width, 100))
            ],

            [
                sg.Frame('Settings Program',
                         [
                             [
                                 sg.Text('Title size (?)', tooltip='Size of the title of each slide.'),
                                 sg.Combo([i for i in range(10, 41)], enable_events=True, readonly=True,
                                          default_value=20,
                                          key='-title_size-'),
                                 sg.Radio('UPPER (?)', 'RADIO1', tooltip='capitalize everything', default=False,
                                          key='-RADIO1_upper-'),
                                 sg.Radio('lower (?)', 'RADIO1', tooltip='lower everything', default=False,
                                          key='-RADIO1_lower-'),
                                 sg.Radio('None (?)', 'RADIO1', tooltip='leave at is', default=True,
                                          key='-RADIO1_none-')
                             ],

                             [
                                 sg.Checkbox('Custom Filename (?)', tooltip='set your own filename',
                                             enable_events=True, default=False, key='-add_custom_filename-'),
                                 sg.Input('', disabled=True, size=(15, 1), key='-custom_filename-')
                             ]
                         ], size=(self.width, 120))
            ],
            [
                sg.Push(),
                sg.Text('Console Log'),
                sg.Multiline(default_text='',
                             size=(80, 5),
                             key='-console_log-',
                             disabled=True,
                             autoscroll=True,
                             font=self.settings['font_extra_small']),
                sg.Push()
            ],

            [
                sg.Button('Cancel',
                          mouseover_colors=self.settings['buttons']['mouseover_colors'],
                          enable_events=True, key='-cancel-'),
                sg.Push(),
                sg.Button('Ok',
                          mouseover_colors=self.settings['buttons']['mouseover_colors'],
                          enable_events=True, key='-ok-')
            ]

        ]

        window = sg.Window(
            'Zcramble Generator Wizard',
            layout=layout,
            size=(self.width, self.height),
            resizable=to_bool(self.settings['window_resizable']),
            grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
            font=self.settings['font_normal'],
            button_color=self.settings['buttons']['button_color'],
            auto_size_buttons=True,
            finalize=True
        )

        while True:
            window.refresh()
            event, values = window.read()
            color_dict = {'-default_colors-': self.default_colors}

            if event == sg.WIN_CLOSED or event == '-cancel-':
                break

            elif event == '-ok-':
                color_dict = {'-default_colors-': self.default_colors}
                window.bring_to_front()

            elif event == '-set_line_color-':
                if values['-color_option-'] == 'Path Color' and values[event] != "None":
                    self.default_colors[0] = values[event]
                elif values['-color_option-'] == 'Solution colour' and values[event] != "None":
                    self.default_colors[1] = values[event]

                if (values['-set_line_color-'] != "None"):
                    window['-set_line_color_chooser-'].Update(button_color=(values[event], values[event]))
                else:
                    if values[event] == 'Path Color':
                        window['-set_line_color_chooser-'].Update(
                            button_color=(self.default_colors[0], self.default_colors[0]))
                    elif values[event] == 'Solution colour':
                        window['-set_line_color_chooser-'].Update(
                            button_color=(self.default_colors[1], self.default_colors[1]))

            elif event == '-color_picker_image_btn-':
                window['-set_line_color_chooser-'].Update(disabled=False)
                window['-set_line_color_chooser-'].click()
                window['-set_line_color_chooser-'].Update(disabled=True)

            elif event == '-color_option-':
                if values[event] == 'Path Color':
                    window['-set_line_color_chooser-'].Update(
                        button_color=(self.default_colors[0], self.default_colors[0]))
                elif values[event] == 'Solution colour':
                    window['-set_line_color_chooser-'].Update(
                        button_color=(self.default_colors[1], self.default_colors[1]))
            elif event == '-add_custom_filename-':
                if values['-add_custom_filename-']:
                    window['-custom_filename-'].update(disabled=False)
                else:
                    window['-custom_filename-'].update('', disabled=True)
        window.close()

