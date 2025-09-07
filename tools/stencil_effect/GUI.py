from lib.helpers import *


class WindowGUI:
    def __init__(self, settings={}):
        self.settings = settings
        sg.theme(self.settings['mainTheme'])

        self.slidenumbers = []
        self.bpicon_base64 = convert_to_bytes(self.settings['images']['icon'])

        self.width = 800
        self.height = 210

    def launch(self):
        layout = [
            [sg.Push(), sg.Text("PowerPoint File", font=('Arial', 18, 'bold')), sg.Push()],
            [
                sg.Push(),
                sg.Text("Choose the PowerPoint file you wish to add a stencil effect to"),
                sg.Push(),
            ],
            [
                sg.Push(),
                sg.In(size=(25, 1), enable_events=True, key="-EXPORTFILE-"),
                sg.FileBrowse(initial_folder='tools/stencil_effect/',
                              file_types=(("PowerPoint files", "*.pptx"),)),
                sg.Push(),
            ],
            [sg.Push(), sg.Text("What starting slide should the stencil effect be from?"),
             sg.Combo(self.slidenumbers, enable_events=True, readonly=True, disabled=True, size=(4, 1),
                      key='-STARTSLIDE-'),
             sg.Push()],
            [sg.Push(), sg.Text("What slide should the stencil effect end on?"),
            sg.Combo(self.slidenumbers, enable_events=True, readonly=True, disabled=True, size=(4, 1),
                     key='-ENDSLIDE-'),
            sg.Push()],
            [
                sg.Push(),
                sg.Button('Cancel'),
                sg.Button('Ok'),
                sg.Push(),
            ],
        ]

        self.window = sg.Window("Add stencil effect...",
                                layout=layout,
                                size=(self.width, self.height),
                                resizable=to_bool(self.settings["window_resizable"]),
                                grab_anywhere=to_bool(self.settings["drag_window_anywhere"]),
                                font=self.settings["font_normal"],
                                button_color=self.settings['buttons']['button_color'],
                                auto_size_buttons=True,
                                background_color='#000000',
                                icon=(self.bpicon_base64),
                                finalize=True
                                )
        while True:
            event, values = self.window.read()

            if event == "-EXPORTFILE-":
                self.prs = Presentation(values["-EXPORTFILE-"])
                try:
                    self.SW = self.prs.slide_width.inches
                    self.SH = self.prs.slide_height.inches
                    for i in range(1, len(self.prs.slides) + 1):
                        self.slidenumbers.append(i)
                    self.window['-STARTSLIDE-'].update(disabled=False)
                    self.window['-STARTSLIDE-'].update(values=self.slidenumbers)
                    self.window['-STARTSLIDE-'].update(value=self.slidenumbers[0])
                    self.window['-ENDSLIDE-'].update(disabled=False)
                    self.window['-ENDSLIDE-'].update(values=self.slidenumbers)
                    self.window['-ENDSLIDE-'].update(value=self.slidenumbers[0])
                except Exception as e:
                    sg.Popup(f'An error occured: {e}')
                    self.window['-EXPORTFILE-'].Update(value=(''))
                    continue

            if event == "Exit" or event == 'Cancel' or event == sg.WIN_CLOSED:
                self.window.close()
                break

            elif event == 'Ok':
                self.exportfile = values["-EXPORTFILE-"]
                self.startslide = values["-STARTSLIDE-"]
                self.startslide = int(self.startslide)

                self.endslide = values["-ENDSLIDE-"]
                self.endslide = int(self.endslide)

                self.prs = Presentation(self.exportfile)

                if self.exportfile == '':
                    sg.Popup('You need to choose where you want your prompts saved to!')
                    continue

                print('[+] Adding stencil effect to PowerPoint file...')
                self.prs = self.addstencileffect()
                self.prs.save(self.exportfile)
                print('[+] Stencil effect added to PowerPoint file!')
                break

    def AddEffects(self, shape):
        try:
            pic = shape._pic
            rId_list = pic.xpath('./p:blipFill/a:blip')
            if len(rId_list) > 0:
                rId = rId_list[0]
                rId2_list = pic.xpath('./p:blipFill/a:blip/a:extLst')
                if len(rId2_list) > 0:
                    rId2 = rId2_list[0]

                    nsmap['a14'] = "http://schemas.microsoft.com/office/drawing/2010/main"
                    nsmap['r'] = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

                    jj = OxmlElement("a:biLevel")
                    jj.set("thresh", "12500")

                    # rId.append(jj)
                    rId.insert(0, jj)

                    saturation = OxmlElement("a:ext")
                    saturation.set("uri", "{BEBA8EAE-BF5A-486C-A8C5-ECC9F3942E4B}")

                    rId2.insert(0, saturation)

                    saturation2 = OxmlElement("a14:imgProps")
                    saturation.append(saturation2)

                    saturation3 = OxmlElement("a14:imgLayer")
                    saturation3.set("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed",
                                    "rId3")
                    saturation2.append(saturation3)

                    saturation4 = OxmlElement("a14:imgEffect")
                    saturation3.append(saturation4)

                    saturation5 = OxmlElement("a14:saturation")
                    saturation5.set("sat", "0")
                    saturation4.append(saturation5)

                    saturation4 = OxmlElement("a14:imgEffect")
                    saturation3.append(saturation4)

                    saturation5 = OxmlElement("a14:artisticPhotocopy")
                    saturation4.append(saturation5)

                    # B&W

                    saturation4 = OxmlElement("a14:imgEffect")
                    saturation3.append(saturation4)

                    saturation5 = OxmlElement("a14:sharpenSoften")
                    saturation5.set("amount", "75000")
                    saturation4.append(saturation5)

                    saturation4 = OxmlElement("a14:imgEffect")
                    saturation3.append(saturation4)

                    saturation5 = OxmlElement("a14:brightnessContrast")
                    saturation5.set("bright", "-24000")  # -24000
                    saturation4.append(saturation5)
                    print('success')
        except Exception as e:
            print(f'An error occurred: {e}')

    def addstencileffect(self):
        s = 0
        i = 0
        self.presentation = Presentation(self.exportfile)
        self.totalslides = self.endslide - self.startslide

        layout2 = [[sg.Text('Adding your stencil effect...')],
                   [sg.ProgressBar(max_value=int(self.totalslides), orientation='h', size=(40, 20), key='progress')]]

        window2 = sg.Window('Adding your stencil effect...', layout2, finalize=True, background_color='#000000',
                            icon=(self.bpicon_base64))

        for sl in range(self.startslide, self.endslide + 1):
            self.slide = self.presentation.slides[sl - 1]
            s = s + 1
            for shape in self.slide.shapes:
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    print(f'[+] Adding effect to slide {sl} ...')
                    self.AddEffects(shape)

            progress_bar = window2['progress']

            progress_bar.update_bar(s)

        window2.close()
        return self.presentation

