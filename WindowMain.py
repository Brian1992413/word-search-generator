from lib.helpers import *

import tools.word_search.GUI as word_search_tool
import tools.missing_vowel.GUI as missing_vowel_tool
import tools.zcramble.GUI as zcramble_tool
import tools.crossword.GUI as crossword_tool
import tools.add_gutter.GUI as add_gutter_tool
import tools.change_all_fonts.GUI as change_all_fonts_tool
import tools.convert_to_pdf.GUI as convert_to_pdf_tool
import tools.change_individual_fonts.GUI as change_individual_fonts_tool
import tools.insert_page_numbers.GUI as insert_page_numbers_tool
import tools.stencil_effect.GUI as stencil_effect_tool
import tools.settings.GUI as settings_tool
import tools.maze.GUI as mazes_tool


j = open("src/settings.json")
settings = json.load(j)
j.close()

content = readjson('src/metadata.json')

FINISHEDTOOLS = [
    'Word Search',
    'CrossWord',
    'Missing Vowel',
    'zCramble',
    'mazes',
]

GENERALTOOLS = [
    'Change All Fonts',
    'Change Individual Fonts',
    'Insert Page Numbers'
]

CONVERTTOOLS = [
    'Convert To PDF'
]

OTHERTOOLS = [
    'Stencil Effect',
    'Add Gutter'
]

UPCOMMINGTOOLS = [
    'colouring book pages',
    'cryptogram',
    'word puzzles',
    'mine finder',
    'warship puzzles',
    'hangman puzzles',
    'tic tac toe grids',
    'tic tac toe logic puzzles',
    'nurikabe puzzles',
    'Hitori puzzles',
    '4 in a row grids',
    'skyscraper puzzles',
    'ABC Path puzzles',
    'Sudoku'
]

# ------ Menu Definition ------ #
menu_def = [
    ['Options',
     ['Settings', 'Exit'],
     ],

    ['Help',
     ['About', 'Creator','Contact', 'License']
     ],
]

TOOLS = FINISHEDTOOLS + GENERALTOOLS + CONVERTTOOLS + OTHERTOOLS + UPCOMMINGTOOLS


class WindowMainGUI:
    def __init__(self):
        sg.theme(settings['mainTheme'])
        self.bpicon_base64 = convert_to_bytes(settings['images']['icon'])

        layout = [
            [
                sg.Menu(menu_def,
                        tearoff=False,
                        background_color=sg.theme_background_color(),
                        font=settings['font_normal'],
                        key='-menu-')
            ],
            [sg.Push(),
             sg.Image(self.bpicon_base64, tooltip=settings['mainwindow']['Credits'],
                      background_color=sg.theme_background_color(), subsample=10),
             sg.Push()],

            [sg.Text(settings["mainwindow"]['Description'], size=(30, 5), text_color=settings['text_color'],
                     justification='center', expand_x=True)],

            [sg.Push(),
             sg.Combo(TOOLS, default_value=TOOLS[0], auto_size_text=True, pad=((0, 0), (0, 30)), readonly=True,
                      text_color=settings['text_color'], enable_events=True, expand_x=True, key='-tool_selected-'),
             sg.Push()],

            [sg.Push(),
             sg.ProgressBar(size_px=(300, 20), pad=((0, 20), (0, 20)), visible=False, expand_x=True,
                            bar_color=('red', 'firebrick4'), orientation='horizontal', max_value=100,
                            key='-progress_bar-'),
             sg.Text('', visible=False, pad=((0, 0), (0, 20)), font=settings['font_small'], expand_x=True,
                     key='-description_tool_text-'),
             sg.Push()],

            [sg.Push(),
             sg.Button('Select Tool',
                       enable_events=True, key='-open_tool-'),

             sg.Button('Close',
                       enable_events=True, key='-cancel-'),
             sg.Push()
             ]
        ]

        self.window = sg.Window(settings['mainwindow']['Title'],
                                layout=layout,
                                icon=self.bpicon_base64,
                                size=(settings["mainwindow"]['width'], settings["mainwindow"]['height']),
                                finalize=True,
                                resizable=to_bool(settings['window_resizable']),
                                grab_anywhere=to_bool(settings['drag_window_anywhere']),
                                button_color=settings['buttons']['button_color'],
                                auto_size_buttons=True,
                                font=settings['font'])

        # TODO: Delete this
        # crossword_tool.WindowGUI(settings).launch()
        # convert_to_pdf_tool.WindowGUI(settings).launch()
        # stencil_effect_tool.WindowGUI(settings).launch()
        # add_gutter_tool.WindowGUI(settings).launch()
        # mazes_tool.WindowGUI(settings).launch()
        # self.window.close()

        try:
            tool_info = settings['description_about_tool'][str(FINISHEDTOOLS[0]).lower()]
            self.window['-description_tool_text-'].update('"' + tool_info + '"', visible=True)
        except:
            pass

        while True:
            event, values = self.window.read()

            if event == sg.WIN_CLOSED or event == '-cancel-':
                break

            elif event == '-tool_selected-':
                try:
                    # if description exists -> set the description info + make it visible
                    self.window['-progress_bar-'].update(visible=False)

                    tool_info = settings['description_about_tool'][str(values['-tool_selected-']).lower()]
                    self.window['-description_tool_text-'].update('"' + tool_info + '"', visible=True)

                except:
                    # if an error occurs -> make text invisible + change text to ''
                    self.window['-description_tool_text-'].update('', visible=False)

            elif event == '-open_tool-':
                tool_selected = values['-tool_selected-']

                if tool_selected in FINISHEDTOOLS + GENERALTOOLS + CONVERTTOOLS + OTHERTOOLS:
                    self.window['-description_tool_text-'].update('', visible=False)
                    self.window['-progress_bar-'].update(visible=True)

                    previous_val = 0
                    for i in range(0, 100, random.randint(10, 15)):
                        previous_val += i
                        self.window['-progress_bar-'].update(previous_val)

                        if (previous_val >= 100):
                            self.window['-progress_bar-'].update(previous_val, bar_color=('green2', 'firebrick4'))
                            # sleep(.5)
                            self.window['-progress_bar-'].update(visible=False)
                            break

                        # sleep(.1)

                    # opening the tool here
                    tool_selected = str(tool_selected).lower()

                    try:
                        tool_info = settings['description_about_tool'][tool_selected]
                        self.window['-description_tool_text-'].update('"' + tool_info + '"', visible=True)
                    except:
                        pass
                    match tool_selected:
                        case 'word search':
                            word_search_tool.WindowGUI(settings).launch()

                        case 'missing vowel':
                            missing_vowel_tool.WindowGUI(settings).launch()

                        case 'zcramble':
                            zcramble_tool.WindowGUI(settings).launch()

                        case 'add gutter':
                            add_gutter_tool.WindowGUI(settings).launch()

                        case 'crossword':
                            crossword_tool.WindowGUI(settings).launch()

                        case 'change all fonts':
                            change_all_fonts_tool.WindowGUI(settings).launch()

                        case 'convert to pdf':
                            convert_to_pdf_tool.WindowGUI(settings).launch()

                        case 'convert to png':
                            convert_to_png_tool.WindowGUI(settings).launch()

                        case 'change individual fonts':
                            change_individual_fonts_tool.WindowGUI(settings).launch()

                        case 'insert page numbers':
                            insert_page_numbers_tool.WindowGUI(settings).launch()

                        case 'stencil effect':
                            stencil_effect_tool.WindowGUI(settings).launch()

                        # new tools here

                        # Default case
                        case _:
                            self.show_error('Error: tool does not exists yet')

                else:
                    self.show_error('Error: tool does not exists yet')


            elif event in flatten(menu_def):
                if event == 'About':
                    # popup about info
                    sg.popup(content['about']['description'],
                             title=content['about']['title'],
                             font=settings['font_normal'],
                             background_color=sg.theme_background_color(),
                             text_color=settings['text_color'],
                             button_color=settings['buttons']['button_color'],
                             grab_anywhere=settings['drag_window_anywhere'])

                elif event == 'Contact':
                    # popup contact info
                    sg.popup(content['contact']['description'],
                             title=content['contact']['title'],
                             font=settings['font_normal'],
                             background_color=sg.theme_background_color(),
                             text_color=settings['text_color'],
                             button_color=settings['buttons']['button_color'],
                             grab_anywhere=settings['drag_window_anywhere'])

                elif event == 'Creator':
                    webbrowser.open("https://github.com/SunajCS")

                elif event == 'License':
                    # popup license info
                    sg.popup(content['license']['description'],
                             title=content['license']['title'],
                             font=settings['font_normal'],
                             background_color=sg.theme_background_color(),
                             text_color=settings['text_color'],
                             button_color=settings['buttons']['button_color'],
                             grab_anywhere=settings['drag_window_anywhere'])

                elif event == 'Settings':
                    settings_tool.WindowGui(settings).launch()

                elif event == 'Exit':
                    break

        self.window.close()

    def show_error(self, error):
        self.window['-progress_bar-'].update(visible=False)
        self.window['-description_tool_text-'].update(error, visible=True)
