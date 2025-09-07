from lib.helpers import *

import tools.add_gutter

class WindowGUI:
    def __init__(self, settings={}):
        self.settings = settings
        sg.theme(self.settings['mainTheme'])
        self.width = 700
        self.height = 250

    def launch(self):
        layout = [
            [
                sg.Push(), sg.Text("PowerPoint File"), sg.Push()
            ],

            [
                sg.Push(),
                sg.Text("Choose the PowerPoint file you wish to add a gutter on"),
                sg.Push(),
            ],

            [
                sg.Push(),
                sg.In('', size=(25, 1),
                      enable_events=True, key="-export_file-"),
                sg.FileBrowse(initial_folder='tools/add_gutter/',
                              file_types=(("PowerPoint files", "*.pptx"),)),
                sg.Push(),
            ],

            [
                sg.Push(), sg.Text("Choose your gutter size (in inches)"), sg.Push()
            ],

            [
                sg.Push(), sg.Input(1,size=(10,5), key='-inc-'), sg.Push()
            ],
            [
                sg.Push(),
                sg.Text('Console Log'),
                sg.Multiline(default_text='',
                             size=(80, 3),
                             key='-console_log-',
                             disabled=True,
                             autoscroll=True,
                             font=self.settings['font_extra_small']),
                sg.Push()
            ],
            [
                sg.Button(
                    'Cancel',
                    mouseover_colors=self.settings['buttons']['mouseover_colors'],
                    enable_events=True, key='-cancel-'),

                sg.Push(),

                sg.Button(
                    'Ok',
                    mouseover_colors=self.settings['buttons']['mouseover_colors'],
                    enable_events=True, key='-ok-')
            ],
        ]

        window = sg.Window("Add gutter to PowerPoint File",
                           layout=layout,
                           size=(self.width, self.height),
                           resizable=to_bool(self.settings['window_resizable']),
                           grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
                           font=self.settings['font_normal'],
                           button_color=self.settings['buttons']['button_color'],
                           auto_size_buttons=True,
                           finalize=True)

        self.logger = Logger(window, '-console_log-')

        while True:
            event, values = window.read()

            if event == sg.WIN_CLOSED or event == '-cancel-':
                break

            elif event == '-ok-':
                self.logger.clear_text('Starting up...')

                self.exportfile = values["-export_file-"]
                self.gutter = values["-inc-"]

                if self.exportfile == '':
                    self.logger.log('ERROR - You need to choose a PowerPoint file to add your page numbers to!')
                    continue

                if self.gutter == '':
                    self.logger.log('ERROR - You need to choose a gutter size!')
                    continue

                try:
                    self.gutter = float(self.gutter)
                    self.gutter = int(float(self.gutter) * 914400)

                    self.add_gutter()
                except Exception as e:
                    self.logger.log(f'ERROR - {e}')
                    continue
        window.close()

    def add_gutter(self):
        try:
            self.logger.log('Adding gutter to PowerPoint file...')
            prs = Presentation(self.exportfile)
            gutter_size = toEMUs(self.gutter)  # convert to EMUs

            # TODO: add gutter to all slides

            # prs.save(self.exportfile)
            self.logger.log('Done ✓')
        except Exception as e:
            self.logger.log(f'ERROR - {e}')



