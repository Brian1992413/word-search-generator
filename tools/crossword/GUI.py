from .generate_crossword import Generate_cross as gen

from lib.helpers import *


class WindowGUI:
    def __init__(self, settings={}):
        self.settings = settings
        sg.theme(self.settings['mainTheme'])

        self.colorpicker_base64 = convert_to_bytes(self.settings['images']['colorpicker'])
        self.fonts = sg.Text.fonts_installed_list()
        self.font_normal = self.settings['font_normal']
        self.grid_options = ['only filled',
                             'show all']  # only filled = blackfill is False & show all = blackfill is True

        self.default_colors = ['#000000']
        self.file = 'tools/crossword/crossword.csv'
        self.width = 600
        self.height = 600

        self.layout = [
            [
                sg.Frame('Color Picker Tool', [[
                    sg.Button('', image_data=self.colorpicker_base64, image_subsample=2,
                              key='-color_picker_image_btn-'),
                    sg.Text(
                        'Use the Color Picker Tool to select the color you want to use for the font and see the result in the color Zone below.',
                        size=(34, None)),
                ]
                ], size=(self.width, 130)),
            ],
            [
                sg.Frame('Grids Letters Font Features', [[
                    sg.Text('Font'), sg.Combo(self.fonts, auto_size_text=True, readonly=True, enable_events=True,
                                              default_value='Calibri', key='-fonts-'),
                ],
                    [
                        sg.Text('Wordlist (*.csv)'),
                        sg.Input(self.file, size=(30, 1), key='-file_path_wordlist-'),
                        sg.FileBrowse(initial_folder=os.getcwd(), file_types=[('CSV Files', '*.csv')])
                    ],
                    [
                        sg.Checkbox('Bold', default=True, enable_events=True, key='-bold-'),
                        sg.Checkbox('Italic', enable_events=True, key='-italic-'),
                        sg.Push(),
                        sg.Text('Color (color zone)'),
                        sg.ColorChooserButton("", size=(1, 1), disabled=True, target='-set_line_color-',
                                              button_color=('#000000', '#000000'), border_width=1,
                                              key='-set_line_color_chooser-'),
                        sg.In("#000000", visible=False, enable_events=True, key='-set_line_color-'),

                    ],
                ], size=(self.width, 130)),
            ],
            [
                sg.Frame('General Settings', [
                    [
                        sg.Text('Title Font Size'), sg.Combo([i for i in range(1, 101)],
                                                             default_value=40, readonly=True, enable_events=True,
                                                             key='-title_font_size-'),
                        sg.Push(),
                        sg.Text('Other Font Size (?)',
                                tooltip='Use this option to choose the font sizing of the words & questions.\nPlease note this may be reduced if required to fit on your slide.'),
                        sg.Combo([i for i in range(1, 41)], readonly=True, default_value=17, enable_events=True,
                                 key='-other_font_size-')
                    ],
                    [
                        sg.Text('Rows Number'),
                        sg.Combo([i for i in range(1, 41)], readonly=True, default_value=20, enable_events=True,
                                 key='-rows_number-'),
                        sg.Push(),
                        sg.Text('Columns number'),
                        sg.Combo([i for i in range(1, 41)], readonly=True, default_value=20, enable_events=True,
                                 key='-columns_number-')
                    ],
                    [
                        sg.Text('Words number'),
                        sg.Combo([i for i in range(1, 31)], readonly=True, default_value=20, enable_events=True,
                                 key='-words_number-'),
                        sg.Push(),
                        sg.Text('Tries by grid (?)',
                                tooltip='Choose how many times you want to try and fit in each word.\nHigher tries will result in better placement but may take longer.'),
                        sg.Combo([i for i in range(1, 10001)], readonly=True, default_value=2500, enable_events=True,
                                 key='-tries_by_grid-')
                    ],
                    [
                        sg.Text('Grids option'),
                        sg.Combo(self.grid_options, auto_size_text=True, readonly=True, enable_events=True,
                                 default_value=self.grid_options[0], key='-grids_option-'),
                        sg.Push(),
                        sg.Checkbox('Lower case (?)',
                                    tooltip='Force all letters in the crossword grids to lower case.\nThe default is upper case.',
                                    enable_events=True, key='-lower_case-'),
                    ],
                    [
                        sg.Checkbox('Questions same page (?)',
                                    tooltip='Have the word list in the same page as your crossword grids.\nThe default is to have them on a seperate slide each.',
                                    default=False, enable_events=True, key='-words_in_same_page-'),
                        sg.Checkbox('Hide titles', enable_events=True, key='-hide_titles-'),
                        sg.Push(),
                        sg.Checkbox('No warnings', default=True, enable_events=True, key='-no_warnings-'),
                    ],
                    [
                        sg.Checkbox('Add left & right margins', enable_events=True, default=True, key='-add_margins-'),
                        sg.Text('Margin size (L&R, T&B) (?)',
                                tooltip='Values are set in Inches seperated with comma.\n1 is default for left and right.\n1.5 for top and bottom.'),
                        sg.InputText('1,1.5', visible=True, key='-margin_size-'),
                    ]
                ], size=(self.width, 200)),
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
                sg.Button(' Cancel ', key='-cancel-'),
                sg.Push(),
                sg.Button(' OK ', key='-submit-')
            ]
        ]

    def launch(self):
        window = sg.Window('Crossword Generator Wizard', self.layout,
                           font=self.font_normal,
                           button_color=self.settings['buttons']['button_color'],
                           auto_size_buttons=True,
                           size=(self.width, self.height),
                           resizable=to_bool(self.settings['window_resizable']),
                           grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
                           finalize=True)

        while True:
            event, values = window.read()

            if event == sg.WIN_CLOSED or event == '-cancel-':
                break

            elif event == '-set_line_color-':
                if values[event] != "None":
                    self.default_colors[0] = values[event]

                if (values['-set_line_color-'] != "None"):
                    window['-set_line_color_chooser-'].Update(button_color=(values[event], values[event]))
                else:
                    window['-set_line_color_chooser-'].Update(
                        button_color=(self.default_colors[0], self.default_colors[0]))

            elif event == '-submit-':
                if values['-add_margins-']:
                    try:
                        val = str(values['-margin_size-']).split(',')
                        w = float(val[0])
                        h = float(val[1])

                        if math.isclose(0, w) or math.isclose(0, h):
                            sg.popup(
                                'Margins cannot be empty or 0,0 when its set to True.\nIf you do not want to use it, set it to False.')
                            continue
                    except:
                        sg.popup('Margin values are wrong.')
                        continue

                file_csv = str(values['-file_path_wordlist-'])
                if (file_csv == ''):
                    sg.popup('Please set a wordlist !')
                    continue
                if int(values['-columns_number-']) != int(values['-rows_number-']):
                    sg.popup('Rows and Columns amount has to be the same !')
                    continue

                c = gen(file_csv, values, window, '-console_log-')

            elif event == '-add_margins-':
                if values['-add_margins-']:
                    window['-margin_size-'].Update(disabled=False)
                else:
                    window['-margin_size-'].Update(disabled=True)

            elif event == '-color_picker_image_btn-':
                window['-set_line_color_chooser-'].Update(disabled=False)
                window['-set_line_color_chooser-'].click()
                window['-set_line_color_chooser-'].Update(disabled=True)

        window.close()


if __name__ == '__main__':
    g = WindowGUI('DarkAmber')
    g.launch()
