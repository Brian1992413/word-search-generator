from tools.word_search.parse_file import Parse_File as parsef

from tools.word_search.search_word_generate import Search_Word

from tools.word_search.helpers import *

from lib.helpers import *



class WindowGUI:
    def __init__(self, settings):
        self.settings = settings
        sg.theme(self.settings['mainTheme'])
        self.file = 'tools/word_search/wordsearch.csv'
        self.settings_base64 = convert_to_bytes(self.settings['images']['settings_icon'])
        self.colorpicker_base64 = convert_to_bytes(self.settings['images']['colorpicker'])

        self.fonts = sg.Text.fonts_installed_list()
        self.color_options = ['Grids letters font features', 'Circling word colour', 'Highlight word colour']
        self.solution_grid_options = ['Show only correct cells', 'Circling correct words', 'Highlight correct cells']
        self.circle_size_options = ['Thick', 'Medium']
        self.state_wordlist_options = ['No', 'On solution pages', 'On all pages']
        self.default_colors = ["#000000", "#ff0000", "#00ff00"]  # first is for self.color_options[0], second for self.color_options[1]

        self.width_fonts = max(map(len, self.fonts))
        self.width_color_options = max(map(len, self.color_options)) - 3
        self.width_solution_grid_options = max(map(len, self.solution_grid_options)) - 3
        self.width_circle_size_options = max(map(len, self.circle_size_options))
        self.width_state_wordlist_options = max(map(len, self.state_wordlist_options)) - 3

        self.width = 750
        self.height = 800
        self.width_directions = 220
        self.font = 'Helvetica'
        self.output_folder = 'output/word_search'
        self.font_size = 16

        self.default_margin_lr = float(1.0)
        self.default_margin_tb = float(1.5)

    def launch(self):
        layout = [
            [
                sg.Push(),
                sg.Text('Word Search Generator', font=(self.font, self.font_size)),
                sg.Button('', image_data=self.settings_base64, image_subsample=7,
                          button_color=sg.theme_background_color(), border_width=0, enable_events=True,
                          key='-settings_image_btn-'),

                sg.Push()
            ],
            [
                sg.Frame('Color Picker Tool',
                         [
                             [
                                 sg.Button('', image_data=self.colorpicker_base64, image_subsample=2,
                                           enable_events=True,
                                           key='-color_picker_image_btn-'),
                                 sg.Text(
                                     'Use the Color Picker Tool to select the color you want to use for the font and see the result in the color Zone below.',
                                     size=(34, None)),
                                 sg.Push(),
                             ],
                             [
                                 sg.Push(),
                                 sg.Combo(self.color_options, size=(self.width_color_options, 1),
                                          default_value=self.color_options[0], readonly=True, enable_events=True, key='-color_option-')
                             ]
                         ], size=(self.width, 160))
            ],
            [
                sg.Frame('Grids Letters Font Features',
                         [
                             [
                                 sg.Text('Font name'),
                                 sg.Combo(self.fonts, size=(self.width_fonts, 1), enable_events=True,
                                          default_value='Calibri', readonly=True, key='-font_style-'),
                                 sg.Text('Size (?)', tooltip='Size of the font.'),
                                 sg.Combo([i for i in range(10, 31)], enable_events=True, readonly=True, default_value=20,
                                          key='-font_size-'),
                                 sg.Push(),
                                 sg.Text('Color Zone'),
                                 sg.ColorChooserButton("", size=(1, 1), disabled=True, target='-set_line_color-',
                                                       button_color=('#000000', '#000000'), border_width=1,
                                                       key='-set_line_color_chooser-'),
                                 sg.In('#000000', visible=False, enable_events=True, key='-set_line_color-'),
                             ],
                             [
                                 sg.Checkbox('Bold', default=True, enable_events=True, key='-bold-'),
                                 sg.Checkbox('Italic', enable_events=True, key='-italic-'),
                                 sg.Push(),

                                 sg.Text('Wordlist (*.csv)'),
                                 sg.Input(self.file, size=(30, 1), key='-file_path_wordlist-'),
                                 sg.FileBrowse(initial_folder=os.getcwd(), file_types=[('CSV Files', '*.csv')])

                             ]
                         ], size=(self.width, 100))
            ],
            [
                sg.Frame('General Settings',
                         [
                             [
                                 sg.Text('Header Font Size', pad=((5, 4), (0, 0))),
                                 sg.Combo([i for i in range(10, 101)], default_value=60, readonly=True, enable_events=True,
                                          key='-header_font_size-'),
                                 sg.Text('Words Font Size', pad=((5, 10), (0, 0))),
                                 sg.Combo([i for i in range(10, 51)], default_value=30, readonly=True, enable_events=True,
                                          key='-words_font_size-'),

                                 sg.Checkbox('Show Titles', default=True, pad=((18, 4), (0, 0)), enable_events=True, key='-show_titles-'),
                                 sg.Checkbox('Use Questions (?)',tooltip='Use the questions instead of the words itself.', default=False, pad=((18, 4), (0, 0)),enable_events=True,
                                             key='-use_questions-'),

                             ],
                             [
                                 sg.Text('Rows count', pad=((15, 37), (0, 0))),
                                 sg.Combo([i for i in range(10, 31)], default_value=20, readonly=True, enable_events=True,
                                          key='-rows_count-'), # ROWS
                                 sg.Text('Columns count', pad=((10, 21), (0, 0))),
                                 sg.Combo([i for i in range(10, 31)], default_value=20, readonly=True, enable_events=True,
                                          key='-columns_count-'), # COLUMNS
                                 sg.Checkbox('lower case (?)',
                                             pad=((19, 0), (0, 0)),
                                             tooltip='Force all letters in the crossword grids to lower case.\nThe default is upper case.',
                                             default=False, enable_events=True, key='-lower_case-'),
                             ],
                             [
                                 sg.Text('Words/grid', pad=((13, 46), (0, 0))),
                                 sg.Combo([i for i in range(10, 21)],pad=((0,10),(0,0)), readonly=True, default_value=10, enable_events=True,
                                          key='-words_count-'),
                                 sg.Text('Tries by words (?)',
                                         tooltip='Choose how many times you want to try and fit in each word.\nHigher tries will result in better placement but may take longer.'),
                                 sg.Combo([i for i in range(1000, 5001)], default_value=4000, readonly=True, enable_events=True,
                                          key='-try_attempts-'),
                                 sg.Checkbox('Sort words AZ', default=True, enable_events=True, key='-sort_words-'),

                             ]
                         ], size=(self.width, 110))
            ],
            [
                sg.Frame('Word Directions',
                         [
                             [
                                 sg.Checkbox(f'All', default=True, enable_events=True, key=f'-control_directions-'),
                                 sg.Text('↖', font=(self.font, self.font_size), pad=((0, 0), (0, 0))),
                                 sg.Text('↑', font=(self.font, self.font_size), pad=((25, 0), (0, 0))),
                                 sg.Text('↗', font=(self.font, self.font_size), pad=((25, 0), (0, 0))),

                             ],
                             [
                                 sg.Checkbox(f'', default=True, enable_events=True, pad=((50, 5), (0, 0)),
                                             key=f'-check_0-'),
                                 sg.Checkbox(f'', default=True, enable_events=True, key=f'-check_1-'),
                                 sg.Checkbox(f'', default=True, enable_events=True, key=f'-check_2-'),
                             ],
                             [
                                 sg.Text('←', font=(self.font, self.font_size), pad=(10, 1)),
                                 sg.Checkbox(f'', default=True, enable_events=True, key=f'-check_3-'),
                                 sg.Checkbox(f'', disabled=True, enable_events=True, key=f'-decoy-'),
                                 sg.Checkbox(f'', default=True, enable_events=True, key=f'-check_4-'),
                                 sg.Text('→', font=(self.font, self.font_size), pad=(10, 1)),
                             ],
                             [
                                 sg.Checkbox(f'', default=True, enable_events=True, pad=((50, 5), (0, 0)),
                                             key=f'-check_5-'),
                                 sg.Checkbox(f'', default=True, enable_events=True, key=f'-check_6-'),
                                 sg.Checkbox(f'', default=True, enable_events=True, key=f'-check_7-'),
                             ],
                             [
                                 sg.Text('↙', font=(self.font, self.font_size), pad=((50, 0), (0, 0))),
                                 sg.Text('↓', font=(self.font, self.font_size), pad=((25, 0), (0, 0))),
                                 sg.Text('↘', font=(self.font, self.font_size), pad=((25, 0), (0, 0))),
                             ]
                         ], size=(self.width_directions, 180)),
                sg.Frame('Grid Settings',
                         [
                             [
                                 sg.Radio('None',"grid_option", default=False, disabled=False, enable_events=True,
                                             key='-show_none-'),
                                 sg.Radio('Show Gridlines',"grid_option", default=True, disabled=False, enable_events=True,
                                             key='-show_gridlines-'),
                                 sg.Radio('Show only outlines',"grid_option", default=False, enable_events=True,
                                             key='-show_outlines-'),
                             ],
                             [
                                 sg.Checkbox('Add Margins', default=False, enable_events=True, key='-add_margins-'),
                                 sg.Text('Margin size (L&R, T&B) (?)',
                                         tooltip='Values are set in Inches seperated with comma.\n1 is default for left and right.\n1.5 for top and bottom.'),
                                 sg.InputText('0,0', size=(8, 1), disabled=True, key='-margin_size-'),
                             ],
                             [
                                 sg.Text('Solution Grids'),
                                 sg.Combo(self.solution_grid_options, size=(self.width_solution_grid_options, 1),
                                          default_value=self.solution_grid_options[2], readonly=True, enable_events=True,
                                          key='-solution_option-')
                             ],
                             [
                                 sg.Text('Circle Thickness'),
                                 sg.Combo([i for i in range(1, 11)], size=(1, 1),
                                          default_value=3, readonly=True, enable_events=True,
                                          key='-circle_thickness-'),
                             ],
                             [
                                 sg.Text('Save as (?)',tooltip='.pptx will be added automatically at the end'),
                                 sg.InputText('demo',size=(15,1), key='-save_filename-'),
                                 sg.Text('.pptx'),

                             ],
                         ], size=(self.width - self.width_directions - 10, 170))

            ],
            [
                sg.Frame('Other Options',
                         [
                             [
                                 sg.Button('Missing Words', enable_events=True, key='-missing_words-'),
                                 sg.Text('Hide wordlist'),
                                 sg.Combo(self.state_wordlist_options, size=(self.width_state_wordlist_options, 1),
                                          default_value=self.state_wordlist_options[0], readonly=True, enable_events=True,
                                          key='-state_wordlist_option-'),
                                 sg.Button('', image_data=self.settings_base64, image_subsample=7,
                                           button_color=sg.theme_background_color(), border_width=0, enable_events=True,
                                           key='-wordlist_image_btn-'),

                             ],
                         ], size=(self.width, 60))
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
                sg.Button('Cancel', key='-cancel-'),
                sg.Push(),
                sg.Button('Ok', key='-ok-')
            ]
        ]

        window = sg.Window('Word Search Generator Wizard', 
                    layout, size=(self.width, self.height),
                    resizable=to_bool(self.settings['window_resizable']),
                    grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
                    font=self.settings['font_normal'],
                    button_color=self.settings['buttons']['button_color'],
                    auto_size_buttons=True,
                    finalize=True)

        self.logger = Logger(window, '-console_log-')
        self.logger.clear_text()

        w2 = Wordlist_Settings(settings=self.settings)
        w3 = Format_Settings(settings=self.settings)
        w4 = Words_Settings(settings=self.settings)

        content_w1 = dict()
        content_w2 = {'-display_option-': 'In a table', '-alignment_option-': 'Left',
                      '-order_option-': 'Across, then down', '-font_case_option-': 'No changes',
                      '-column_number_option-': 'Force to 1', '-add_gap-': False, '-gap_inches-': '0',
                      '-minimize_space-': False}

        content_w3 = {'-format_display_option-': '1 grid format'} #'Double rect. format - 2 grid', '1 grid format'
        content_w4 = {'-do_shuffle-': True, '-skip_grid_not_fit-': True, '-use_more_than_once-': True}
        color_dict = {'-default_colors-': self.default_colors}
        totaldict = dict()
        #window['-ok-'].click()

        while True:
            window.refresh()
            event, values = window.read()
            content_w1 = values
            if event == sg.WIN_CLOSED or event == '-cancel-':
                break

            elif event == '-set_line_color-':
                if values['-color_option-'] == 'Grids letters font features' and values[event] != "None":
                    self.default_colors[0] = values[event]
                elif values['-color_option-'] == 'Circling word colour' and values[event] != "None":
                    self.default_colors[1] = values[event]
                elif values['-color_option-'] == 'Highlight word colour' and values[event] != "None":
                    self.default_colors[2] = values[event]
                
                if(values['-set_line_color-'] != "None"):
                    window['-set_line_color_chooser-'].Update(button_color=(values[event], values[event]))
                else:
                    if values[event] == 'All - solution excluded':
                        window['-set_line_color_chooser-'].Update(
                            button_color=(self.default_colors[0], self.default_colors[0]))
                    elif values[event] == 'Solution colour':
                        window['-set_line_color_chooser-'].Update(
                            button_color=(self.default_colors[1], self.default_colors[1]))

            elif event == '-color_picker_image_btn-':
                window['-set_line_color_chooser-'].Update(disabled=False)
                window['-set_line_color_chooser-'].click()
                window['-set_line_color_chooser-'].Update(disabled=True)

            elif event == '-settings_image_btn-':
                content_w3 = w3.launch(content_w3)

            elif event == '-wordlist_image_btn-':
                content_w2 = w2.launch(content_w2)

            elif event == '-missing_words-':
                content_w4 = w4.launch(content_w4)

            elif event == '-ok-':


                db_csv = parsef(self.file, values['-words_count-'], window, '-console_log-')
                totaldict = {**content_w1, **content_w2, **content_w3, **content_w4, **color_dict}
                presentation = Presentation()

                if not self.back_checks(totaldict):
                    sg.PopupTimed('There has to be at least one direction enabled.')
                    continue

                s = Search_Word(totaldict,presentation, window, '-console_log-')

                #Todo: Delete this
                db_csv.finished_slides = db_csv.finished_slides[:3]
                ##

                if totaldict['-format_display_option-'] not in ['Double rect. format - 2 grid',
                                                                'Double squa. format - 2 grid']:
                    count = 1
                    sys.stdout = self.logger
                    for slide in tqdm.tqdm(db_csv.finished_slides, desc='> Generating Slides', unit='slides', file=sys.stdout, ascii=False):
                        s.add_slide(slide)
                        count += 1
                    sys.stdout = sys.__stdout__
                else:
                    count = 2
                    sys.stdout = self.logger
                    for slide in tqdm.tqdm(range(0,len(db_csv.finished_slides),2), desc='> Generating Slides', unit='slides', file=sys.stdout, ascii=False):
                        try:
                            s.add_slide((db_csv.finished_slides[slide],db_csv.finished_slides[slide+1]))
                        except:
                            s.add_slide((db_csv.finished_slides[slide],None))
                        count += 2
                    sys.stdout = sys.__stdout__

                s.init_sol()

                check_folder(self.output_folder)
                presentation.save(f"{self.output_folder}/{values['-save_filename-']}.pptx")

                self.logger.log(f"Presentation saved as {values['-save_filename-']}.pptx")
                self.logger.log('Done!')
            elif event == '-control_directions-':
                if values['-control_directions-']:
                    for i in range(8):
                        window[f'-check_{i}-'].Update(True)
                else:
                    for i in range(8):
                        window[f'-check_{i}-'].Update(False)

            elif event == '-add_margins-':
                if values['-add_margins-']:
                    window['-margin_size-'].Update(disabled=False)
                    window['-margin_size-'].Update(f'{self.default_margin_lr},{self.default_margin_tb}')
                else:
                    try:
                        raw = str(values['-margin_size-']).split(',')
                        self.default_margin_lr = float(raw[0])
                        self.default_margin_tb = float(raw[1])
                    except:
                        pass
                    window['-margin_size-'].Update(disabled=True)
                    window['-margin_size-'].Update('0,0')

            elif event == '-show_titles-':
                if values['-show_titles-']:
                    window['-header_font_size-'].Update(disabled=False)
                else:
                    window['-header_font_size-'].Update(disabled=True)


            elif event == '-color_option-':
                if values[event] == 'Grids letters font features':
                    window['-set_line_color_chooser-'].Update(
                        button_color=(self.default_colors[0], self.default_colors[0]))
                elif values[event] == 'Circling word colour':
                    window['-set_line_color_chooser-'].Update(
                        button_color=(self.default_colors[1], self.default_colors[1]))
                elif values[event] == 'Highlight word colour':
                    window['-set_line_color_chooser-'].Update(
                        button_color=(self.default_colors[2], self.default_colors[2]))

        window.close()

    def back_checks(self, d):
        checks = []
        for k, v in d.items():
            if str(k).startswith('-check_'):
                checks.append(d[k])
        isOkay = False
        for i in range(len(checks)):
            if checks[i]:
                isOkay = True
                break
        return isOkay

class Wordlist_Settings:
    def __init__(self, settings={}):
        self.settings = settings
        self.display_options = ['In a table', 'Seperated by commas']
        self.alignment_options = ['Left', 'Right', 'Centre']
        self.order_options = ['Down, then across', 'Across, then down']
        self.font_case_options = ['No changes', 'All lower case', 'All upper case']
        self.column_number_options = ['Force to 1', 'Force to 2', 'Force to 3', 'Force to 4']

        self.width = 350
        self.height = 300

    def launch(self, default_values={}):
        layout = [
            [
                sg.Frame('Wordlist Settings', [
                    [
                        sg.Text('Display', pad=((5, 59), (0, 0))),
                        sg.Combo(self.display_options, default_value=self.display_options[0], readonly=True, enable_events=True,
                                 key='-display_option-')
                    ],
                    [
                        sg.Text('Alignment (?)',tooltip='Only affects if display option is \'Seperated by commas\'', pad=((5, 26), (0, 0))),
                        sg.Combo(self.alignment_options, readonly=True, default_value=self.alignment_options[0], enable_events=True,
                                 key='-alignment_option-')
                    ],
                    [
                        sg.Text('Order', pad=((5, 70), (0, 0))),
                        sg.Combo(self.order_options, readonly=True, default_value=self.order_options[1], enable_events=True,
                                 key='-order_option-')
                    ],
                    [
                        sg.Text('Font Case', pad=((5, 42), (0, 0))),
                        sg.Combo(self.font_case_options, readonly=True, default_value=self.font_case_options[0], enable_events=True,
                                 key='-font_case_option-')
                    ],
                    [
                        sg.Text('Column Number', pad=((5, 9), (0, 0))),
                        sg.Combo(self.column_number_options, readonly=True, default_value=self.column_number_options[0],
                                 enable_events=True,
                                 key='-column_number_option-')
                    ],
                    [
                        sg.Checkbox('Add gap between grid&list', enable_events=True, key='-add_gap-'),
                        sg.Input('0', size=(2, 1), disabled=True, background_color=sg.theme_background_color(),
                                 enable_events=True, key='-gap_inches-'),
                        sg.Text('Inc.'),
                    ],
                    [
                        sg.Checkbox('Minimize space with grids', disabled=True, enable_events=True,
                                    key='-minimize_space-')

                    ],
                    [
                        sg.Push(),
                        sg.Button('Apply', key='-apply_wordlist_settings-'),
                        sg.Push()

                    ]
                ])
            ],
        ]
        window = sg.Window(title='Word Search Generator Wizard',
                           no_titlebar=True,
                           layout=layout,
                           size=(self.width, self.height),
                           grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
                           resizable=to_bool(self.settings['window_resizable']),
                           font=self.settings['font_normal'],
                           button_color=self.settings['buttons']['button_color'],
                           auto_size_buttons=True,
                           finalize=True)
        content = dict()

        for each in default_values:
            window.find_element(each).update(value=default_values[each])
            if each == '-add_gap-' and default_values[each] == True:
                window.find_element('-minimize_space-').update(value=default_values[each], disabled=False)
                window.find_element('-gap_inches-').update(value=default_values[each], disabled=False)

        window.refresh()

        while True:
            window.refresh()
            event, values = window.read()
            content = values
            if event == sg.WIN_CLOSED or event == '-apply_wordlist_settings-':
                break

            elif event == '-add_gap-':
                if values['-add_gap-']:
                    window['-gap_inches-'].Update(disabled=False)
                    window['-minimize_space-'].Update(disabled=False)
                else:
                    window['-gap_inches-'].Update(disabled=True)
                    window['-minimize_space-'].Update(disabled=True)
                    window['-gap_inches-'].Update('0')
                    window['-minimize_space-'].Update(False)

        window.close()
        return content


class Format_Settings:
    def __init__(self, settings={}):
        self.settings = settings
        self.format_display_options = ['1 grid format', '1 grid + hints format', 'Double squa. format - 2 grid',
                                       'Double rect. format - 2 grid', 'Double squa. format - 1 grid',
                                       'Double rect. format - 1 grid']
        self.one_grid = convert_to_bytes(self.settings['images']['word_search']['one_grid'])
        self.one_grid_hints = convert_to_bytes(self.settings['images']['word_search']['one_grid_hints'])
        self.two_grid_sq = convert_to_bytes(self.settings['images']['word_search']['two_grid_square'])
        self.two_grid_rct = convert_to_bytes(self.settings['images']['word_search']['two_grid_rectangle'])
        self.one_grid_sq = convert_to_bytes(self.settings['images']['word_search']['one_grid_square'])
        self.one_grid_rct = convert_to_bytes(self.settings['images']['word_search']['one_grid_rectangle'])

        self.width = 350
        self.height = 580
        self.font = 'Helvetica'
        self.font_size = 16


    def launch(self, default_values={}):
        layout = [
            [
                sg.Push(),
                sg.Text('Word Search Generator', font=(self.font, self.font_size)),
                sg.Push()
            ],
            [
                sg.Frame('Word Search Format', [
                    [
                        sg.Text('Select the Word Search Format you want to use to display the Grids and Wordlists. '
                                'Please note that according to the selected format, the allowed parameters of their values can be different.',
                                size=(30, None), pad=((10, 5), (5, 5))),
                    ],
                    [
                        sg.Text('Format'),
                        sg.Combo(self.format_display_options, readonly=True, default_value=self.format_display_options[0],
                                 enable_events=True, key='-format_display_option-')
                    ],
                    [
                        sg.Frame('Preview', [
                            [
                                sg.Image('', data=self.one_grid, subsample=2, enable_events=True,
                                          key='-one_grid_image_btn-'),
                            ]
                        ], size=(350, 490))
                    ]
                ], size=(350, 490))
            ],
            [
                sg.Push(),
                sg.Button('Apply', enable_events=True, key='-apply_format_settings-'),
                sg.Push()

            ]
        ]
        window = sg.Window(title='Word Search Generator Wizard', no_titlebar=True, layout=layout,
                            size=(self.width, self.height),
                            grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
                            resizable=to_bool(self.settings['window_resizable']),
                            font=self.settings['font_normal'],
                            button_color=self.settings['buttons']['button_color'],
                            auto_size_buttons=True,
                            finalize=True)
        
        content = dict()

        for each in default_values:
            window.find_element(each).update(value=default_values[each])
            window['-one_grid_image_btn-'].Update(data=self.find_format_image(default_values[each]), subsample=2)

        window.refresh()

        while True:
            window.refresh()
            event, values = window.read()
            content = values

            if event == sg.WIN_CLOSED or event == '-apply_format_settings-':
                break

            elif event == '-format_display_option-':
                window['-one_grid_image_btn-'].Update(data=self.find_format_image(values[event]), subsample=2)




        window.close()
        return content

    def find_format_image(self,raw_type):
        if raw_type == '1 grid format':
            return self.one_grid
        elif raw_type == '1 grid + hints format':
            return self.one_grid_hints
        elif raw_type == 'Double squa. format - 2 grid':
            return self.two_grid_sq
        elif raw_type == 'Double rect. format - 2 grid':
            return self.two_grid_rct
        elif raw_type == 'Double squa. format - 1 grid':
            return self.one_grid_sq
        elif raw_type == 'Double rect. format - 1 grid':
            return self.one_grid_rct
        else:
            return None

class Words_Settings:
    def __init__(self, settings={}):
        self.settings = settings
        self.width = 380
        self.height = 250

    def launch(self, default_values={}):
        layout = [
            [
                sg.Frame('Missing Words', [
                    [
                        sg.Text(
                            'This option allows to fill leftover spaces in the grids with letters from Missing Words List (csv). '
                            'This can be done if the number of leftover spaces is equal to the length of the missing words.',
                            size=(35, None), pad=((10, 5), (5, 5))),
                    ],
                    [
                        sg.Checkbox('Shuffle chars. before filling', default=True, enable_events=True,
                                    key='-do_shuffle-')
                    ],
                    [
                        sg.Checkbox('Skip grid creation if missing word not fit', default=True, enable_events=True,
                                    key='-skip_grid_not_fit-')

                    ],
                    [
                        sg.Checkbox('Use missing words more than once if needed', default=True, enable_events=True,
                                    key='-use_more_than_once-')

                    ],
                ], size=(self.width, self.height - 50))
            ],
            [
                sg.Push(),
                sg.Button('Apply', enable_events=True, key='-apply_missingwords_settings-'),
                sg.Push()

            ]
        ]
        window = sg.Window(title='Word Search Generator Wizard', no_titlebar=True, layout=layout,
                            size=(self.width, self.height), 
                            grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
                            resizable=to_bool(self.settings['window_resizable']),
                            font=self.settings['font_normal'],
                            button_color=self.settings['buttons']['button_color'],
                            auto_size_buttons=True,
                            finalize=True,)

        content = dict()

        for each in default_values:
            window.find_element(each).update(value=default_values[each])
        window.refresh()

        while True:
            window.refresh()
            event, values = window.read()
            content = values

            if event == sg.WIN_CLOSED or event == '-apply_missingwords_settings-':
                break

        window.close()
        return content
